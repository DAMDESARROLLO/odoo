# Part of Odoo. See LICENSE file for full copyright and licensing details.
from uuid import uuid4

from odoo import api, fields, models
from odoo.tools.urls import urljoin

from odoo.addons.payment import utils as payment_utils
from odoo.addons.payment.logging import get_payment_logger
from odoo.addons.payment_toss_payments.const import PAYMENT_STATUS_MAPPING
from odoo.addons.payment_toss_payments.controllers.main import TossPaymentsController

_logger = get_payment_logger(__name__)


class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    toss_payments_payment_secret = fields.Char(
        string="Toss Payments Payment Secret",
        groups='base.group_system',
    )

    def _get_specific_processing_values(self, processing_values):
        """ Override of payment to return Toss-Payment-specific processing values. Adds
        'order_name', a short description of products for customers, to processing values
        sent to the payment form. The description is mandatory parameter for initializing Toss
        Payments SDK.

        Note: self.ensure_one() from `_get_processing_values`

        :param dict processing_values: The generic processing values of the tradnsaction
        :return: The dict of provider-specific processing values
        :rtype: dict
        """
        if self.provider_code != 'toss_payments':
            return super()._get_specific_processing_values(processing_values)

        product_ids = []

        if 'invoice_ids' in self._fields:
            product_ids += [
                line.product_id
                for line in self.invoice_ids.invoice_line_ids
                if line.product_id
            ]
        if 'sale_order_ids' in self._fields:
            product_ids += [
                line.product_id
                for line in self.sale_order_ids.order_line
                if line.product_id
            ]

        if len(product_ids) > 0:
            order_name = product_ids[0].name
            if len(product_ids) > 1:
                order_name += self.env._(" and %s other item(s)", len(product_ids) - 1)
        else:
            # We should still pass non-empty string to initialize the payment wizard
            order_name = "Unnamed product"

        customer_key = self.partner_id.commercial_partner_id.toss_payments_customer_key
        if not customer_key:
            customer_key = uuid4()
            self.partner_id.commercial_partner_id.toss_payments_customer_key = customer_key

        base_url = self.provider_id.get_base_url()

        return {
            'order_name': order_name,
            'partner_name': self.partner_name or "",
            'partner_email': self.partner_email or "",
            'partner_phone': self.partner_phone,
            'customer_key': customer_key,
            'success_url': urljoin(base_url, TossPaymentsController._success_url),
            'fail_url': urljoin(base_url, TossPaymentsController._fail_url),
        }

    @api.model
    def _compute_reference(self, provider_code, prefix=None, separator='-', **kwargs):
        """ Override of `payment` to ensure that Toss Payments' requirements for references are
        satisfied:
        - References can only be made of alphanumeric characters and/or '-' and '_'.
          The prefix is generated with 'tx' as default. This prevents the prefix from being
          generated based on document names that may contain non-allowed characters
          (eg: INV/2025/...).

        :param str provider_code: The code of the provider handling the transaction.
        :param str prefix: The custom prefix used to compute the full reference.
        :param str separator: The custom separator used to separate the prefix from the suffix.
        :return: The unique reference for the transaction.
        :rtype: str
        """
        if provider_code == 'toss_payments':
            prefix = payment_utils.singularize_reference_prefix()

        return super()._compute_reference(provider_code, prefix=prefix, separator=separator, **kwargs)

    @api.model
    def _extract_reference(self, provider_code, payment_data):
        """ Override of `payment` to extract reference from `payment_data` returned by the API. """
        if provider_code != 'toss_payments':
            return super()._extract_reference(provider_code, payment_data)

        return payment_data['orderId']

    def _extract_amount_data(self, payment_data):
        """ Override of `payment` to extract the amount from the payment data. """
        if self.provider_code != 'toss_payments':
            return super()._extract_amount_data(payment_data)

        return {
            'amount': float(payment_data.get("totalAmount")),
            'currency_code': "KRW",
        }

    def _apply_updates(self, payment_data):
        """Override of payment to update the transaction based on the payment data.

        Note: `self.ensure_one()` from :meth:`_process`

        :param dict payment_data: The payment data sent by the provider.
        """
        if self.provider_code != 'toss_payments':
            return super()._apply_updates(payment_data)

        payment_key = payment_data.get('paymentKey')
        if not self.provider_reference:
            self.provider_reference = payment_key

        payment_secret = payment_data.get('secret')
        if not self.toss_payments_payment_secret:
            self.toss_payments_payment_secret = payment_secret

        status = payment_data.get('status')

        if not status:
            self._set_error(self.env._("Received data with missing payment state."))
        elif status in PAYMENT_STATUS_MAPPING['done']:
            self._set_done()
        elif status in PAYMENT_STATUS_MAPPING['canceled']:
            self._set_canceled()
        elif status in PAYMENT_STATUS_MAPPING['refunded']:
            pass
        else:
            _logger.info(
                "Received data with invalid payment status (%s) for transaction %s.",
                status, self.reference,
            )

        return None
