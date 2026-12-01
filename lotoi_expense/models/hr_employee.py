from odoo import models
from odoo.fields import Domain

GROUP_LOAD_FOR_OTHERS = 'lotoi_expense.group_load_for_others'


def _all_employees_domain(env):
    # Same domain Odoo gives to the approvers who can see every employee.
    return Domain('company_id', '=', False) | Domain('company_id', 'child_of', env.company.root_id.id)


# Odoo only lets a user choose himself on an expense unless he has an approver
# role. The users of the "load for others" group can choose any employee. The
# search is defined on two models: the expense form uses the public one for the
# users who are not HR officers.
class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    def _search_filter_for_expense(self, operator, value):
        if operator == 'in' and self.env.user.has_group(GROUP_LOAD_FOR_OTHERS):
            return _all_employees_domain(self.env)
        return super()._search_filter_for_expense(operator, value)


class HrEmployeePublic(models.Model):
    _inherit = 'hr.employee.public'

    def _search_filter_for_expense(self, operator, value):
        if operator == 'in' and self.env.user.has_group(GROUP_LOAD_FOR_OTHERS):
            return _all_employees_domain(self.env)
        return super()._search_filter_for_expense(operator, value)
