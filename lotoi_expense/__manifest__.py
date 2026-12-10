{
    'name': 'Lotoi - Expenses',
    'version': '19.0.1.0.6',
    'category': 'Human Resources/Expenses',
    'summary': 'Replaces the Odoo Studio customizations made on expenses for Lotoi.',
    'description': """
Replaces in code the customizations that Lotoi built with Odoo Studio on the
Expenses app.

* Keeps the ``x_studio_reference`` field (work code of each expense) with the
  same technical name and type, so the data of the migrated database is reused.
* Shows it in the expense form (before the date) and in the list (after the name).
* Makes the tax amount editable and hides the manager field on the form.
* Group "Cargar gastos para otros empleados": its users can choose any employee
  on a new expense, see the expenses they loaded and edit them while they are
  drafts. Sending and approving them stays as Odoo does it. The users of the
  group are chosen in Settings > Expenses.
* Sending a reimbursement creates an activity for the users chosen in
  Settings > Expenses. The expense categories that warn are marked with
  "Avisar al enviar (reintegro)".
    """,
    'author': 'Persiscal',
    'website': 'https://www.persiscal.com',
    'license': 'LGPL-3',
    'depends': ['hr_expense', 'analytic'],
    'data': [
        'security/lotoi_expense_security.xml',
        'views/hr_expense_views.xml',
        'views/res_config_settings_views.xml',
        'views/product_views.xml',
        'data/mail_activity_type.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
