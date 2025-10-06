import { unformat } from "./format";

/**
 * @typedef PlaceholderParams
 * @property {boolean} [selected=false]
 * @property {"p"|"div"} [tag="p"]
 * @property {boolean} [reverseOrder=false]
 * @property {{ top: number, bottom: number }} [margins]
 */

/**
 * Get the HTML of a selection placeholder.
 *
 * @param {PlaceholderParams} param0
 * @returns {string}
 */
export const PLACEHOLDER = ({
    selected = false,
    tag = "p",
    reverseOrder = false,
    margins,
} = {}) => {
    tag = tag.toLowerCase();
    const opening = tag === "p" ? "p" : 'div class="o-paragraph"';
    const classes = ["o-we-hint", "o-horizontal-caret"];
    reverseOrder && classes.reverse();
    const attrs = [`o-we-hint-text='Type "/" for commands'`, `class="${classes.join(" ")}"`];
    reverseOrder && attrs.reverse();
    const attrStr =
        'data-selection-placeholder=""' +
        (margins ? ` style="margin: ${margins.top || 0}px 0px ${margins.bottom || 0}px;"` : "") +
        (selected ? ` ${attrs.join(" ")}` : "");
    return `<${opening} ${attrStr}>${selected ? "[]" : ""}<br></${tag}>`;
};

/**
 * Return the given HTML wrapped between two selection placeholders.
 *
 * @param {string} html
 * @param {Object} [param1={}]
 * @param {PlaceholderParams} [param1.leadParams={}]
 * @param {PlaceholderParams} [param1.trailParams={}]
 * @param {boolean} [param1.doUnformat=false]
 * @param {"p"|"div"} [param1.tag] overrides the `tag` property of `leadParams` and `trailParams`
 * @returns {string}
 */
export const wrapInPlaceholders = (
    html,
    { leadParams = {}, trailParams = {}, doUnformat = false, tag } = {}
) => {
    if (tag) {
        leadParams.tag = tag;
        trailParams.tag = tag;
    }
    const output = PLACEHOLDER(leadParams) + html + PLACEHOLDER(trailParams);
    return doUnformat ? unformat(output) : output;
};

/**
 * Selector for a paragraph that isn't a selection placeholder.
 */
export const TRUE_PARAGRAPH = "p:not([data-selection-placeholder])";
