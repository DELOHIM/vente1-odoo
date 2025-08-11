from odoo import models, fields, api

class PharmacyPurchase(models.Model):
    _name = 'vente.purchase'
    _description = 'Pharmacy Purchase'

    name = fields.Char(string="Purchase Reference", required=True, copy=False, readonly=True, default=lambda self: ('New'))
    supplier_name = fields.Char(string="Non du Fournisseur", required=True)
    purchase_date = fields.Datetime(string="Date d\'achat", default=fields.Datetime.now, required=True)
    medicament_ids = fields.One2many('vente.purchase.line', 'purchase_id', string="Articles")
    total_amount = fields.Float(string="Montant total(en FC)", compute='_compute_total_amount', store=True)

    @api.model
    def create(self, vals):
        res = super(PharmacyPurchase, self).create(vals)
        for line in res.medicament_ids:
            line.medicament_id.stock += line.quantity
        return res

    @api.depends('medicament_ids.price_subtotal')
    def _compute_total_amount(self):
        for purchase in self:
            purchase.total_amount = sum(line.price_subtotal for line in purchase.medicament_ids)


class PharmacyPurchaseLine(models.Model):
    _name = 'vente.purchase.line'
    _description = 'Pharmacy Purchase Line'

    purchase_id = fields.Many2one('vente.purchase', string="Purchase Reference", required=True, ondelete='cascade')
    medicament_id = fields.Many2one('vente.medicament', string="Articles", required=True)
    quantity = fields.Integer(string="Quantité", required=True, default=1)
    price_unit = fields.Float(string="Prix d\'achat (en FC)", related='medicament_id.price', readonly=True)
    sale_price = fields.Float(string="Prix de vente(en FC)", related='medicament_id.sale_price', readonly=True)  # Correction
    price_subtotal = fields.Float(string="Total (en FC)", compute='_compute_price_subtotal', store=True)
    profit = fields.Float(string="Profit (en FC)", compute='_compute_profit', store=True)

    @api.depends('quantity', 'price_unit')
    def _compute_price_subtotal(self):
        for line in self:
            line.price_subtotal = line.quantity * line.price_unit

    @api.depends('sale_price', 'price_unit', 'quantity')
    def _compute_profit(self):
        for line in self:
            # Le bénéfice est la différence entre le prix de vente et le prix d'achat multipliée par la quantité
            line.profit = (line.sale_price - line.price_unit) * line.quantity
