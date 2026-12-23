from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    # "Gastos" and "Viajes y alojamiento" are the categories of the administration.
    env = api.Environment(cr, SUPERUSER_ID, {})
    for xmlid in ('hr_expense.product_product_no_cost', 'hr_expense.expense_product_travel_accommodation'):
        product = env.ref(xmlid, raise_if_not_found=False)
        if product:
            product.lotoi_approver_only = True
