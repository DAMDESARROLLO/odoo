# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'PoS DPO',
    'version': '1.0',
    'category': 'Sales/Point of Sale',
    'sequence': 6,
    'summary': 'Integrate your POS with DPO payment terminal.',
    'description': """
Allow DPO POS payments
==============================

This module is available only for companies that use KES currency.
It enables customers to pay for their orders using debit/credit cards and UPI through DPO POS terminals.
A DPO merchant account is required to process transactions.
Features include:

* Quick payments by swiping, scanning, or tapping your credit/debit card or Mobile Money (Airtel Money / M-Pesa) at the payment terminal.
* Supported cards: Visa, MasterCard, RuPay, etc.
    """,
    'data': [
        'views/pos_payment_method_views.xml',
        'views/pos_payment_views.xml',
    ],
    'depends': ['point_of_sale'],
    'installable': True,
    'assets': {
        'point_of_sale._assets_pos': [
            'pos_dpo/static/src/**/*',
        ],
    },
    'author': 'Odoo IN Pvt Ltd',
    'license': 'LGPL-3',
}
