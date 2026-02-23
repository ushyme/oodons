# Mail Emulator

Mail Emulator is a developer and consultant utility for Odoo 18.0 that allows you to emulate incoming emails directly from the user interface. It bypasses the need for external mail servers or complex `odoo-mailgate.py` configurations during testing and development.

## Features

- **Sender Emulation:** Select any existing partner to act as the sender. The system automatically uses their formatted email address.
- **Alias Targeting:** Select one or more `mail.alias` records (e.g., *Jobs*, *Support*, *Project*) to test the creation of new records via the mail gateway.
- **Direct Record Targeting:** Target specific business records (Leads, Tasks, Sale Orders, etc.) to emulate replies or updates.
- **Smart Threading:** Automatically finds the correct `Message-ID` from the target record to set `In-Reply-To` and `References` headers, ensuring Odoo routes the message to the correct thread.
- **Rich Content:** Support for HTML body content and multiple attachments.
- **Technical Debugging:** Manual override for `Message-ID` available in Developer Mode.

## How to Use

1. Navigate to **Discuss > Configuration > Mail Emulator**.
2. **To test new record creation:**
   - Select the **Sender**.
   - Select the **Recipient Aliases** (e.g., select the "Jobs" alias to test applicant creation).
   - Fill in the Subject and Body, then click **Emulate Incoming Email**.
3. **To test a reply to an existing record:**
   - Select the **Target Model** (e.g., *Lead/Opportunity*).
   - Select the specific **Target Record**.
   - The subject will automatically update with "Re: ...".
   - Click **Emulate Incoming Email**. The message will appear in the chatter of that record.

## Technical Details

The module constructs a standard RFC2822 email message using Python's `email.message` library and passes it directly to:
```python
self.env['mail.thread'].message_process(model, raw_message, thread_id=id)
```
This is the exact same entry point used by the Odoo mail gateway, ensuring that all alias rules, fallback models, and routing logic are executed faithfully.
