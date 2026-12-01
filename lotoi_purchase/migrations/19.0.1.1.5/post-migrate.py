from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    # Orders that were already waiting for approval get their activity too.
    env = api.Environment(cr, SUPERUSER_ID, {})
    env['purchase.order'].search([('state', '=', 'to approve')])._lotoi_request_approval()
