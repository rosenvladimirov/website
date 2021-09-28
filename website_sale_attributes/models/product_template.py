# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.addons import decimal_precision as dp
from odoo import api, fields, models, tools, _


class ProductTemplate(models.Model):
    _inherit = "product.template"

    websitea_extra_price = fields.Float('Website price', compute='_website_extra_price', digits=dp.get_precision('Product Price'))

    def _website_extra_price(self):
        current_website = self.env['website'].get_current_website()
        for template in self.with_context(website_id=current_website.id):
            res = template._get_combination_info()
            template.websitea_extra_price = res.get('extra_price')
            template.website_public_extra_price = res.get('list_extra_price')

    @api.multi
    def price_compute(self, price_type, uom=False, currency=False, company=False):
            if self._context.get('extra_price_list'):
                    if not uom and self._context.get('uom'):
                            uom = self.env['uom.uom'].browse(self._context['uom'])
                    if not currency and self._context.get('currency'):
                            currency = self.env['res.currency'].browse(self._context['currency'])
                    templates = self.with_context(force_company=company and company.id or self._context.get('force_company', self.env.user.company_id.id)).sudo()
                    if not company:
                            if self._context.get('force_company'):
                                    company = self.env['res.company'].browse(self._context['force_company'])
                            else:
                                    company = self.env.user.company_id
                    date = self.env.context.get('date') or fields.Date.today()
                    prices = dict.fromkeys(self.ids, 0.0)
                    combination = templates._get_first_possible_combination(False)
                    for template in templates:
                            prices[template.id] += sum([v.list_extra_price or 0.0 for v in combination])
                            if uom:
                                    prices[template.id] = template.uom_id._compute_price(prices[template.id], uom)
                            # Convert from current user company currency to asked one
                            # This is right cause a field cannot be in more than one currency
                            if currency:
                                    prices[template.id] = template.currency_id._convert(prices[template.id], currency, company, date)
                    return prices
            else:
                    return super(ProductTemplate, self).price_compute(price_type, uom=uom, currency=currency, company=company)