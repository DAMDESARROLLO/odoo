import { Deferred } from "@web/core/utils/concurrency";
import { IndexedDB } from "@web/core/utils/indexed_db";
import { deepCopy } from "../utils/objects";

const CRYPTO_ALGO = "AES-GCM";

class Crypto {
    constructor(secret) {
        this._cryptoKey = null;
        this._ready = window.crypto.subtle
            .importKey(
                "raw",
                new Uint8Array(secret.match(/../g).map((h) => parseInt(h, 16))).buffer,
                CRYPTO_ALGO,
                false,
                ["encrypt", "decrypt"]
            )
            .then((encryptedKey) => {
                this._cryptoKey = encryptedKey;
            });
    }

    async encrypt(value) {
        await this._ready;
        // The iv must never be reused with a given key.
        const iv = window.crypto.getRandomValues(new Uint8Array(12));
        const ciphertext = await window.crypto.subtle.encrypt(
            {
                name: CRYPTO_ALGO,
                iv,
                length: 64, // length of the counter in bits
            },
            this._cryptoKey,
            new TextEncoder().encode(JSON.stringify(value)) // encoded Data
        );
        return { ciphertext, iv };
    }

    async decrypt({ ciphertext, iv }) {
        await this._ready;
        const decrypted = await window.crypto.subtle.decrypt(
            {
                name: CRYPTO_ALGO,
                iv,
                length: 64,
            },
            this._cryptoKey,
            ciphertext
        );
        return JSON.parse(new TextDecoder().decode(decrypted));
    }
}

class RamCache {
    constructor() {
        this.ram = {};
    }

    write(table, key, value) {
        if (!(table in this.ram)) {
            this.ram[table] = {};
        }
        this.ram[table][key] = value;
    }

    read(table, key) {
        return this.ram[table]?.[key];
    }

    delete(table, key) {
        delete this.ram[table]?.[key];
    }

    invalidate(tables = null) {
        if (tables) {
            tables = typeof tables === "string" ? [tables] : tables;
            for (const table of tables) {
                if (table in this.ram) {
                    this.ram[table] = {};
                }
            }
        } else {
            this.ram = {};
        }
    }

    cleanUpExpiredEntries() {
        const now = Date.now();
        for (const table in this.ram) {
            for (const key of Object.keys(this.ram[table])) {
                const entry = this.ram[table][key];
                if (entry?.expiresAt && entry.expiresAt < now) {
                    this.delete(table, key);
                }
            }
        }
    }
}

export class RPCCache {
    constructor(name, version, secret) {
        this.crypto = new Crypto(secret);
        this.indexedDB = new IndexedDB(name, version + CRYPTO_ALGO);
        this.ramCache = new RamCache();
        this.pendingRequests = {};

        setInterval(() => this.cleanUpExpiredEntries(), 60 * 60 * 1000);
    }

    /**
     * @typedef {{
     * callback?: function;
     * type?: "ram" | "disk";
     * update?: "once" | "always";
     * ttl?: Time-to-live in milliseconds;
     * }} RPCCacheSettings
     * @param {string} table
     * @param {string} key
     * @param {function} fallback
     * @param {RPCCacheSettings} settings
     */
    read(table, key, fallback, { callback = () => {}, type = "ram", update = "once", ttl } = {}) {
        const ramEntry = this.ramCache.read(table, key);
        const requestKey = `${table}/${key}`;
        const hadPendingRequest = requestKey in this.pendingRequests;
        this.pendingRequests[requestKey] = this.pendingRequests[requestKey] || [];
        this.pendingRequests[requestKey].push(callback);

        const ramValue = ramEntry?.data;
        const isExpired = ramEntry && ramEntry.expiresAt && Date.now() > ramEntry.expiresAt;
        if (ramValue && !isExpired && (update !== "always" || hadPendingRequest)) {
            return ramValue.then((result) => deepCopy(result));
        }

        return new Promise((resolve, reject) => {
            const fromCache = new Deferred();
            let fromCacheValue;
            const onFullfilled = async (result) => {
                const expiresAt = ttl ? Date.now() + ttl : null;
                resolve(deepCopy(result));
                this.ramCache.write(table, key, { data: Promise.resolve(result), ...(expiresAt && { expiresAt }) });
                const hasChanged =
                    (fromCacheValue && fromCacheValue !== JSON.stringify(result)) || false;
                this.pendingRequests[requestKey]?.forEach((cb) => cb(deepCopy(result), hasChanged));
                delete this.pendingRequests[requestKey];
                if (type === "disk") {
                    const diskEntry = {
                        data: await this.crypto.encrypt(result),
                        ...(expiresAt && { expiresAt })
                    };
                    this.indexedDB.write(table, key, diskEntry);
                }
                return result;
            };
            const onRejected = async (error) => {
                delete this.pendingRequests[requestKey];
                await fromCache;
                if (fromCacheValue) {
                    // promise has already been fullfilled with the cached value
                    throw error;
                }
                this.ramCache.delete(table, key); // remove rejected prom from ram cache
                reject(error);
            };
            const prom = fallback().then(onFullfilled, onRejected);
            if (ramValue) {
                ramValue.then((value) => {
                    if (!isExpired) {
                        resolve(deepCopy(value));
                    }
                    fromCacheValue = JSON.stringify(value);
                    fromCache.resolve();
                });
            } else {
                const expiresAt = ttl ? Date.now() + ttl : null;
                this.ramCache.write(table, key, { data: prom, ...(expiresAt && { expiresAt }) });
                if (type === "disk") {
                    this.indexedDB.read(table, key).then(async (result) => {
                        if (result) {
                            let encryptedData = result.data;
                            const isExpired = result.expiresAt && Date.now() > result.expiresAt;
                            if (isExpired) {
                                return;
                            }
                            let decrypted;
                            try {
                                decrypted = await this.crypto.decrypt(encryptedData);
                            } catch {
                                fromCache.resolve();
                                // Do nothing ! The cryptoKey is probably different.
                                // The data will be updated with the new cryptoKey.
                                return;
                            }
                            resolve(deepCopy(decrypted));
                            const expiresAt = ttl ? Date.now() + ttl : null;
                            this.ramCache.write(table, key, { data: Promise.resolve(decrypted), ...(expiresAt && { expiresAt }) });
                            fromCacheValue = JSON.stringify(decrypted);
                        }
                        fromCache.resolve();
                    });
                }
            }
        });
    }

    cleanUpExpiredEntries() {
        this.ramCache.cleanUpExpiredEntries();
        this.indexedDB.cleanUpExpiredEntries();
    } 

    invalidate(tables) {
        this.indexedDB.invalidate(tables);
        this.ramCache.invalidate(tables);
    }
}
