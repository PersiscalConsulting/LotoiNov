import json

from lxml import etree

from odoo.tests import TransactionCase, new_test_user, tagged

MANAGER = 'lotoi_obras.group_obra_manager'
BASE_GROUPS = 'base.group_user,purchase.group_purchase_user,approvals.group_approval_user'


@tagged('post_install', '-at_install')
class TestCreateObraButton(TransactionCase):
    """Only the works managers get the "Nuevo" button in the "Referencia" field."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.plain = new_test_user(cls.env, 'lotoi_obra_plain', groups=BASE_GROUPS)
        cls.manager = new_test_user(cls.env, 'lotoi_obra_manager', groups=f'{BASE_GROUPS},{MANAGER}')
        cls.plan = cls.env.ref('lotoi_obras.analytic_plan_obras')

    def _reference_fields(self, user, model):
        arch = self.env[model].with_user(user).get_view(view_type='form')['arch']
        return etree.fromstring(arch).xpath("//field[@name='lotoi_obra_id']")

    def _options(self, node):
        return json.loads((node.get('options') or '{}').replace("'", '"').replace('True', 'true'))

    def test_plain_user_cannot_create_from_the_field(self):
        for model in ('hr.expense', 'purchase.requisition', 'purchase.order', 'approval.request'):
            nodes = self._reference_fields(self.plain, model)
            self.assertTrue(nodes, f'"Referencia" is missing in {model}')
            for node in nodes:
                self.assertTrue(self._options(node).get('no_create'), f'{model} lets everyone create')

    def test_manager_gets_the_create_button(self):
        for model in ('hr.expense', 'purchase.requisition', 'purchase.order', 'approval.request'):
            nodes = self._reference_fields(self.manager, model)
            self.assertTrue(nodes, f'"Referencia" is missing in {model}')
            for node in nodes:
                self.assertFalse(self._options(node).get('no_create'), f'{model} hides the button from managers')
                self.assertIn('lotoi_obra_create', node.get('context') or '')

    def test_a_work_made_from_the_field_belongs_to_the_obras_plan(self):
        Account = self.env['account.analytic.account'].with_user(self.manager)
        defaults = Account.with_context(lotoi_obra_create=True).default_get(['plan_id'])
        self.assertEqual(defaults.get('plan_id'), self.plan.id)
        self.assertNotEqual(Account.default_get(['plan_id']).get('plan_id'), self.plan.id)

    def test_only_managers_create_works(self):
        vals = {'name': 'Obra de prueba', 'plan_id': self.plan.id}
        work = self.env['account.analytic.account'].with_user(self.manager).create(vals)
        self.assertEqual(work.plan_id, self.plan)
        with self.assertRaises(Exception):
            self.env['account.analytic.account'].with_user(self.plain).create(vals)
