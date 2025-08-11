from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta

class PharmacySale(models.Model):
    _name = 'vente.sale'
    _description = 'Pharmacy Sale'

    name = fields.Char(string="Sale Reference", required=True, copy=False, readonly=True, default=lambda self: ('New'))
    customer_id = fields.Many2one('vente.client', string="Client", required=True)
    sale_date = fields.Datetime(string="Date", default=fields.Datetime.now, required=True)
    medicament_ids = fields.One2many('vente.sale.line', 'sale_id', string="Articles")
    total_amount = fields.Float(string="Total (en usd)", compute='_compute_total_amount', store=True)
    company_id = fields.Many2one('res.company', string='Company')
    total_cdf = fields.Float(string="Total en cdf", compute='_compute_total_cdf', store=True)
    exchange_rate = 2900


    @api.model
    def create(self, vals):
        # Génération automatique de la référence de vente
        if vals.get('name', 'New') == 'New':
            today = datetime.today()
            date_str = today.strftime('%d/%m/%Y')  # Format de la date : 21/08/2024
            sequence = self.env['ir.sequence'].next_by_code('vente.sale')
            vals['name'] = 'Fac{}/{}'.format(sequence, date_str)

        # Création de la vente et vérification du stock
        res = super(PharmacySale, self).create(vals)
        for line in res.medicament_ids:
            if line.medicament_id.stock < line.quantity:
                raise ValidationError("Not enough stock for %s" % line.medicament_id.name)
            line.medicament_id.stock -= line.quantity
        return res

    @api.depends('medicament_ids.price_subtotal')
    def _compute_total_amount(self):
        for sale in self:
            total_usd = sum(line.price_subtotal for line in sale.medicament_ids)
            sale.total_amount = total_usd  # en USD

    @api.depends('total_amount')
    def _compute_total_cdf(self):
        for sale in self:
            sale.total_cdf = sale.total_amount * self.exchange_rate

    @api.onchange('medicament_ids')
    def _onchange_medicament_ids(self):
        """Fusionner automatiquement les lignes du même médicament."""
        if self.medicament_ids:
            seen = {}
            to_remove = self.env['vente.sale.line']
            for line in self.medicament_ids:
                key = line.medicament_id.id
                if key in seen:
                    # Incrémenter la quantité de la ligne déjà vue
                    seen[key].quantity += line.quantity
                    to_remove += line
                else:
                    seen[key] = line
            # Supprimer les lignes en double
            self.medicament_ids -= to_remove        

    class PharmacyClient(models.Model):
         _name = 'vente.client'
         _description = 'Pharmacy Client'
         _rec_name = 'name'
         
         name = fields.Char(string="Nom du Client", required=True)
         phone = fields.Char(string="Téléphone")
         adress = fields.Char(string="Adresse")
         date_of_birth = fields.Date(string="Date de Naissance")
         gender = fields.Selection([
        ('male', 'Homme'),
        ('female', 'Femme'),
        ('other', 'Autre')
    ], string="Genre")

    