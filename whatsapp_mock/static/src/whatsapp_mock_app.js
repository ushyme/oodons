/** @odoo-module **/

import { Component, useState, onWillStart, onWillDestroy } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";
import { ChatWindow } from "./chat_window";

const REFRESH_INTERVAL_MS = 3000;
const DEFAULT_MOCK_PHONE = "+16505550001";
const DEFAULT_PROFILE_NAME = "Mock User";

export class WhatsappMockApp extends Component {
    static template = "whatsapp_mock.App";
    static components = { ChatWindow };

    setup() {
        this.state = useState({
            accounts: [],
            existingChats: [],
            activeChat: null,
            isNewChatDialogOpen: false,
            errorMessage: "",
            newChat: {
                accountId: "",
                phone: DEFAULT_MOCK_PHONE,
                name: "",
            },
        });

        const refreshInterval = setInterval(async () => {
            try {
                const chats = await rpc("/whatsapp_mock/api/chats");

                // Preserve all local chats that haven't reached the backend yet
                const remoteIds = new Set(chats.map((chat) => chat.id));
                const localOnlyChats = this.state.existingChats.filter((chat) => !remoteIds.has(chat.id));

                if (localOnlyChats.length > 0) {
                    chats.unshift(...localOnlyChats);
                }

                // Check if changed before setting to avoid unnecessary renders
                if (JSON.stringify(chats) !== JSON.stringify(this.state.existingChats)) {
                    this.state.existingChats = chats;
                }
            } catch (error) {
                console.error("Failed to refresh chats", error);
            }
        }, REFRESH_INTERVAL_MS);

        onWillDestroy(() => clearInterval(refreshInterval));

        onWillStart(async () => {
            try {
                const [initData, chats] = await Promise.all([
                    rpc("/whatsapp_mock/api/init_data"),
                    rpc("/whatsapp_mock/api/chats")
                ]);
                this.state.accounts = initData.accounts;
                this.state.existingChats = chats;
            } catch (error) {
                console.error("Failed to load initial data", error);
            }

            // Check URL for shared chat
            const params = new URLSearchParams(window.location.search);
            const accountId = params.get("account_id");
            const phone = params.get("phone");
            const name = params.get("name");

            if (accountId && phone) {
                const account = this.state.accounts.find((acc) => acc.id === parseInt(accountId));
                if (account) {
                    // Try to find name from existing chats if not in URL
                    let profileName = name;
                    if (!profileName) {
                        const existing = this.state.existingChats.find((chat) => chat.accountId === account.id && chat.phone === phone);
                        if (existing) profileName = existing.profileName;
                    }
                    this.loadChat(account, phone, profileName || DEFAULT_PROFILE_NAME);
                }
            }
        });
    }

    toggleNewChatDialog() {
        if (!this.state.isNewChatDialogOpen) {
            this.state.errorMessage = "";
            this.state.newChat = {
                accountId: "",
                phone: DEFAULT_MOCK_PHONE,
                name: "",
            };
        }
        this.state.isNewChatDialogOpen = !this.state.isNewChatDialogOpen;
    }

    async validateAndOpenChat() {
        this.state.errorMessage = "";
        const { accountId, phone, name } = this.state.newChat;

        if (!accountId) {
            this.state.errorMessage = "Please select a WhatsApp Account.";
            return;
        }
        if (!phone) {
            this.state.errorMessage = "Please enter a phone number.";
            return;
        }

        const accountIdInt = parseInt(accountId);
        const cleanInputPhone = phone.replace('+', '');

        const existing = this.state.existingChats.find((chat) =>
            chat.accountId === accountIdInt &&
            chat.phone.replace('+', '') === cleanInputPhone
        );

        if (existing) {
            this.state.errorMessage = `Chat already exists with ${existing.profileName || existing.phone}.`;
            return;
        }

        try {
            const res = await rpc("/whatsapp_mock/api/validate_phone", {
                phone_number: phone
            });
            if (res.error) {
                this.state.errorMessage = res.error;
                return;
            }

            const account = this.state.accounts.find((acc) => acc.id === accountIdInt);
            const profileName = name || DEFAULT_PROFILE_NAME;
            this.loadChat(account, phone, profileName);
            this.state.isNewChatDialogOpen = false;

            // Add to existing chats if not present (optimistic)
            this.state.existingChats.unshift({
                id: `${account.id}_${phone}`,
                accountId: account.id,
                accountName: account.name,
                phone: phone,
                profileName: profileName,
                isLocal: true,
            });
        } catch (error) {
            this.state.errorMessage = "Validation failed: " + error.message;
        }
    }

    loadChat(account, phone, profileName) {
        this.state.activeChat = {
            id: `${account.id}_${phone}`,
            account: account,
            phone: phone,
            profileName: profileName
        };

        // Update URL
        const url = new URL(window.location);
        url.searchParams.set("account_id", account.id);
        url.searchParams.set("phone", phone);
        if (profileName) url.searchParams.set("name", profileName);
        window.history.pushState({}, "", url);
    }

    selectChat(chat) {
        const account = this.state.accounts.find((acc) => acc.id === chat.accountId);
        if (account) {
            this.loadChat(account, chat.phone, chat.profileName);
        }
    }

    closeChat() {
        this.state.activeChat = null;

        // Clear URL params
        const url = new URL(window.location);
        url.searchParams.delete("account_id");
        url.searchParams.delete("phone");
        url.searchParams.delete("name");
        window.history.pushState({}, "", url);
    }
}