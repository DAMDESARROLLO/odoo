from odoo import fields, models, api


class AccountPayment(models.Model):
    _inherit = "account.payment"

    @api.onchange('state')
    def _onchange_l10n_hr_edi_report_to_mer(self):
        print("--- DEBUG: amp - new onchange triggered! ---")
        for payment in self:
            if any(move.l10n_hr_mer_document_id for move in payment.invoice_ids):
                if len(payment.invoice_ids) != 1:
                    # Confusion
                    return
                if payment.state == 'paid':
                    print("--- DEBUG: amp - readout:", payment.invoice_ids.l10n_hr_mer_document_id, payment.date.strftime("%Y-%m-%dT%H:%M%S"), payment.amount, "---")
                    response = payment.company_id.l10n_hr_mojeracun_user._mer_api_mark_paid(
                        payment.invoice_ids.l10n_hr_mer_document_id,
                        payment.date.strftime("%Y-%m-%dT%H:%M:%S"),
                        payment.amount,
                        'Z', # For the moment, set to 'Ostalo' for everything
                    )
                    print("--- DEBUG: amp - attempting to mark payment:", response.json(), "---")
