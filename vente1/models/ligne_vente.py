from odoo import models, fields, api
from odoo.exceptions import ValidationError

class PharmacySaleLine(models.Model):
    _name = 'vente.sale.line'
    _description = 'Pharmacy Sale Line'

    sale_id = fields.Many2one('vente.sale', string="Sale Reference", required=True, ondelete='cascade')
    medicament_id = fields.Many2one('vente.medicament', string="Articles", required=True)
    barcode = fields.Char(string="Code-barres")
    quantity = fields.Integer(string="Quantité", required=True, default=1)
    price_unit = fields.Float(string="Prix d'achat (en USD)", related='medicament_id.price', readonly=True)
    sale_price = fields.Float(string="Prix de vente (en USD)", related='medicament_id.sale_price', readonly=True)
    price_subtotal = fields.Float(string="Total (en USD)", compute='_compute_price_subtotal', store=True)
    profit = fields.Float(string="Profit (en USD)", compute='_compute_profit', store=True)
    price_subtotal_cdf = fields.Float(string="Total (en CDF)", compute='_compute_price_subtotal_cdf', store=True)
    taux = fields.Float(string="Taux de change (USD -> CDF)", default=lambda self: self._default_taux())
    sale_price_cdf = fields.Float(string="Prix de vente (CDF)", compute='_compute_sale_price_cdf', store=True)

    

  



    @api.model
    def _default_taux(self):
        """Utilisé pour garder la dernière valeur de taux."""
        last_line = self.search([], order="id desc", limit=1)
        return last_line.taux if last_line else 2900  # 2800 par défaut

    @api.depends('quantity', 'sale_price')
    def _compute_price_subtotal(self):
        for line in self:
            line.price_subtotal = line.quantity * line.sale_price

    @api.depends('sale_price', 'taux')
    def _compute_sale_price_cdf(self):
        for line in self:
            line.sale_price_cdf = line.sale_price * line.taux if line.sale_price and line.taux else 0.0

    @api.depends('price_subtotal', 'taux')
    def _compute_price_subtotal_cdf(self):
        for line in self:
            line.price_subtotal_cdf = line.price_subtotal * line.taux if line.price_subtotal and line.taux else 0.0

    @api.depends('sale_price', 'price_unit')
    def _compute_profit(self):
        for line in self:
            line.profit = (line.sale_price - line.price_unit) if line.sale_price and line.price_unit else 0.0


    
    @api.onchange('barcode')
    def _onchange_barcode(self):
      if self.barcode:
        product = self.env['vente.medicament'].search([('barcode', '=', self.barcode)], limit=1)
        if product:
            self.medicament_id = product.id
            self.quantity = 1

            # Ajout temporaire dans la vente
            # Odoo n'ajoute pas encore automatiquement cette ligne tant que la saisie n'est pas confirmée
            # Donc on force la logique de fusion après l'affectation
            if self.sale_id:
                self.sale_id._onchange_medicament_ids()

        # Vider le champ pour pouvoir scanner un autre produit
        self.barcode = False