from odoo import Command
from odoo.tests import Form, TransactionCase, tagged

LINES = [
    ('U 100x80 x 4.8 x 1250 - Pos. PCH-1012', 2.0, 110.0),
    ('U 80x68 x 6.4 x 1573 - Pos. PCH-1043', 3.0, 120.0),
    ('U 80x68 x 6.4 x 720 - Pos. PCH-1044', 4.0, 130.0),
]


@tagged('post_install', '-at_install')
class TestRequisitionLines(TransactionCase):
    """An agreement that repeats a product keeps each line's description and price in the order."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.vendor = cls.env['res.partner'].create({'name': 'Proveedor prueba contrato'})
        cls.product = cls.env['product.product'].create({'name': 'Plegados prueba', 'type': 'consu'})
        cls.other_product = cls.env['product.product'].create({'name': 'Otro producto prueba', 'type': 'consu'})
        cls.requisition = cls.env['purchase.requisition'].create({
            'vendor_id': cls.vendor.id,
            'requisition_type': 'purchase_template',
            'line_ids': [Command.create({
                'product_id': cls.product.id,
                'product_qty': qty,
                'price_unit': price,
                'product_description_variants': description,
            }) for description, qty, price in LINES] + [Command.create({
                'product_id': cls.other_product.id,
                'product_qty': 1.0,
                'price_unit': 50.0,
                'product_description_variants': 'Descripción del otro producto',
            })],
        })

    def _order(self):
        form = Form(self.env['purchase.order'])
        form.partner_id = self.vendor
        form.requisition_id = self.requisition
        return form.save()

    def _plegados(self, order):
        return order.order_line.filtered(lambda line: line.product_id == self.product).sorted('id')

    def test_each_line_keeps_its_description_and_price(self):
        lines = self._plegados(self._order())
        self.assertEqual(len(lines), len(LINES))
        for line, (description, qty, price) in zip(lines, LINES):
            self.assertTrue(line.name.endswith('\n' + description), line.name)
            self.assertEqual(line.product_qty, qty)
            self.assertEqual(line.price_unit, price)

    def test_changing_the_quantity_keeps_the_description_and_price(self):
        order = self._order()
        lines = self._plegados(order)
        lines[1].product_qty = 9.0
        lines[2].product_qty = 7.0
        for line, (description, qty, price) in zip(lines, LINES):
            self.assertTrue(line.name.endswith('\n' + description), line.name)
            self.assertEqual(line.price_unit, price)
        self.assertEqual(lines[1].product_qty, 9.0)

    def test_the_description_is_not_repeated_in_the_name(self):
        lines = self._plegados(self._order())
        for line, (description, _qty, _price) in zip(lines, LINES):
            self.assertEqual(line.name.count(description), 1, line.name)

    def test_a_product_that_is_not_repeated_is_unchanged(self):
        line = self._order().order_line.filtered(lambda l: l.product_id == self.other_product)
        self.assertTrue(line.name.endswith('\nDescripción del otro producto'), line.name)
        self.assertEqual(line.price_unit, 50.0)

    def test_a_line_added_by_hand_keeps_the_core_behaviour(self):
        order = self._order()
        extra = self.env['purchase.order.line'].create({
            'order_id': order.id, 'product_id': self.product.id, 'product_qty': 1.0,
        })
        self.assertFalse(extra.lotoi_requisition_line_id)
        self.assertTrue(extra.name.endswith('\n' + LINES[0][0]), extra.name)
        self.assertEqual(extra.price_unit, LINES[0][2])
