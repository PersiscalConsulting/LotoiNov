from odoo import Command
from odoo.exceptions import UserError, ValidationError
from odoo.tests import TransactionCase, new_test_user, tagged

GROUP = 'lotoi_expense.group_reimbursement_notice'
ACTIVITY = 'lotoi_expense.mail_activity_type_reimbursement'


@tagged('post_install', '-at_install')
class TestReimbursementNotice(TransactionCase):
    """Saving a reimbursement warns the reviewer, who is the one that sends it."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.reviewer = new_test_user(
            cls.env, 'lotoi_reviewer', groups=f'base.group_user,hr_expense.group_hr_expense_user,{GROUP}')
        # Only the test reviewer, whoever is chosen in the database.
        cls.env.ref(GROUP).user_ids = cls.reviewer
        cls.worker = new_test_user(cls.env, 'lotoi_worker', groups='base.group_user')
        cls.employee = cls.env['hr.employee'].create({'name': 'Empleado prueba', 'user_id': cls.worker.id})
        Product = cls.env['product.product']
        cls.reimbursement = Product.create({
            'name': 'Reintegro prueba', 'can_be_expensed': True, 'lotoi_notify_reimbursement': True,
        })
        cls.restricted = Product.create({
            'name': 'Gasto de administración', 'can_be_expensed': True, 'lotoi_approver_only': True,
        })
        cls.other = Product.create({'name': 'Otro gasto prueba', 'can_be_expensed': True})

    def _load(self, product, user=None):
        return self.env['hr.expense'].with_user(user or self.worker).create({
            'name': 'Gasto de prueba',
            'employee_id': self.employee.id,
            'product_id': product.id,
            'total_amount_currency': 100.0,
        })

    def _activities(self, expense):
        return expense.sudo().activity_search([ACTIVITY])

    def test_saving_a_reimbursement_warns_the_reviewer(self):
        expense = self._load(self.reimbursement)
        self.assertEqual(expense.state, 'draft')
        self.assertEqual(self._activities(expense).user_id, self.reviewer)

    def test_another_category_does_not_warn(self):
        self.assertFalse(self._activities(self._load(self.other)))

    def test_changing_the_category_updates_the_notice(self):
        expense = self._load(self.other)
        expense.write({'product_id': self.reimbursement.id})
        self.assertEqual(len(self._activities(expense)), 1)
        expense.write({'product_id': self.other.id})
        self.assertFalse(self._activities(expense))

    def test_who_reviews_is_not_warned_of_his_own(self):
        self.assertFalse(self._activities(self._load(self.reimbursement, self.reviewer)))

    def test_sending_closes_the_notice(self):
        expense = self._load(self.reimbursement)
        expense.with_user(self.reviewer).action_submit()
        self.assertNotEqual(expense.sudo().state, 'draft')
        self.assertFalse(self._activities(expense))

    def test_others_cannot_send_their_own_expense(self):
        expense = self._load(self.reimbursement)
        with self.assertRaises(UserError):
            expense.action_submit()

    def test_others_cannot_use_a_restricted_category(self):
        with self.assertRaises(ValidationError):
            self._load(self.restricted)
        expense = self._load(self.reimbursement)
        with self.assertRaises(ValidationError):
            expense.write({'product_id': self.restricted.id})

    def test_an_approver_uses_a_restricted_category(self):
        self.assertEqual(self._load(self.restricted, self.reviewer).product_id, self.restricted)

    def test_an_uploaded_receipt_gets_an_allowed_category(self):
        expense = self.env['hr.expense'].with_user(self.worker).with_context(lotoi_from_attachments=True).create({
            'name': 'Comprobante', 'employee_id': self.employee.id, 'product_id': self.restricted.id,
        })
        self.assertTrue(expense.product_id.lotoi_notify_reimbursement)

    def test_the_users_are_chosen_in_the_settings(self):
        other = new_test_user(self.env, 'lotoi_reviewer_2', groups='base.group_user')
        self.env['res.config.settings'].create({
            'lotoi_reimbursement_user_ids': [Command.set([other.id])],
        }).execute()
        self.assertEqual(self.env.ref(GROUP).user_ids, other)
