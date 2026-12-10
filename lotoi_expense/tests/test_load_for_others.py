from odoo import Command
from odoo.exceptions import AccessError, UserError
from odoo.tests import TransactionCase, new_test_user, tagged

GROUP = 'lotoi_expense.group_load_for_others'


@tagged('post_install', '-at_install')
class TestLoadForOthers(TransactionCase):
    """Who loads expenses for others can do it, and nothing else changes."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.loader = new_test_user(cls.env, 'lotoi_loader', groups=f'base.group_user,{GROUP}')
        cls.plain = new_test_user(cls.env, 'lotoi_plain', groups='base.group_user')
        cls.approver = new_test_user(cls.env, 'lotoi_approver', groups='hr_expense.group_hr_expense_user')
        Employee = cls.env['hr.employee']
        cls.loader_employee = Employee.create({'name': 'Cargador', 'user_id': cls.loader.id})
        cls.plain_employee = Employee.create({'name': 'Usuario común', 'user_id': cls.plain.id})
        cls.worker = Employee.create({'name': 'Empleado sin usuario'})

    def _expense(self, user, employee=None):
        return self.env['hr.expense'].with_user(user).create({
            'name': 'Gasto de prueba',
            'employee_id': (employee or self.worker).id,
            # Odoo does not let an expense of 0 leave the draft state.
            'total_amount_currency': 100.0,
        })

    def test_group_can_choose_any_employee(self):
        public = self.env['hr.employee.public']
        domain = [('filter_for_expense', '=', True)]
        self.assertIn(self.worker.id, public.with_user(self.loader).search(domain).ids)
        self.assertNotIn(self.worker.id, public.with_user(self.plain).search(domain).ids)

    def test_group_loads_and_edits_a_draft_for_another_employee(self):
        expense = self._expense(self.loader)
        self.assertEqual(expense.employee_id, self.worker)
        self.assertTrue(expense.with_user(self.loader).is_editable)
        expense.with_user(self.loader).write({'name': 'Otro nombre'})
        self.assertEqual(expense.name, 'Otro nombre')

    def test_group_cannot_send_it(self):
        expense = self._expense(self.loader)
        with self.assertRaises(UserError):
            expense.with_user(self.loader).action_submit()

    def test_sent_expense_can_be_seen_but_not_edited(self):
        expense = self._expense(self.loader)
        expense.sudo().approval_state = 'submitted'
        expense = expense.with_user(self.loader)
        self.assertEqual(expense.state, 'submitted')
        with self.assertRaises(AccessError):
            expense.write({'name': 'No debería'})

    def test_group_does_not_see_what_others_loaded(self):
        expense = self._expense(self.approver)
        with self.assertRaises(AccessError):
            expense.with_user(self.loader).read(['name'])

    def test_others_do_not_see_what_the_group_loaded(self):
        expense = self._expense(self.loader)
        with self.assertRaises(AccessError):
            expense.with_user(self.plain).read(['name'])

    def test_without_the_group_it_is_still_not_allowed(self):
        with self.assertRaises(AccessError):
            self._expense(self.plain)

    def test_settings_choose_the_users_of_the_group(self):
        group = self.env.ref(GROUP)
        settings = self.env['res.config.settings'].create({
            'lotoi_expense_loader_ids': [Command.link(self.plain.id)],
        })
        self.assertIn(self.plain, group.user_ids)
        settings.write({'lotoi_expense_loader_ids': [Command.unlink(self.plain.id)]})
        self.assertNotIn(self.plain, group.user_ids)
