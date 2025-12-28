from odoo.addons.whatsapp.tools.whatsapp_api import WhatsAppApi
import json
import logging
import time

_logger = logging.getLogger(__name__)

# --- Mock Response Helper ---
class MockResponse:
    def __init__(self, json_data, status_code=200):
        self.json_data = json_data
        self.status_code = status_code
        self.headers = {'Content-Length': '0'}
        self.ok = 200 <= status_code < 300
        self.content = b""

    def json(self):
        return self.json_data

# --- Main API Request Mock ---

def _mock_api_requests(self, request_type, url, auth_type="", params=False, headers=None, data=False, files=False, endpoint_include=False):
    # Log
    _logger.info("MOCK API REQUEST: %s %s", request_type, url)

    # 1. Template Submission
    if '/message_templates' in url and request_type == 'POST':
        try:
            payload = json.loads(data)
            template_name = payload.get('name')
            template = self.wa_account_id.env['whatsapp.template'].search([
                ('template_name', '=', template_name),
                ('wa_account_id', '=', self.wa_account_id.id)
            ], limit=1)

            mock_status = template.mock_status if template else 'approved'
            mock_status = mock_status.upper()

            return MockResponse({
                'id': 'mock_tmpl_' + str(time.time()),
                'status': mock_status
            })

        except Exception as error:  # noqa: BLE001
            _logger.error("Failed to mock template submission: %s", error)
            return MockResponse({'error': {'message': 'Mock Error', 'code': 500}})

    # 2. Template Sync (GET)
    if '/message_templates' in url and request_type == 'GET':
         return MockResponse({'data': []})

    # 3. Connection Test - Phone Numbers
    if '/phone_numbers' in url and request_type == 'GET':
        return MockResponse({
            'data': [{'id': self.wa_account_id.phone_uid, 'display_phone_number': self.wa_account_id.phone_uid}]
        })

    # 4. Connection Test - Uploads Session
    if '/uploads' in url and request_type == 'POST':
        return MockResponse({
            'id': 'mock_upload_session_' + str(time.time())
        })

    # 5. Upload Session (Step 2 of Demo Document)
    if 'mock_upload_session_' in url and request_type == 'POST':
        return MockResponse({
            'h': 'mock_handle_' + str(time.time())
        })

    return MockResponse({})

WhatsAppApi._WhatsAppApi__api_requests = _mock_api_requests


# --- Specific Methods Patch ---

def _get_latency(env, key, default=0):
    try:
        return float(env['ir.config_parameter'].sudo().get_param(key, default))
    except ValueError:
        return default

def _mock_send_whatsapp(self, number, message_type, send_vals, parent_message_id=False):
    latency = _get_latency(self.wa_account_id.env, 'whatsapp_mock.latency_send')
    _logger.info("MOCK SEND: To %s (Latency: %ss)", number, latency)

    # Log outbound
    try:
        self.wa_account_id.env['whatsapp.mock.message'].sudo().create({
            'wa_account_id': self.wa_account_id.id,
            'mobile_number': number,
            'direction': 'outbound',
            'method': 'SEND',
            'body': json.dumps(send_vals, indent=2),
            'url': f"To: {number}",
        })
    except Exception as error:  # noqa: BLE001
        _logger.warning("Failed to log mock outbound message: %s", error)

    time.sleep(latency)

    return "mock_msg_" + str(time.time())

def _mock_upload_whatsapp_document(self, attachment):
    latency = _get_latency(self.wa_account_id.env, 'whatsapp_mock.latency_upload')
    _logger.info("MOCK UPLOAD: %s (Latency: %ss)", attachment.name, latency)
    time.sleep(latency)

    return "mock_media_" + str(time.time())

WhatsAppApi._send_whatsapp = _mock_send_whatsapp
WhatsAppApi._upload_whatsapp_document = _mock_upload_whatsapp_document
