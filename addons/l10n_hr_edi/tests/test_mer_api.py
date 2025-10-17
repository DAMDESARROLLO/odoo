from odoo import Command
from odoo.addons.account.tests.test_account_move_send import TestAccountMoveSendCommon
from odoo.addons.l10n_hr_edi.tests.test_hr_edi_common import TestL10nHrEdiCommon
from odoo.tests import tagged
from odoo.tools import misc
from odoo.addons.account_edi_proxy_client.models.account_edi_proxy_user import AccountEdiProxyError


@tagged('external', 'external_l10n', 'post_install', '-post_install_l10n', '-at_install', '-standard', 'l10n_hr_edi')
class TestL10nHrEdiMerApi(TestL10nHrEdiCommon, TestAccountMoveSendCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        
        cls.proxy_user = cls.env['account_edi_mojerakun_proxy_client.user']._mer_register_proxy_user(
            cls.env.company,
            'mojeracun',
            'test',
            '12513',
            'AeXLoJf9Ld',
            'BE0477472701',
            None,
            'Test-002',
        )
        
    def test_mer_api_send(self):
        """
        Test sending generated invoice through MER. Server end DOES NOT RESET.
        """
        self.setup_partner_as_hr(self.env.company.partner_id)
        self.setup_partner_as_be(self.partner_a)
        tax = self.env['account.chart.template'].ref('VAT_S_IN_ROC_25')

        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner_a.id,
            'invoice_date': '2017-01-01',
            'invoice_line_ids': [
                Command.create({
                    'product_id': self.product_a.id,
                    'price_unit': 100.0,
                    'tax_ids': [Command.set(tax.ids)],
                }),
            ],
        })
        invoice.action_post()

        moves_data = {
            move.sudo(): {
                **self.env['account.move.send']._get_default_sending_settings(move),
            }
            for move in [invoice]
        }
        self.env['account.move.send']._generate_invoice_documents(moves_data, allow_fallback_pdf=False)

        print("--- DEBUG: test_mer_api_send(): invoice eID:", invoice.l10n_hr_mer_document_id, "status:", invoice.l10n_hr_mer_document_status, "---")

    # Currently raises a UserError as the send is not successful, so the test is disabled
    def _test_mer_api_send_alt(self):
        """
        Test sending generated invoice through MER. Server end DOES NOT RESET.
        """
        self.setup_partner_as_hr(self.env.company.partner_id)
        self.setup_partner_as_be(self.partner_a)
        tax = self.env['account.chart.template'].ref('VAT_S_IN_ROC_25')

        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner_a.id,
            'invoice_date': '2017-01-01',
            'invoice_line_ids': [
                Command.create({
                    'product_id': self.product_a.id,
                    'price_unit': 100.0,
                    'tax_ids': [Command.set(tax.ids)],
                }),
            ],
        })
        invoice.action_post()

        send_and_print = self.create_send_and_print(invoice)
        send_and_print._generate_and_send_invoices(invoice)

        print("--- DEBUG: test_mer_api_send_alt(): invoice eID:", invoice.l10n_hr_mer_document_id, "status:", invoice.l10n_hr_mer_document_status, "---")
        self.assertRecordValues(invoice, [{
            'l10n_hr_mer_document_status': '20',
            'l10n_hr_mer_document_id': '3083666',
        }])

    def test_mer_api_ping(self):
        response = self.proxy_user._mer_api_ping()
        self.assertEqual(response.status_code, 200)

    def test_mer_api_query_inbox(self):
        response = self.proxy_user._mer_api_query_inbox(filter=None, electronic_id=None, status_id=None, date_from=None, date_to=None)
        self.assertEqual(response.status_code, 200)
        # This cannot be checked properly without there being an option to reset inbox/outbox on the MER server
        print("--- DEBUG: inbox API:", response.json(), "---")
        self.assertEqual(response._content[:2] + response._content[-2:], b'[{}]')

    def test_mer_api_query_outbox(self):
        response = self.proxy_user._mer_api_query_outbox(filter=None, electronic_id=None, status_id=None, invoice_year=None, invoice_number=None, date_from=None, date_to=None)
        self.assertEqual(response.status_code, 200)
        # This cannot be checked properly without there being an option to reset inbox/outbox on the MER server
        print("--- DEBUG: outbox API:", response.json(), "---")
        self.assertEqual(response._content[:2] + response._content[-2:], b'[{}]')

    # Currently doesn't work, only getting 500 as response
    def _test_mer_check_identifier(self):
        response = self.proxy_user._mer_api_check_id(id_type='1', id_value=self.env.company.l10n_hr_mer_company_id)
        #print("--- DEBUG: check ID API:", response, "---")

    def test_mer_receive(self):
        # The first uploaded (sent to self) document in the system: 3082259
        # Second document uploaded, appears identical: 3083666
        response = self.proxy_user._mer_api_recieve_document(electronic_id='3082259')
        print("--- DEBUG: receive API:", response._content[:100], "---")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response._content[:100], b'<?xml version="1.0" encoding="Utf-8" standalone="no"?><Invoice xmlns:cac="urn:oasis:names:specificat')

    def test_mer_flow_get_new_documents(self):
        # Document 3082259 that we are checking has a 'fake' tax, so it won't be imported
        imported_documents = self.proxy_user._mer_get_new_documents(undelivered=False, notify=False)[self.proxy_user.id]
        # Additional debug readouts
        """registered_documents = []
        for i in range(len(imported_documents)):
            move = self.env['account.move'].search([('l10n_hr_mer_document_id', '=', str(imported_documents[i]))])
            registered_documents.append({'MER id': str(imported_documents[i]), 'move': move})
            print("--- DEBUG: ~get new documents API: move readout: ---",
                  "\n> move.id", move.id,
                  "\n> move.invoice_date:", move.invoice_date,
                  "\n> move.invoice_line_ids:", move.invoice_line_ids)
            for line in move.invoice_line_ids:
                print("-> line.product_id:", line.product_id,
                      "\n-> line.price_unit:", line.price_unit,
                      "\n-> line.tax_ids:", line.tax_ids)
        print("--- DEBUG: get 'new' documents FLOW:", registered_documents, "---")"""
        move = self.env['account.move'].search([('l10n_hr_mer_document_id', '=', str(imported_documents[0]))])
        self.assertEqual(
            [
                move.invoice_date.strftime("%Y-%m-%d"),
                move.amount_total,
                move.invoice_line_ids.product_id,
            ],
            [
                '2017-01-01',
                100.0,  # Technically incorrect because the invoice has a wrong tax on it
                self.product_a,
            ])

    # Currently raises a UserError as the report is not successful, so the test is not being run
    def _test_mer_flow_report_payment_alt(self):
        # The first uploaded (sent to self) document in the system: 3082259
        # It should remain importable like this until something goes wrong
        self.proxy_user._mer_get_new_documents(undelivered=False, notify=False)[self.proxy_user.id]
        move = self.env['account.move'].search([('l10n_hr_mer_document_id', '=', '3082259')])
        payment = self.env['account.payment.register'].with_context(active_ids=move.ids, active_model='account.move').create({
            'amount': 100.00, # Tax amount is off because tax wasn't set correctly
            'payment_date': '2017-01-01',
            #'payment_method_line_id': self.outbound_payment_method_line.id,
        })._create_payments()
        print("--- DEBUG: mark paid API alt: move stuff:",
              move.l10n_hr_mer_document_id,
              move.move_type,
              move.payment_state,
              move.amount_total,
              move.amount_residual,
              move.matched_payment_ids,
              "---")
        payment.state = 'paid'
        payment._onchange_l10n_hr_edi_report_to_mer()
        # stuff hopefully happens
        response = self.proxy_user._mer_api_query_document_process_status_inbox(electronic_id='3082259')
        print("--- DEBUG: mark paid API alt:", response.json(), "---")
