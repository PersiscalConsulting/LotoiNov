from odoo import Command
from odoo.tests import TransactionCase, new_test_user, tagged

GROUP = 'lotoi_expense.group_reimbursement_notice'
ACTIVITY = 'lotoi_expense.mail_activity_type_reimbursement'


@tagged('post_install', '-at_install')
class TestReimbursementNotice(TransactionCase):
    """Sending a reimbursement warns the chosen users, and nothing else does."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.reviewer = new_test_user(cls.env, 'lotoi_reviewer', groups=f'base.group_user,{GROUP}')
        cls.worker = new_test_user(cls.env, 'lotoi_worker', groups='base.group_user')
        cls.employee = cls.env['hr.employee'].create({'name': 'Empleado prueba', 'user_id': cls.worker.id})
        cls.reimbursement = cls.env['product.product'].create({
            'name': 'Reintegro prueba', 'can_be_expensed': True, 'lotoi_notify_reimbursement': True,
        })
        cls.other = cls.env['product.product'].create({'name': 'Otro gasto prueba', 'can_be_expensed': True})

    def _send(self, product):
        expense = self.env['hr.expense'].with_user(self.worker).create({
            'name': 'Gasto de prueba',
            'employee_id': self.employee.id,
            'product_id': product.id,
            'total_amount_currency': 100.0,
        })
        expense.action_submit()
        return expense.sudo()

    def _activities(self, expense):
        return expense.activity_search([ACTIVITY])

    def test_sending_a_reimbursement_warns_the_reviewer(self):
        expense = self._send(self.reimbursement)
        self.assertEqual(self._activities(expense).user_id, self.reviewer)

    def test_a_draft_does_not_warn(self):
        expense = self.env['hr.expense'].create({
            'name': 'Borrador', 'employee_id': self.employee.id,
            'product_id': self.reimbursement.id, 'total_amount_currency': 100.0,
        })
        self.assertFalse(self._activities(expense))

    def test_another_category_does_not_warn(self):
        self.assertFalse(self._activities(self._send(self.other)))

    def test_it_is_not_warned_twice(self):
        expense = self._send(self.reimbursement)
        expense._lotoi_notify_reimbursement()
        self.assertEqual(len(self._activities(expense)), 1)

    def test_going_back_to_draft_removes_the_notice(self):
        expense = self._send(self.reimbursement)
        expense._do_reset_approval()
        self.assertEqual(expense.state, 'draft')
        self.assertFalse(self._activities(expense))

    def test_the_users_are_chosen_in_the_settings(self):
        other = new_test_user(self.env, 'lotoi_reviewer_2', groups='base.group_user')
        self.env['res.config.settings'].create({
            'lotoi_reimbursement_user_ids': [Command.set([other.id])],
        }).execute()
        self.assertEqual(self.env.ref(GROUP).user_ids, other)
