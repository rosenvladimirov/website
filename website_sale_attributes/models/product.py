# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
from odoo import api, fields, models, tools, _
from odoo.addons import decimal_precision as dp


class ProductProduct(models.Model):
    _inherit = "product.product"

    # price_extra: catalog extra value only, sum of variant extra attributes
    lst_extra_price = fields.Float(
        'Variant Price Extra', compute='_compute_product_lst_price_extra',
        digits=dp.get_precision('Product Price'),
        help="This is the sum of the extra price of all attributes")

    @api.depends('product_template_attribute_value_ids.price_extra')
    def _compute_product_lst_price_extra(self):
        for product in self:
            product.lst_extra_price = sum(product.mapped('product_template_attribute_value_ids.lst_extra_price'))

    @api.multi
    def price_compute(self, price_type, uom=False, currency=False, company=False):
            if self._context.get('extra_price_list'):
                    price_type = 'lst_extra_price'
                    if not uom and self._context.get('uom'):
                            uom = self.env['uom.uom'].browse(self._context['uom'])
                    if not currency and self._context.get('currency'):
                            currency = self.env['res.currency'].browse(self._context['currency'])
                    products = self.with_context(force_company=company and company.id or self._context.get('force_company', self.env.user.company_id.id)).sudo()
                    prices = dict.fromkeys(self.ids, 0.0)
                    for product in products:
                            prices[product.id] = product[price_type] or 0.0
                            if uom:
                                    prices[product.id] = product.uom_id._compute_price(prices[product.id], uom)
                            # Convert from current user company currency to asked one
                            # This is right cause a field cannot be in more than one currency
                            if currency:
                                    prices[product.id] = product.currency_id._convert(
                                            prices[product.id], currency, product.company_id, fields.Date.today())
                    return prices
            else:
                    return super(ProductProduct, self).price_compute(self, price_type, uom=uom, currency=currency, company=company)
