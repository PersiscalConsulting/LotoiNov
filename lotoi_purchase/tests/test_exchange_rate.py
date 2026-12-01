from odoo import fields
from odoo.tests import Form, TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestExchangeRate(TransactionCase):
    """The rate typed on an order must survive later changes of the order."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        usd = cls.env.ref('base.USD')
        cls.currency = usd if cls.env.company.currency_id != usd else cls.env.ref('base.EUR')
        cls.currency.active = True
        cls.env.user.group_ids += cls.env.ref('base.group_multi_currency')
        cls.partner = cls.env['res.partner'].create({'name': 'Proveedor prueba tipo de cambio'})

    def _order_form(self):
        form = Form(self.env['purchase.order'])
        form.partner_id = self.partner
        form.currency_id = self.currency
        return form

    def _later(self, days):
        return fields.Datetime.to_string(fields.Datetime.add(fields.Datetime.now(), days=days))

    def test_rate_kept_when_date_changes_before_saving(self):
        form = self._order_form()
        form.lotoi_exchange_rate = 1500.0
        form.date_order = self._later(5)
        self.assertAlmostEqual(form.lotoi_exchange_rate, 1500.0, places=2)
        order = form.save()
        self.assertTrue(order.lotoi_manual_currency_rate)
        self.assertAlmostEqual(order.lotoi_exchange_rate, 1500.0, places=2)

    def test_saved_rate_kept_when_date_changes(self):
        form = self._order_form()
        form.lotoi_exchange_rate = 1500.0
        order = form.save()
        order.date_order = self._later(5)
        self.assertAlmostEqual(order.lotoi_exchange_rate, 1500.0, places=2)

    def test_changing_currency_drops_the_manual_rate(self):
        form = self._order_form()
        form.lotoi_exchange_rate = 1500.0
        form.currency_id = self.env.company.currency_id
        order = form.save()
        self.assertFalse(order.lotoi_manual_currency_rate)
        self.assertAlmostEqual(order.currency_rate, 1.0)
