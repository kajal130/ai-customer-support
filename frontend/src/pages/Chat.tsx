import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Bot, Send, UserCircle } from "lucide-react";
import api from "../services/api";
import type { Ticket } from "../types";

type ChatMessage = {
  id: number;
  sender_type: string;
  content: string;
};

export default function Chat() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [ticketId, setTicketId] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [message, setMessage] = useState("");
  const [sending, setSending] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get<Ticket[]>("/tickets")
      .then((res) => setTickets(res.data))
      .catch(() => setError("Unable to load tickets."));
  }, []);

  useEffect(() => {
    let active = true;
    setMessages([]);
    setError("");

    if (!ticketId) {
      setLoading(false);
      return;
    }

    setLoading(true);

    api.get<ChatMessage[]>(`/tickets/${ticketId}/messages`)
      .then((res) => {
        if (active) setMessages(res.data);
      })
      .catch(() => {
        if (active) setError("Unable to load messages.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [ticketId]);

  const sendMessage = async (e: FormEvent) => {
    e.preventDefault();

    if (!ticketId || !message.trim() || sending) return;

    setSending(true);
    setError("");

    try {
      await api.post(`/tickets/${ticketId}/ai-chat`, {
        message: message.trim(),
      });

      setMessage("");

      const res = await api.get<ChatMessage[]>(
        `/tickets/${ticketId}/messages`
      );

      setMessages(res.data);
    } catch {
      setError("Unable to complete chat request. Refresh chat before retrying.");
    } finally {
      setSending(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>AI Chat Assistant</h1>
        <p>Get help with orders, refunds and support policies.</p>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="content-card">
        <div className="form-group">
          <label>Select Support Ticket</label>

          <select
            value={ticketId}
            disabled={sending}
            onChange={(e) => setTicketId(e.target.value)}
          >
            <option value="">Select a ticket</option>

            {tickets.filter((t) => t.status !== "closed").map((t) => (
              <option key={t.id} value={t.id}>
                #{t.id} - {t.subject}
              </option>
            ))}
          </select>
        </div>

        <div className="chat-window">
          {!ticketId ? (
            <div className="empty-state">
              Select a support ticket to start chatting.
            </div>
          ) : loading ? (
            <div className="empty-state">Loading messages...</div>
          ) : messages.length === 0 ? (
            <div className="empty-state">
              <Bot size={40} />
              <p>Hello! How can I help you today?</p>
            </div>
          ) : (
            messages.map((m) => (
              <div
                key={m.id}
                className={`chat-message ${m.sender_type}`}
              >
                <div className="chat-avatar">
                  {m.sender_type === "ai"
                    ? <Bot size={22} />
                    : <UserCircle size={22} />}
                </div>

                <div className="chat-bubble">
                  <strong>
                    {m.sender_type === "customer"
                      ? "You"
                      : m.sender_type === "admin"
                      ? "Support Agent"
                      : "AI Assistant"}
                  </strong>

                  <p>{m.content}</p>
                </div>
              </div>
            ))
          )}

          {sending && (
            <div className="loading-message">
              AI Assistant is responding...
            </div>
          )}
        </div>

        <form className="chat-input" onSubmit={sendMessage}>
          <input
            value={message}
            placeholder="Type your message..."
            maxLength={5000}
            disabled={!ticketId || sending || loading}
            onChange={(e) => setMessage(e.target.value)}
          />

          <button
            className="primary-button"
            disabled={!ticketId || !message.trim() || sending || loading}
          >
            <Send size={18} />
            Send
          </button>
        </form>
      </div>
    </div>
  );
}