from odoo import _, api, models
from odoo.exceptions import AccessError


class AccountAnalyticAccount(models.Model):
    _inherit = 'account.analytic.account'

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        # The "Nuevo" button of the "Referencia" field asks for it: a work made
        # from there must belong to the "Obras" plan or it would not be listed.
        if self.env.context.get('lotoi_obra_create') and 'plan_id' in fields_list:
            plan = self.env.ref('lotoi_obras.analytic_plan_obras', raise_if_not_found=False)
            if plan:
                res['plan_id'] = plan.id
        return res

    @api.model_create_multi
    def create(self, vals_list):
        plan = self.env.ref('lotoi_obras.analytic_plan_obras', raise_if_not_found=False)
        if (
            plan
            and not self.env.su
            and not self.env.user.has_group('lotoi_obras.group_obra_manager')
            and any(vals.get('plan_id') == plan.id for vals in vals_list)
        ):
            raise AccessError(_('Solo los gestores de obras pueden crear obras.'))
        return super().create(vals_list)
