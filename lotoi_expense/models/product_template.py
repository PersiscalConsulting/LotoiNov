from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    lotoi_notify_reimbursement = fields.Boolean(
        string='Avisar al cargar (reintegro)',
        help='Al guardar un gasto de esta categoría se crea una actividad a los usuarios '
             'elegidos en Ajustes > Gastos.',
    )
    lotoi_approver_only = fields.Boolean(
        string='Solo para quien aprueba gastos',
        help='Los usuarios que no aprueban gastos no pueden cargar gastos con esta categoría.',
    )
