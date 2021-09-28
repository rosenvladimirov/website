# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.addons import decimal_precision as dp
from odoo.tools import pycompat


class ProductAttribute(models.Model):
    _inherit = ['product.attribute', 'website.published.mixin']
    _name = 'product.attribute'

    website_published = fields.Boolean(default=True, help="Check this if you want to show variant for this attribute on website.")


class ProductAttributeValue(models.Model):
    _inherit = "product.attribute.value"

    website_published = fields.Boolean(default=True, help="Check this if you want to show variant for this attribute on website.")


class ProductTemplateAttributeValue(models.Model):
    _inherit = "product.template.attribute.value"

    # price fields
    # list_extra_price: catalog price, user defined
    list_extra_price = fields.Float(
        'Price', compute='_compute_template_price', digits=dp.get_precision('Product Price'))

    @api.multi
    def _compute_extra_price(self):
        prices = self._compute_extra_price_no_inverse()
        for attribute in self:
            attribute.list_extra_price = prices.get(attribute.id, 0.0)

    @api.multi
    def _compute_extra_price_no_inverse(self):
        """The _compute_extra_price writes the 'list_price' field with an inverse method
        This method allows computing the price without writing the 'list_price'
        """
        prices = {}
        pricelist_id_or_name = self._context.get('pricelist')
        if pricelist_id_or_name:
            pricelist = None
            partner = self.env.context.get('partner')
            quantity = self.env.context.get('quantity', 1.0)

            # Support context pricelists specified as display_name or ID for compatibility
            if isinstance(pricelist_id_or_name, pycompat.string_types):
                pricelist_data = self.env['product.pricelist'].name_search(pricelist_id_or_name, operator='=', limit=1)
                if pricelist_data:
                    pricelist = self.env['product.pricelist'].browse(pricelist_data[0][0])
            elif isinstance(pricelist_id_or_name, pycompat.integer_types):
                pricelist = self.env['product.pricelist'].browse(pricelist_id_or_name)

            if pricelist:
                quantities = [quantity] * len(self)
                partners = [partner] * len(self)
                prices = pricelist.with_context(dict(self._context, extra_price_list=True)).get_products_price(self.mapped("product_tmpl_id"), quantities, partners)

        return prices
