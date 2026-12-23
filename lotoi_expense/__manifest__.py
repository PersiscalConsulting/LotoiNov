{
    'name': 'Lotoi - Expenses',
    'version': '19.0.1.0.7',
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
* Saving a reimbursement creates an activity for the users chosen in
  Settings > Expenses. The expense categories that warn are marked with
  "Avisar al cargar (reintegro)". Sending it closes the activity.
* Only who approves expenses can send them (the button is hidden for the
  rest) and use the categories marked "Solo para quien aprueba gastos".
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
    'assets': {
        'web.assets_backend': [
            'lotoi_expense/static/src/*.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
