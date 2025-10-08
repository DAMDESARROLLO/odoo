/* global posmodel */

import { OrderReceipt } from "@point_of_sale/app/screens/receipt_screen/receipt/order_receipt";

export function clickNextOrder() {
    return [
        {
            content: "go to next screen",
            trigger: ".feedback-screen .button.validation",
            run: "click",
        },
    ];
}
export function clickScreen() {
    return {
        content: "click on feedback screen",
        trigger: ".feedback-screen",
        run: "click",
    };
}

export function isShown() {
    return [
        {
            content: "feedback screen is shown",
            trigger: ".pos .feedback-screen",
        },
    ];
}
export function totalAmountContains(value) {
    return [
        {
            content: `total amount contains ${value}`,
            trigger: `.feedback-screen .amount-container.amount:contains("${value}")`,
        },
    ];
}

export function checkTicketData(data) {
    // data is an object like:
    // {
    //   total_amount,
    //   is_rounding,
    //   rounding_amount,
    //   is_to_pay,
    //   to_pay_amount,
    //   is_change,
    //   change_amount,
    //   is_discount,
    //   is_shipping_date,
    //   is_shipping_date_today,
    //   is_cashier,
    //   cashier_name,
    //   is_qr_code,
    //   payment_lines: {
    // 	  name,
    // 	  amount,
    //   },
    //   orderlines: {
    // 	  name,
    // 	  quantity,
    // 	  price_unit,
    // 	  line_price,
    // 	  cssRules (array with other things to check): [{
    //      css: ".some-css-selector",
    //      text: "text that should be in the element",
    //      negation: true/false (if true, the text should NOT be in the element)
    //     }],
    //   },
    //   taxes: {
    //     name,
    //     amount,
    //   },
    //   cssRules (array with other things to check): [{
    //     css: ".some-css-selector",
    //     text: "text that should be in the element",
    //     negation: true/false (if true, the text should NOT be in the element)
    //   }],
    // }
    const check = async (data) => {
        const ticket = await posmodel.printer.renderer.toHtml(OrderReceipt, {
            order: posmodel.getOrder(),
        });

        if (!ticket && !data.size) {
            return true;
        }

        if (data.total_amount) {
            ticket
                .querySelector(".pos-receipt-amount.receipt-total .pos-receipt-right-align")
                .innerHTML.includes(data.total_amount);
        }

        if (data.is_rounding || data.rounding_amount) {
            if (!ticket.querySelector(".receipt-rounding")) {
                throw new Error("No rounding amount has been found in receipt.");
            }
            if (data.rounding_amount) {
                ticket.querySelector(".receipt-rounding").innerHTML.includes(data.rounding_amount);
            }
        } else if (data.is_rounding === false) {
            if (ticket.querySelector(".receipt-rounding")) {
                throw new Error("A rounding amount has been found in receipt.");
            }
        }

        if (data.is_to_pay || data.to_pay_amount) {
            if (!ticket.querySelector(".receipt-to-pay")) {
                throw new Error("No amount to pay has been found in receipt.");
            }
            if (data.to_pay_amount) {
                ticket.querySelector(".receipt-to-pay").innerHTML.includes(data.to_pay_amount);
            }
        } else if (data.is_to_pay === false) {
            if (ticket.querySelector(".receipt-to-pay")) {
                throw new Error("An amount to pay has been found in receipt.");
            }
        }

        if (data.is_change || data.change_amount) {
            if (!ticket.querySelector(".receipt-change")) {
                throw new Error("No change amount has been found in receipt.");
            }
            if (data.change_amount) {
                ticket.querySelector(".receipt-change").innerHTML.includes(data.change_amount);
            }
        } else if (data.is_change === false) {
            if (ticket.querySelector(".receipt-change")) {
                throw new Error("A change amount has been found in receipt.");
            }
        }

        if (data.is_discount) {
            if (!ticket.querySelector(".receipt-discount")) {
                throw new Error("No discount amount has been found in receipt.");
            }
        } else if (data.is_discount === false) {
            if (ticket.querySelector(".receipt-discount")) {
                throw new Error("A discount amount has been found in receipt.");
            }
        }

        if (data.is_shipping_date || data.is_shipping_date_today) {
            if (!ticket.querySelector(".receipt-shipping-date")) {
                throw new Error("No shipping date has been found in receipt.");
            }
            if (data.is_shipping_date_today) {
                const expectedDelivery = new Date().toLocaleString(
                    "en-US",
                    luxon.DateTime.DATE_SHORT
                );
                ticket
                    .querySelector(".receipt-shipping-date > div")
                    .innerHTML.includes(expectedDelivery);
            }
        } else if (data.is_shipping_date === false) {
            if (ticket.querySelector(".receipt-shipping-date")) {
                throw new Error("A shipping date has been found in receipt.");
            }
        }

        if (data.is_cashier || data.cashier_name) {
            if (!ticket.querySelector(".pos-receipt-contact .cashier")) {
                throw new Error("No cashier name has been found in receipt.");
            }
            if (data.cashier_name) {
                ticket
                    .querySelector(".pos-receipt-contact .cashier")
                    .innerHTML.includes(data.cashier_name);
            }
        } else if (data.is_cashier === false) {
            if (ticket.querySelector(".pos-receipt-contact .cashier")) {
                throw new Error("A cashier name has been found in receipt.");
            }
        }

        if (data.is_qr_code) {
            if (!ticket.querySelector(".pos-receipt #posqrcode")) {
                throw new Error("No QR code has been found in receipt.");
            }
        } else if (data.is_qr_code === false) {
            if (ticket.querySelector(".pos-receipt #posqrcode")) {
                throw new Error("A QR code has been found in receipt.");
            }
        }

        if (data.payment_lines) {
            const paymentLines = ticket.querySelectorAll(".paymentlines");

            for (const [line, index] of data.payment_lines.entries()) {
                const paymentLine = paymentLines[index];
                if (!paymentLine) {
                    throw new Error(`No payment line found for ${line.name}`);
                }
                const name = line.firstChild;
                const amount = line.children[0].innerHTML;
                if (line.name != name) {
                    throw new Error(
                        `Payment line name mismatch: expected ${line.name}, got ${name}`
                    );
                }
                if (line.amount != amount) {
                    throw new Error(
                        `Payment line amount mismatch for ${line.name}: expected ${line.amount}, got ${amount}`
                    );
                }
            }
        }

        if (data.orderlines) {
            const lines = ticket.querySelectorAll(".orderline");

            for (const [line, index] of data.orderlines.entries()) {
                const orderline = lines[index];
                if (!orderline) {
                    throw new Error(`No order line found for ${line.name}`);
                }
                const name = orderline.querySelector(".product-name").innerHTML;
                const qty = orderline.querySelector(".qty").innerHTML;
                const price_unit = orderline.querySelector(".price-per-unit").innerHTML;
                const line_price = orderline.querySelector(".product-price").innerHTML;

                if (line.name != name) {
                    throw new Error(
                        `Order line name mismatch: expected ${line.name}, got ${name}.`
                    );
                }
                if (line.quantity != qty) {
                    throw new Error(
                        `Order line quantity mismatch for ${name}: expected ${line.quantity}, got ${qty}.`
                    );
                }
                if (line.price_unit != price_unit) {
                    throw new Error(
                        `Order line price per unit mismatch for ${name}: expected ${line.price_unit}, got ${price_unit}.`
                    );
                }
                if (line.line_price != line_price) {
                    throw new Error(
                        `Order line price mismatch for ${name}: expected ${line.line_price}, got ${line_price}.`
                    );
                }

                if (line.cssRules) {
                    for (const rule of line.cssRules) {
                        let statement = orderline.querySelector(rule.css);
                        if (!statement) {
                            throw new Error(`CSS rule ${rule.css} not found in receipt.`);
                        }
                        statement = statement.textContent.includes(rule.text);
                        statement = rule.negation ? !statement : statement;
                        if (statement) {
                            throw new Error(
                                `Rule ${rule} not found in printed receipt for ${name}`
                            );
                        }
                    }
                }
            }
        }

        if (data.taxes) {
            const taxLines = ticket.querySelectorAll(".taxes");

            for (const [tax, index] of data.taxes.entries()) {
                const taxLine = taxLines[index];
                if (!taxLine) {
                    throw new Error(`No tax line found for ${tax.name}`);
                }
                const name = taxLine.children[0].innerHTML;
                const amount = taxLine.children[1].innerHTML;
                if (tax.name != name) {
                    throw new Error(`Tax line name mismatch: expected ${tax.name}, got ${name}`);
                }
                if (tax.amount != amount) {
                    throw new Error(
                        `Tax line amount mismatch for ${tax.name}: expected ${tax.amount}, got ${amount}`
                    );
                }
            }
        }

        if (data.cssRules) {
            for (const rule of data.cssRules) {
                let statement = ticket.querySelector(rule.css);
                if (!rule.text && rule.negation) {
                    continue; // No statement found and negation is true so the rule is validated
                }
                if (!statement) {
                    throw new Error(`CSS rule ${rule.css} not found in receipt.`);
                }
                if (rule.text) {
                    statement = statement.textContent.includes(rule.text);
                }
                statement = rule.negation ? !statement : statement;
                if (!statement) {
                    throw new Error(`Rule ${rule} not found in printed receipt.`);
                }
            }
        }

        return true;
    };

    return [
        {
            trigger: "body",
            run: async () => await check(data),
        },
    ];
}
export function trackingMethodIsLot(lot) {
    return [
        {
            content: `tracking method is Lot`,
            trigger: `li.lot-number:contains("Lot Number ${lot}")`,
            run: function () {
                if (document.querySelectorAll("li.lot-number").length !== 1) {
                    throw new Error(`Expected exactly one 'Lot Number ${lot}' element.`);
                }
            },
        },
    ];
}

export function clickSendButton() {
    return [
        {
            content: "click on send button",
            trigger: ".feedback-screen button.send-receipt",
            run: "click",
        },
    ];
}

export function setEmail(email) {
    return [
        {
            content: "set email",
            trigger: ".feedback-screen .send-receipt-email-input",
            run: `edit ${email}`,
        },
    ];
}

export function clickEmailButton() {
    return [
        {
            content: "send email",
            trigger: ".feedback-screen .fa-paper-plane",
            run: "click",
        },
    ];
}

export function emailIsSuccessful() {
    return [
        {
            trigger: `.feedback-screen .notice .text-success`,
        },
    ];
}

export function sendEmail(email, expectSuccess = true) {
    return [
        ...clickSendButton(),
        ...setEmail(email),
        ...clickEmailButton(),
        ...(expectSuccess ? emailIsSuccessful() : []),
    ];
}
