from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    # This unique identifier is to be registered on Toss Payments. It is useful for identifying
    # payments on customer request and analytics feature of Toss Payments for shop owners.
    toss_payments_customer_key = fields.Char(
        "Toss Payments SDK Customer Key",
        readonly=True,
        size=50,
        company_dependent=True,
    )
