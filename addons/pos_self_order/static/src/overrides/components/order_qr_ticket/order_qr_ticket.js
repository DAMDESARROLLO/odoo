import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { ReceiptHeader } from "@point_of_sale/app/screens/receipt_screen/receipt/receipt_header/receipt_header";
import { qrCodeSrc } from "@point_of_sale/utils";
import { Component } from "@odoo/owl";

export class OrderQrTicket extends Component {
    static template = "pos_self_order.OrderQrTicket";
    static components = { ReceiptHeader };
    static props = { order: Object };

    setup() {
        super.setup();
        this.pos = usePos();
    }

    get qrCode() {
        const { id, _base_url, access_token } = this.pos.config;
        const { uuid } = this.props.order;
        const url = `${_base_url}/pos-self/${id}?access_token=${access_token}&order_uuid=${uuid}`;
        console.log("QR Code URL:", url); // TODO: remove debug log
        return qrCodeSrc(url);
    }
}
