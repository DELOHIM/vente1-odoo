# -*- coding: utf-8 -*-
{
    'name': 'pharma management',
    'version': '1.0',
    'summary': 'Application de gestion',
    'author': 'MBALA KAZADI',
    'website':'',
    'sequence': 10,
    'category':'APPLICATION DE GESTION',
    'depends': ['sale','web', 'barcodes','sale'],

    'data':[
        # 'views/assets.xml',
         'data/ir_sequence_data.xml',                                                                     
                  'report/dmkreport.xml',
             'report/report_template.xml',
        'security/ir.model.access.csv',
            'views/vente.xml',
             'views/achat.xml',
             'views/ligne_vente.xml',
             'views/medicament.xml',
            
             'views/menu.xml',
             'report/dmkreport.xml',
             'report/report_template.xml',
             'security/pharma_security.xml'
             
         ],

   
}