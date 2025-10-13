import { WebsiteVisitor } from "@mail/core/common/model_definitions";
import { fields } from "@mail/core/common/record";

import { patch } from "@web/core/utils/patch";

/** @type {import("models").WebsiteVisitor} */
function setup() {
    this.country = fields.One("res.country", {
        /** @this {import("models").WebsiteVisitor} */
        compute() {
            return this.partner_id?.country_id || this.country_id;
        },
    });
}
patch(WebsiteVisitor.prototype, {
    setup() {
        super.setup(...arguments);
        setup.call(this);
    },
});
export { WebsiteVisitor };
