import { ChatbotScript } from "@mail/core/common/model_definitions";
import { patch } from "@web/core/utils/patch";

/** @type {import("models").ChatbotScript} */
function setup() {
    this.isLivechatTourRunning = false;
}
patch(ChatbotScript.prototype, {
    setup() {
        super.setup(...arguments);
        setup.call(this);
    },
});
