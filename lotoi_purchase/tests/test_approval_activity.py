from odoo import Command
from odoo.tests import TransactionCase, new_test_user, tagged

APPROVAL_ACTIVITY = 'lotoi_purchase.mail_activity_type_purchase_approval'


@tagged('post_install', '-at_install')
class TestApprovalActivity(TransactionCase):
    """An order waiting for approval warns the purchase administrators."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.company.write({'po_double_validation': 'two_step', 'po_double_validation_amount': 0})
        cls.buyer = new_test_user(cls.env, 'lotoi_buyer', groups='purchase.group_purchase_user')
        cls.approver = new_test_user(cls.env, 'lotoi_approver', groups='purchase.group_purchase_manager')
        cls.partner = cls.env['res.partner'].create({'name': 'Proveedor prueba aprobación'})
        cls.product = cls.env['product.product'].create({'name': 'Producto prueba aprobación', 'type': 'consu'})

    def _waiting_order(self):
        order = self.env['purchase.order'].with_user(self.buyer).create({
            'partner_id': self.partner.id,
            'order_line': [Command.create({
                'product_id': self.product.id, 'product_qty': 1, 'price_unit': 100,
            })],
        })
        order.button_confirm()
        self.assertEqual(order.state, 'to approve')
        return order.sudo()

    def _activities(self, order):
        return order.activity_search([APPROVAL_ACTIVITY])

    def test_each_approver_gets_one_activity(self):
        order = self._waiting_order()
        users = self._activities(order).mapped('user_id')
        self.assertIn(self.approver, users)
        self.assertNotIn(self.buyer, users)
        order._lotoi_request_approval()
        self.assertEqual(len(self._activities(order)), len(users))

    def test_approving_closes_the_activities(self):
        order = self._waiting_order()
        order.with_user(self.approver).button_approve()
        self.assertEqual(order.state, 'purchase')
        self.assertFalse(self._activities(order))

    def test_cancelling_removes_the_activities(self):
        order = self._waiting_order()
        order.with_user(self.approver).button_cancel()
        self.assertFalse(self._activities(order))
