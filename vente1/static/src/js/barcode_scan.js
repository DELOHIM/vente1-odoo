odoo.define('your_module_name.barcode_scan', function(require) {
    "use strict";

    const rpc = require('web.rpc');
    const fieldRegistry = require('web.field_registry');
    const basicFields = require('web.basic_fields');

    // Ajoute un champ personnalisé qui intercepte le scan
    const BarcodeField = basicFields.FieldChar.extend({
        events: _.extend({}, basicFields.FieldChar.prototype.events, {
            'input': '_onBarcodeInput',
        }),

        _onBarcodeInput: function(event) {
            const barcode = this.$input.val();
            if (barcode.length >= 5) {  // Remplacez avec la longueur minimale de votre code-barres
                rpc.query({
                    model: 'vente.medicament',
                    method: 'search_read',
                    domain: [['barcode', '=', barcode]],
                    fields: ['id', 'name', 'price', 'sale_price', 'stock'],
                }).then(result => {
                    if (result.length > 0) {
                        const product = result[0];

                        // Cherche si le produit est déjà dans la liste
                        let lineExists = false;
                        this.trigger_up('field_changed', {
                            data: {
                                medicament_id: product.id,
                                quantity: lineExists ? current_quantity + 1 : 1,
                                price_unit: product.price,
                                sale_price: product.sale_price,
                                profit: (product.sale_price - product.price)
                            }
                        });
                    }
                });
            }
        },
    });

    fieldRegistry.add('barcode_field', BarcodeField);
});
