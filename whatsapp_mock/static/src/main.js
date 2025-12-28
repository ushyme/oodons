/** @odoo-module **/

import { whenReady } from "@odoo/owl";
import { mountComponent } from "@web/env";
import { WhatsappMockApp } from "./whatsapp_mock_app";

whenReady(() => {
    const root = document.getElementById("whatsapp_mock_app");
    if (root) {
        root.innerHTML = "";
        mountComponent(WhatsappMockApp, root, {
            name: "WhatsApp Mock",
        });
    }
});
