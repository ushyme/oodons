/** @odoo-module **/

import { Component, useState, onWillStart, onWillDestroy, useRef, useEffect } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";

const SPINNER_DELAY_MS = 200;
const REFRESH_INTERVAL_MS = 2000;

export class ChatWindow extends Component {
    static template = "whatsapp_mock.ChatWindow";
    static props = {
        chatId: String,
        account: Object,
        phone: String,
        profileName: { type: String, optional: true },
        onClose: Function,
    };

    setup() {
        this.state = useState({
            messages: [],
            messageInput: "",
            isLoading: true,
            isSpinnerVisible: false,
            isSending: false,
        });

        this.messagesContainerRef = useRef("messages");

        // Delay spinner
        this.spinnerTimeout = setTimeout(() => {
            if (this.state.isLoading) {
                this.state.isSpinnerVisible = true;
            }
        }, SPINNER_DELAY_MS);

        // Polling for new messages
        this.interval = setInterval(() => this.refreshMessages(), REFRESH_INTERVAL_MS);

        onWillStart(() => {
            this.refreshMessages();
        });

        onWillDestroy(() => {
            clearInterval(this.interval);
            clearTimeout(this.spinnerTimeout);
        });

        // Scroll to bottom on new messages
        useEffect(() => {
            if (this.messagesContainerRef.el) {
                this.messagesContainerRef.el.scrollTop = this.messagesContainerRef.el.scrollHeight;
            }
        }, () => [this.state.messages.length]);
    }

    async refreshMessages() {
        try {
            const messages = await rpc("/whatsapp_mock/api/messages", {
                wa_account_id: this.props.account.id,
                phone_number: this.props.phone,
            });
            this.state.messages = messages;
            this.state.isLoading = false;
            clearTimeout(this.spinnerTimeout);
        } catch (error) {
            console.error("Failed to fetch messages", error);
        }
    }

    async sendMessage() {
        if (!this.state.messageInput.trim() || this.state.isSending) return;

        const text = this.state.messageInput;
        this.state.isSending = true;

        // Optimistic UI update
        const tempId = -Date.now();
        this.state.messages.push({
            id: tempId,
            direction: 'inbound',
            text: text,
            date: 'Sending...',
            status: 'pending'
        });
        this.state.messageInput = "";

        try {
            const result = await rpc("/whatsapp_mock/api/send", {
                wa_account_id: this.props.account.id,
                phone_number: this.props.phone,
                message: text,
                profile_name: this.props.profileName,
            });

            if (result.error) {
                console.error(result.error);
            }
            // Immediate refresh
            await this.refreshMessages();
        } catch (error) {
            console.error("Send failed", error);
        } finally {
            this.state.isSending = false;
        }
    }

    onInputKeydown(event) {
        if (event.key === "Enter") {
            this.sendMessage();
        }
    }
}