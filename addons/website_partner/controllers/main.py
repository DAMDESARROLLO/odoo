# -*- coding: utf-8 -*-

import werkzeug.urls

from odoo import http
from odoo.addons.web.models.markup_data import MarkupData
from odoo.http import request
from odoo.tools.json import scriptsafe as json_scriptsafe


class WebsitePartnerPage(http.Controller):

    # Do not use semantic controller due to SUPERUSER_ID
    @http.route(['/partners/<partner_id>'], type='http', auth="public", website=True)
    def partners_detail(self, partner_id, **post):
        current_slug = partner_id
        _, partner_id = request.env['ir.http']._unslug(partner_id)
        if partner_id:
            partner_sudo = request.env['res.partner'].sudo().browse(partner_id)
            is_website_restricted_editor = request.env.user.has_group('website.group_website_restricted_editor')
            if partner_sudo.exists() and (partner_sudo.website_published or is_website_restricted_editor):
                partner_slug = request.env['ir.http']._slug(partner_sudo)
                if partner_slug != current_slug:
                    return request.redirect('/partners/%s' % partner_slug)
                values = {
                    'main_object': partner_sudo,
                    'partner': partner_sudo,
                    'edit_page': False,
                    'partner_structured_data_json': self._prepare_partner_structured_data(partner_sudo),
                }
                return request.render("website_partner.partner_page", values)
        raise request.not_found()

    def _prepare_partner_structured_data(self, partner):
        website = request.website
        name = partner.display_name or partner.name
        if not name:
            return False
        base_url = website.get_base_url()
        website_url = partner.website or ''
        if website_url and not website_url.startswith(("http://", "https://")):
            website_url = werkzeug.urls.join(base_url, website_url)
        image_url = website.image_url(partner, 'image_512')
        image_url = f'{base_url}{image_url}' if image_url else None

        payload = MarkupData.organization(
            name=name,
            url=website_url or base_url,
            logo=image_url,
        )
        phones = [phone for phone in (partner.phone, partner.mobile) if phone]
        if phones:
            payload['telephone'] = ' / '.join(phones)
        if partner.email:
            payload['email'] = partner.email

        address_fields = {
            'streetAddress': partner.street and partner.street.strip(),
            'postalCode': partner.zip and partner.zip.strip(),
            'addressLocality': partner.city and partner.city.strip(),
            'addressRegion': partner.state_id and partner.state_id.name,
            'addressCountry': partner.country_id and partner.country_id.name,
        }
        address = {key: value for key, value in address_fields.items() if value}
        if address:
            payload['address'] = {
                '@type': 'PostalAddress',
                **address,
            }
        return json_scriptsafe.dumps(payload, indent=2)
