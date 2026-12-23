from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

from .hr_employee import GROUP_LOAD_FOR_OTHERS

GROUP_REIMBURSEMENT_NOTICE = 'lotoi_expense.group_reimbursement_notice'
ACTIVITY_REIMBURSEMENT = 'lotoi_expense.mail_activity_type_reimbursement'
# Who approves expenses is also who sends them and uses the restricted categories.
GROUP_APPROVER = 'hr_expense.group_hr_expense_team_approver'


class HrExpense(models.Model):
    _inherit = 'hr.expense'

    # Same technical name and type as the field created with Odoo Studio, so
    # the existing column (and its data) is reused when the module is installed.
    x_studio_reference = fields.Char(string='Reference')

    def _lotoi_is_approver(self):
        # Not env.su: Odoo checks the constraints as superuser, so it is the
        # real user who has to be looked at.
        return self.env.user._is_superuser() or self.env.user.has_group(GROUP_APPROVER)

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

    @api.constrains('product_id')
    def _check_lotoi_approver_only_category(self):
        if self._lotoi_is_approver():
            return
        if any(expense.product_id.lotoi_approver_only for expense in self):
            raise ValidationError(
                'La categoría Gastos o Viajes y alojamiento es solo para administración. '
                'Elegí Reintegro empleados.')

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get('lotoi_from_attachments') and not self._lotoi_is_approver():
            self._lotoi_use_reimbursement_category(vals_list)
        expenses = super().create(vals_list)
        expenses._lotoi_notify_reimbursement()
        return expenses

    def write(self, vals):
        res = super().write(vals)
        if 'product_id' in vals:
            drafts = self.filtered(lambda expense: expense.state == 'draft')
            drafts.filtered(lambda expense: not expense.product_id.lotoi_notify_reimbursement).sudo().activity_unlink(
                [ACTIVITY_REIMBURSEMENT])
            drafts._lotoi_notify_reimbursement()
        return res

    @api.model
    def create_expense_from_attachments(self, attachment_ids=None, view_type='list'):
        # Odoo picks the generic category for an uploaded receipt, which only
        # approvers can use.
        return super(HrExpense, self.with_context(lotoi_from_attachments=True)).create_expense_from_attachments(
            attachment_ids=attachment_ids, view_type=view_type)

    def _lotoi_use_reimbursement_category(self, vals_list):
        Product = self.env['product.product']
        reimbursement = Product.search(
            [('can_be_expensed', '=', True), ('lotoi_notify_reimbursement', '=', True)], limit=1)
        if not reimbursement:
            return
        for vals in vals_list:
            if Product.browse(vals.get('product_id')).lotoi_approver_only:
                vals['product_id'] = reimbursement.id

    def action_submit(self):
        if not self._lotoi_is_approver():
            raise UserError('Los gastos los envía administración. Con guardarlo ya queda avisada.')
        return super().action_submit()

    def _lotoi_notify_reimbursement(self):
        """Warn the users chosen in the settings that a reimbursement was loaded."""
        group = self.env.ref(GROUP_REIMBURSEMENT_NOTICE)
        users = group.sudo().all_user_ids.filtered(lambda user: user.active and not user.share)
        reimbursements = self.filtered(
            lambda expense: expense.state == 'draft' and expense.product_id.lotoi_notify_reimbursement)
        for expense in reimbursements.sudo():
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
        # Sending the reimbursement closes the notice; a refused one has nothing left to do.
        self.filtered(lambda expense: expense.state in ('submitted', 'approved')).sudo().activity_feedback(
            [ACTIVITY_REIMBURSEMENT])
        self.filtered(lambda expense: expense.state == 'refused').sudo().activity_unlink(
            [ACTIVITY_REIMBURSEMENT])
        return res
