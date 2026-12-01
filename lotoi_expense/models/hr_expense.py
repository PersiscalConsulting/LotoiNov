from odoo import fields, models

from .hr_employee import GROUP_LOAD_FOR_OTHERS


class HrExpense(models.Model):
    _inherit = 'hr.expense'

    # Same technical name and type as the field created with Odoo Studio, so
    # the existing column (and its data) is reused when the module is installed.
    x_studio_reference = fields.Char(string='Reference')

    def _compute_is_editable(self):
        super()._compute_is_editable()
        # Odoo only lets a user edit a draft expense of another employee when he
        # is its approver. Whoever loads expenses for others can edit the draft
        # ones he loaded (and the new one he is filling in).
        if not self.env.user.has_group(GROUP_LOAD_FOR_OTHERS):
            return
        for expense in self:
            if (
                expense.company_id
                and expense.state == 'draft'
                and (not expense.create_uid or expense.create_uid == self.env.user)
            ):
                expense.is_editable = True
