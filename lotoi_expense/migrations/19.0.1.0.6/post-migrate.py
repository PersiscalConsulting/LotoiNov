from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    # The reimbursement category already exists: turn its notice on.
    env = api.Environment(cr, SUPERUSER_ID, {})
    env['product.template'].with_context(active_test=False).search([
        ('name', '=', 'Reintegro empleados'),
        ('can_be_expensed', '=', True),
    ]).write({'lotoi_notify_reimbursement': True})
