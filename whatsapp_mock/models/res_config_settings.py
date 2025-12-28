from odoo import fields, models

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    whatsapp_mock_latency_send = fields.Float(
        string="Message Send Latency (s)",
        config_parameter='whatsapp_mock.latency_send',
        help="Simulated delay when sending messages via WhatsApp Mock."
    )
    whatsapp_mock_latency_upload = fields.Float(
        string="Media Upload Latency (s)",
        config_parameter='whatsapp_mock.latency_upload',
        help="Simulated delay when uploading media via WhatsApp Mock."
    )
    whatsapp_mock_latency_receive = fields.Float(
        string="Incoming Message Latency (s)",
        config_parameter='whatsapp_mock.latency_receive',
        help="Simulated delay for incoming messages via WhatsApp Mock."
    )
