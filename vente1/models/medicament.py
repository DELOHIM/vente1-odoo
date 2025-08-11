import subprocess
from odoo import models, fields, api, _
import logging
from odoo.exceptions import ValidationError
import re

_logger = logging.getLogger(__name__)


class PharmacyMedicament(models.Model):
    _name = 'vente.medicament'
    _description = 'Medicament'

    name = fields.Char(string='Article', required=True)
    description = fields.Text(string='Description')
    price = fields.Float(string="Prix d'achat (en FC)")
    stock = fields.Integer(string='Stock', default=0)
    sale_price = fields.Float(string="Prix de vente (en FC)", required=True)
    barcode = fields.Char(string="Code-barres")

    stock_alert_threshold = fields.Integer(string="Seuil d'alerte", default=2)

    # Champ pour stocker la somme des sous-totaux des ventes
    total_sales_amount = fields.Float(string="Total Sales Amount", compute='_compute_total_sales_amount', store=True)

    sale_line_ids = fields.One2many('vente.sale.line', 'medicament_id', string="Sale Lines")

    taux = fields.Float(string="Taux de change (USD -> CDF)", default=lambda self: self._default_taux())
    sale_price_cdf = fields.Float(string="Prix de vente (CDF)", compute='_compute_sale_price_cdf', store=True)
    
    @api.model
    def _default_taux(self):
        """Utilisé pour garder la dernière valeur de taux."""
        last_line = self.search([], order="id desc", limit=1)
        return last_line.taux if last_line else 2500  # Valeur par défaut si rien n'existe

    @api.depends('sale_price', 'taux')
    def _compute_sale_price_cdf(self):
        for record in self:
            if record.sale_price and record.taux:
                record.sale_price_cdf = record.sale_price * record.taux
            else:
                record.sale_price_cdf = 0.0



    @api.depends('sale_line_ids.price_subtotal')
    def _compute_total_sales_amount(self):
        for medicament in self:
            medicament.total_sales_amount = sum(line.price_subtotal for line in medicament.sale_line_ids)

    @api.model
    def get_product_by_barcode(self, barcode):
        """Recherche un produit en fonction du code-barres"""
        # Vérifie que le code-barres contient uniquement des chiffres
        if not re.match(r'^\d+$', barcode):
            raise ValidationError("Le code-barres doit contenir uniquement des chiffres.")
        
        product = self.search([('barcode', '=', barcode)], limit=1)
        if not product:
            raise ValidationError("Produit non trouvé pour le code-barres : %s" % barcode)
        return {
            'name': product.name,
            'price': product.price,
            'sale_price': product.sale_price,
            'stock': product.stock,
        }

    def write(self, vals):
        res = super().write(vals)

        for record in self:
            if 'stock' in vals and record.stock <= record.stock_alert_threshold:
                message = f"Attention, le stock du produit {record.name} est faible. Il ne reste que {record.stock} unités."
                _logger.info("🔊 Alerte stock faible : %s", message)
                record._play_alert_voice(message)

        return res

    def _play_alert_voice(self, message):
      try:
       command = [
        "PowerShell",
        "-Command",
        (
            "[System.Reflection.Assembly]::LoadWithPartialName('System.Media') | Out-Null; "
            "[System.Media.SystemSounds]::Asterisk.Play(); "
            "Start-Sleep -Milliseconds 300; "
            "Add-Type –AssemblyName System.Speech; "
            "$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "$speak.SelectVoice('Microsoft Hortense'); "
            f"$speak.Speak('{message}')"
            )
         ]
       subprocess.Popen(command, shell=True)
      except Exception as e:
            _logger.error("Erreur lors de l'exécution de l'alerte vocale : %s", e)