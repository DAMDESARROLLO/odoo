import { ChatbotScriptStep } from "@mail/core/common/model_definitions";

import { patch } from "@web/core/utils/patch";

/** @type {import("models").ChatbotScriptStep} */
function setup() {
    this.isLast = false;
}
patch(ChatbotScriptStep.prototype, {
    setup() {
        super.setup(...arguments);
        setup.call(this);
    },
});
