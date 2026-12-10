from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    lotoi_notify_reimbursement = fields.Boolean(
        string='Avisar al enviar (reintegro)',
        help='Al enviar un gasto de esta categoría se crea una actividad a los usuarios '
             'elegidos en Ajustes > Gastos.',
    )
