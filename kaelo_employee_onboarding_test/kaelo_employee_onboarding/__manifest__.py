{
    'name': 'Kaelo Employee Onboarding',
    'version': '17.0.1.0.0',
    'author': 'Kaelo',
    'category': 'Human Resources',
    'summary': 'Import and manage employee onboarding records from CSV files',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/employee_onboarding_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}