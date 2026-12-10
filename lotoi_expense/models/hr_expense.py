from odoo import fields, models

from .hr_employee import GROUP_LOAD_FOR_OTHERS

GROUP_REIMBURSEMENT_NOTICE = 'lotoi_expense.group_reimbursement_notice'
ACTIVITY_REIMBURSEMENT = 'lotoi_expense.mail_activity_type_reimbursement'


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

    def action_submit(self):
        res = super().action_submit()
        self._lotoi_notify_reimbursement()
        return res

    def _lotoi_notify_reimbursement(self):
        """Warn the users chosen in the settings that a reimbursement was sent."""
        group = self.env.ref(GROUP_REIMBURSEMENT_NOTICE)
        users = group.sudo().all_user_ids.filtered(lambda user: user.active and not user.share)
        for expense in self.filtered(lambda expense: expense.product_id.lotoi_notify_reimbursement).sudo():
            warned = expense.activity_search([ACTIVITY_REIMBURSEMENT]).user_id
            for user in users:
                if user == self.env.user or user in warned or expense.company_id not in user.company_ids:
                    continue
                expense.activity_schedule(
                    ACTIVITY_REIMBURSEMENT,
                    user_id=user.id,
                    summary='Reintegro de %s' % expense.employee_id.name,
                )

    def update_activities_and_mails(self):
        res = super().update_activities_and_mails()
        # A reimbursement that goes back to draft or is refused has nothing to review.
        self.filtered(lambda expense: expense.state in ('draft', 'refused')).sudo().activity_unlink(
            [ACTIVITY_REIMBURSEMENT])
        return res
