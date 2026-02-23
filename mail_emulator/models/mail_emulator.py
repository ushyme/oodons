import base64
import email.policy
from email.message import EmailMessage

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class MailEmulator(models.TransientModel):
    _name = 'mail.emulator'
    _description = 'Mail Emulator Wizard'

    sender_partner_id = fields.Many2one(
        'res.partner', string='From', required=True,
        default=lambda self: self.env.user.partner_id,
        help="The partner who is 'sending' the email.")

    recipient_alias_ids = fields.Many2many(
        'mail.alias', string='To (Aliases)',
        help="The aliases that will receive the email.")

    res_model_id = fields.Many2one(
        'ir.model', string='Target Model',
        domain=[('is_mail_thread', '=', True)],
        help="The model of the record you want to target.")

    res_model = fields.Char('Model Name', related='res_model_id.model', readonly=True)

    res_id = fields.Many2oneReference(
        string='Target Record',
        model_field='res_model',
        help="The specific record to target.")

    subject = fields.Char('Subject', required=True)
    body = fields.Html('Body')
    attachment_ids = fields.Many2many('ir.attachment', string='Attachments')

    # Advanced / Manual overrides
    manual_message_id = fields.Char('Manual Message-ID')

    @api.onchange('res_model_id', 'res_id')
    def _onchange_target_record(self):
        if self.res_model and self.res_id:
            record = self.env[self.res_model].browse(self.res_id)
            if record.exists():
                name = record.display_name or ''
                if name:
                    self.subject = f"Re: {name}"

    def action_send(self):
        self.ensure_one()

        if not self.sender_partner_id.email:
            raise UserError(_("The selected sender partner must have an email address."))

        to_emails = [a.alias_full_name for a in self.recipient_alias_ids if a.alias_full_name]

        # We need either a recipient alias OR a target record
        if not to_emails and not (self.res_model and self.res_id):
            raise UserError(_("Please select at least one recipient alias or a target record."))

        # Create the email message
        msg = EmailMessage(policy=email.policy.SMTP)
        msg['Subject'] = self.subject
        msg['From'] = self.sender_partner_id.email_formatted

        if to_emails:
            msg['To'] = ', '.join(to_emails)

        # Handle Threading via Headers
        if self.res_model and self.res_id:
            # Look for the last message of this record to find a Message-ID
            last_message = self.env['mail.message'].search([
                ('model', '=', self.res_model),
                ('res_id', '=', self.res_id),
                ('message_id', '!=', False),
            ], order='id desc', limit=1)

            if last_message:
                msg['In-Reply-To'] = last_message.message_id
                msg['References'] = last_message.message_id

        if self.manual_message_id:
            if 'Message-ID' in msg:
                del msg['Message-ID']
            msg['Message-ID'] = self.manual_message_id

        msg.set_content(self.body or '', subtype='html')

        # Add attachments
        for attachment in self.attachment_ids:
            content = attachment.raw or (base64.b64decode(attachment.datas) if attachment.datas else b'')
            if not content:
                continue
            mimetype = attachment.mimetype or 'application/octet-stream'
            maintype, subtype = (mimetype.split('/', 1) if '/' in mimetype else ('application', 'octet-stream'))
            msg.add_attachment(content, maintype=maintype, subtype=subtype, filename=attachment.name)

        # Process the message
        self.env['mail.thread'].message_process(self.res_model, msg.as_bytes(), thread_id=self.res_id)

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Success'),
                'message': _('Incoming email emulated successfully.'),
                'type': 'success',
                'sticky': False,
            },
        }
