from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    # The users are the ones of the group "Cargar gastos para otros empleados";
    # the settings only give a place to choose them without developer mode.
    # While the module is updated the column is filled before the group is
    # loaded, so the default must not fail when the group does not exist yet.
    lotoi_expense_group_id = fields.Many2one(
        'res.groups',
        default=lambda self: self.env.ref('lotoi_expense.group_load_for_others', raise_if_not_found=False),
    )
    lotoi_expense_loader_ids = fields.Many2many(
        'res.users',
        string='Usuarios que cargan gastos para otros',
        related='lotoi_expense_group_id.user_ids',
        readonly=False,
        domain=[('share', '=', False)],
    )

    # Same idea for who is warned when a reimbursement is sent.
    lotoi_reimbursement_group_id = fields.Many2one(
        'res.groups',
        default=lambda self: self.env.ref(
            'lotoi_expense.group_reimbursement_notice', raise_if_not_found=False),
    )
    lotoi_reimbursement_user_ids = fields.Many2many(
        'res.users',
        string='Usuarios que reciben el aviso de reintegros',
        related='lotoi_reimbursement_group_id.user_ids',
        readonly=False,
        domain=[('share', '=', False)],
    )
