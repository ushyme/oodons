from odoo import fields, models

class WhatsappMockMessage(models.Model):
    _name = 'whatsapp.mock.message'
    _description = 'WhatsApp Mock Message'
    _order = 'create_date desc'

    wa_account_id = fields.Many2one('whatsapp.account', string='Account')
    mobile_number = fields.Char('Mobile Number', index=True)
    profile_name = fields.Char('Profile Name')
    direction = fields.Selection([('inbound', 'Inbound'), ('outbound', 'Outbound')], string='Direction')
    status = fields.Selection([
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed')
    ], string='Status', default='success')
    url = fields.Char('URL')
    method = fields.Char('Method')
    header = fields.Text('Headers')
    body = fields.Text('Body')
    params = fields.Text('Params')
    response = fields.Text('Response')
