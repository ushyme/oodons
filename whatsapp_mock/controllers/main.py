from odoo import http
from odoo.http import request
from odoo.exceptions import UserError, ValidationError
from odoo.addons.whatsapp.tools import phone_validation as wa_phone_validation
import json
import time
import logging

_logger = logging.getLogger(__name__)

class WhatsappMockController(http.Controller):

    @http.route('/whatsapp_mock/ui', type='http', auth='public', website=True)
    def whatsapp_mock_ui(self, **kwargs):
        """Render the main chat interface."""
        return request.render('whatsapp_mock.whatsapp_mock_frontend_view', {})

    @http.route('/whatsapp_mock/api/init_data', type='jsonrpc', auth='public')
    def get_init_data(self):
        # Return available WhatsApp accounts
        accounts = request.env['whatsapp.account'].sudo().search_read([], ['name', 'phone_uid'])
        return {'accounts': accounts}

    @http.route('/whatsapp_mock/api/chats', type='jsonrpc', auth='public')
    def get_chats(self):
        messages = request.env['whatsapp.mock.message'].sudo().search_read(
            [],
            ['wa_account_id', 'mobile_number', 'profile_name'],
            order='create_date desc'
        )

        chats_dict = {}
        chat_order = []

        for message in messages:
            if not message['wa_account_id'] or not message['mobile_number']:
                continue

            acc_id = message['wa_account_id'][0]
            phone = message['mobile_number']
            # Normalize phone for grouping (treat +123 and 123 as same)
            clean_phone = phone.replace('+', '')
            key = (acc_id, clean_phone)

            if key not in chats_dict:
                chats_dict[key] = {
                    'id': f"{acc_id}_{phone}",
                    'accountId': acc_id,
                    'accountName': message['wa_account_id'][1],
                    'phone': phone,
                    'profileName': message['profile_name']
                }
                chat_order.append(key)
            else:
                # If current head message has no name, try to find one from history
                if not chats_dict[key]['profileName'] and message['profile_name']:
                    chats_dict[key]['profileName'] = message['profile_name']

        result = []
        for key in chat_order:
            chat = chats_dict[key]
            if not chat['profileName']:
                chat['profileName'] = "Unknown"
            result.append(chat)

        return result

    @http.route('/whatsapp_mock/api/validate_phone', type='jsonrpc', auth='public')
    def validate_phone(self, phone_number):
        if not phone_number:
            return {'error': 'Phone number is required'}
        try:
            wa_phone_validation.wa_phone_format(
                request.env.company,
                number=phone_number,
                raise_exception=True
            )
            return {'status': 'ok'}
        except (UserError, ValidationError) as error:
            return {'error': str(error)}
        except Exception as error:  # noqa: BLE001
            return {'error': str(error)}

    @http.route('/whatsapp_mock/api/messages', type='jsonrpc', auth='public')
    def get_messages(self, wa_account_id, phone_number):
        if not wa_account_id or not phone_number:
            return []

        # Try to match both with and without +
        clean_phone = phone_number.replace('+', '')
        domain = [
            ('wa_account_id', '=', int(wa_account_id)),
            '|',
            ('mobile_number', '=', clean_phone),
            ('mobile_number', '=', '+' + clean_phone)
        ]
        messages = request.env['whatsapp.mock.message'].sudo().search_read(
            domain,
            ['id', 'direction', 'body', 'create_date', 'mobile_number', 'status'],
            order='create_date asc'
        )

        result = []
        for message in messages:
            result.append({
                'id': message['id'],
                'direction': message['direction'],
                'text': self._parse_message_text(message),
                'date': message['create_date'],
                'status': message['status'],
            })
        return result

    def _parse_message_text(self, message):
        """Helper to parse text from various message body formats."""
        try:
            body_data = json.loads(message['body'])
        except (json.JSONDecodeError, TypeError):
            return message['body']

        if message['direction'] == 'outbound':
            return self._parse_outbound_text(body_data)
        return self._parse_inbound_text(body_data)

    def _parse_outbound_text(self, body_data):
        msg_type = body_data.get('type')
        if msg_type == 'text':
            return body_data.get('text', {}).get('body', '')
        if msg_type == 'template':
            return f"[Template: {body_data.get('template', {}).get('name')}]"
        return json.dumps(body_data)

    def _parse_inbound_text(self, body_data):
        incoming_messages = body_data.get('messages', [])
        if not incoming_messages:
            return ""

        incoming_message = incoming_messages[0]
        if incoming_message.get('type') == 'text':
            return incoming_message.get('text', {}).get('body', '')
        return f"[{incoming_message.get('type')}]"

    @http.route('/whatsapp_mock/api/send', type='jsonrpc', auth='public')
    def send_message(self, wa_account_id, phone_number, message, profile_name=None):
        try:
            account_id = int(wa_account_id)
        except (ValueError, TypeError):
            return {'error': 'Invalid Account ID'}

        account = request.env['whatsapp.account'].sudo().browse(account_id)
        if not account.exists():
            return {'error': 'Account not found'}

        # Validate phone number
        try:
            wa_phone_validation.wa_phone_format(
                request.env.company,
                number=phone_number,
                raise_exception=True
            )
        except (UserError, ValidationError) as error:
            return {'error': f"Invalid Phone Number: {error}"}
        except Exception as error:  # noqa: BLE001
            return {'error': f"Invalid Phone Number '{phone_number}'. Please use a valid international number (e.g. +16502530000). Error: {error}"}

        # Simulate webhook
        timestamp = int(time.time())
        msg_id = f"wamid.mock_{timestamp}"

        value = {
            'messaging_product': 'whatsapp',
            'metadata': {
                'display_phone_number': account.phone_uid,
                'phone_number_id': account.phone_uid,
            },
            'contacts': [{
                'profile': {'name': profile_name or 'Mock User'},
                'wa_id': phone_number
            }],
            'messages': [{
                'from': phone_number,
                'id': msg_id,
                'timestamp': str(timestamp),
                'type': 'text',
                'text': {'body': message}
            }]
        }

        # Log inbound
        mock_msg = request.env['whatsapp.mock.message'].sudo().create({
            'wa_account_id': account.id,
            'mobile_number': phone_number,
            'profile_name': profile_name,
            'direction': 'inbound',
            'method': 'WEBHOOK',
            'status': 'pending',
            'body': json.dumps(value, indent=2),
        })

        # Simulate latency
        delay = float(request.env['ir.config_parameter'].sudo().get_float('whatsapp_mock.latency_receive', 0))
        if delay > 0:
            time.sleep(delay)

        # Process
        try:
            account.sudo()._process_messages(value)
            mock_msg.status = 'success'
        except Exception as error:  # noqa: BLE001
            _logger.error("Failed to process mock message: %s", error)
            mock_msg.status = 'failed'
            # We return error to UI so it knows, but we kept the log as failed
            return {'error': str(error)}

        return {'status': 'ok'}
