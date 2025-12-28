{
    'name': 'WhatsApp Mock',
    'version': '1.0',
    'category': 'Productivity/WhatsApp',
    'summary': 'Simulate WhatsApp client interactions for testing and development',
    'description': """
This module provides a mock interface for the WhatsApp API, allowing developers and testers to:
- Simulate inbound and outbound WhatsApp messages without a real Meta account.
- View a chat-like interface to interact as a client.
- Test message templates and flow logic.
    """,
    'author': 'Odoo',
    'depends': ['whatsapp'],
    'data': [
        'security/ir.model.access.csv',
        'views/whatsapp_mock_message_views.xml',
        'views/whatsapp_mock_menus.xml',
        'views/whatsapp_template_views.xml',
        'views/res_config_settings_views.xml',
        'views/whatsapp_mock_frontend.xml',
    ],
    'assets': {
        'whatsapp_mock.assets_mock_ui': [
            ('include', 'web._assets_helpers'),
            ('include', 'web._assets_frontend_helpers'),
            'web/static/src/scss/pre_variables.scss',
            'web/static/lib/bootstrap/scss/_variables.scss',
            'web/static/lib/bootstrap/scss/_variables-dark.scss',
            'web/static/lib/bootstrap/scss/_maps.scss',
            ('include', 'web._assets_bootstrap_frontend'),
            ('include', 'web._assets_core'),
            'web/static/src/libs/fontawesome/css/font-awesome.css',
            'whatsapp_mock/static/src/whatsapp_mock.xml',
            'whatsapp_mock/static/src/chat_window.js',
            'whatsapp_mock/static/src/whatsapp_mock_app.js',
            'whatsapp_mock/static/src/main.js',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'OEEL-1',
}
