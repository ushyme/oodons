from odoo import fields, models

class WhatsappTemplate(models.Model):
    _inherit = 'whatsapp.template'

    mock_status = fields.Selection([
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('pending', 'Pending'),
    ], string="Mock Status", default='approved', help="Status to be returned by the mock API when submitting this template.")
