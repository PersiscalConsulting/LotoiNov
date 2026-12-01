from odoo import models

APPROVAL_ACTIVITY = 'lotoi_purchase.mail_activity_type_purchase_approval'


class PurchaseOrder(models.Model):
    """Warn the approvers of an order that waits for approval.

    The two-step approval of Odoo leaves the order in "To Approve" without
    telling anybody; Lotoi was used to getting an activity.
    """
    _inherit = 'purchase.order'

    def write(self, vals):
        if 'state' not in vals:
            return super().write(vals)
        was_waiting = self.filtered(lambda order: order.state == 'to approve')
        res = super().write(vals)
        if vals['state'] == 'to approve':
            (self - was_waiting)._lotoi_request_approval()
        else:
            was_waiting._lotoi_close_approval(approved=vals['state'] == 'purchase')
        return res

    def _lotoi_approvers(self):
        self.ensure_one()
        group = self.env.ref('purchase.group_purchase_manager')
        return group.sudo().all_user_ids.filtered(
            lambda user: user.active and not user.share and self.company_id in user.company_ids)

    def _lotoi_request_approval(self):
        for order in self:
            warned = order.activity_search([APPROVAL_ACTIVITY]).user_id
            for user in order._lotoi_approvers():
                if user not in warned:
                    order.activity_schedule(APPROVAL_ACTIVITY, user_id=user.id)

    def _lotoi_close_approval(self, approved):
        """Mark as done the activity of who approved and remove the other ones."""
        if not self:
            return
        if approved:
            self.activity_feedback([APPROVAL_ACTIVITY], user_id=self.env.uid)
        self.activity_unlink([APPROVAL_ACTIVITY])
