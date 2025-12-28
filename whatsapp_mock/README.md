# WhatsApp Mock Module

## Overview

This module mocks the Odoo WhatsApp integration, allowing developers to test WhatsApp features without a real Meta Business Account, API credentials, or incurring costs. It patches the core `WhatsAppApi` to intercept outgoing requests and provides a local UI to simulate incoming customer messages.

## Features

### Supported Functionality

* **Mocked Connection:** Configure the WhatsApp Account with any dummy credentials. The "Test Connection" and "Phone Number" checks are mocked to succeed.
* **Outbound Messaging:**
  * Intercepts all outgoing messages (Text, Templates, and Rich Media).
  * Logs outgoing payloads for inspection.
  * Simulates latency for uploads and message sending.
  * **Bridge Module Support:** Fully compatible with `account`, `sale`, `marketing_automation`, etc. (e.g., sending Invoices/Quotations works seamlessly).
* **Inbound Messaging (Basic):**
  * Includes a frontend UI (`/whatsapp_mock/ui`) to simulate a customer.
  * Supports sending **Text** messages from the UI to Odoo.
  * Triggers standard Odoo channel creation and routing logic.
* **Template Management:**
  * **Submission:** Instantly "approves" templates submitted from Odoo.
  * **Status Control:** Adds a `Mock Status` field to the template form to test different states (Approved, Rejected, Pending).

### Limitations

* **No Delivery/Read Receipts:** The mock does **not** simulate the asynchronous webhook callbacks. Messages in Odoo will not transition to `delivered` or `read` states.
* **No Inbound Media:** The Mock UI is currently hardcoded to send only **Text** messages. You cannot simulate a customer sending images, documents, or locations to Odoo.
* **No Template Import:** The "Sync Templates" feature returns an empty list. It cannot simulate fetching existing templates from an external source.
* **No Inbound Reactions:** Simulating customer reactions to messages is not supported.

## Usage

1. **Install the Module:** Install `whatsapp_mock` (and any bridge modules you want to test).
2. **Configure Account:**
    * Go to **WhatsApp > Configuration > WhatsApp Accounts**.
    * Create a new account with dummy values (App ID, Token, etc.).
    * Click **Test Connection**.
3. **Control Template Status:**
    * Create a WhatsApp Template.
    * Use the **Mock Status** field on the template form to control the result of the submission process.
4. **Simulate Chat:**
    * Open your browser to `/whatsapp_mock/ui`.
    * Select the configured account.
    * Enter a phone number to start a chat session.
    * Send messages to Odoo; they will appear in the **Discuss** app.
    * Reply from Odoo; the raw JSON payload will appear in the Mock UI.
