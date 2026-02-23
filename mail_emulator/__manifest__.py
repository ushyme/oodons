{
    'name': 'Mail Emulator',
    'version': '1.0',
    'category': 'Tools',
    'summary': 'Emulate incoming emails to test mail gateway',
    'description': """
This module provides a wizard to emulate incoming emails.
It constructs an RFC2822 message and processes it using Odoo's mail gateway logic.
    """,
    'author': 'sesn',
    'depends': ['mail'],
    'data': [
        'security/ir.model.access.csv',
        'views/mail_emulator_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
