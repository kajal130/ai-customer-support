import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import api from "../services/api";
import type { Ticket } from "../types";

type Message = {
  id: number;
  sender_type: string;
  content: string;
};

const transitions: Record<string, string[]> = {
  open: ["in_progress", "escalated"],
  in_progress: ["resolved", "escalated"],
  escalated: ["in_progress", "resolved"],
  resolved: ["closed", "in_progress"],
  closed: [],
};

export default function AdminTickets() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [reply, setReply] = useState("");
  const [loading, setLoading] = useState(true);
  const [chatLoading, setChatLoading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const selected = tickets.find((t) => t.id === selectedId);

  useEffect(() => {
    api.get<Ticket[]>("/admin/tickets")
      .then((res) => setTickets(res.data))
      .catch(() => setError("Unable to load tickets."))
      .finally(() => setLoading(false));
  }, []);

  const openTicket = async (id: number) => {
    setSelectedId(id);
    setMessages([]);
    setReply("");
    setError("");
    setSuccess("");
    setChatLoading(true);

    try {
      const res = await api.get<Message[]>(
        `/admin/tickets/${id}/messages`
      );
      setMessages(res.data);
    } catch {
      setError("Unable to load conversation.");
    } finally {
      setChatLoading(false);
    }
  };

  const updateStatus = async (id: number, status: string) => {
    if (!status || busy) return;

    setBusy(true);
    setError("");
    setSuccess("");

    try {
      const res = await api.patch<Ticket>(
        `/admin/tickets/${id}`,
        { status }
      );

      setTickets((prev) =>
        prev.map((t) => t.id === id ? res.data : t)
      );

      setSuccess("Ticket status updated successfully!");
    } catch {
      setError("Unable to update ticket status.");
    } finally {
      setBusy(false);
    }
  };

  const sendReply = async (e: FormEvent) => {
    e.preventDefault();

    if (!selectedId || !reply.trim() || busy) return;

    setBusy(true);
    setError("");
    setSuccess("");

    try {
      const res = await api.post<Message>(
        `/admin/tickets/${selectedId}/messages`,
        { content: reply.trim() }
      );

      setMessages((prev) => [...prev, res.data]);
      setReply("");
      setSuccess("Reply sent successfully!");
    } catch {
      setError("Unable to send reply.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>Manage Support Tickets</h1>
        <p>Resolve customer complaints and escalated tickets.</p>
      </div>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      <div className="content-card">
        <h2>All Support Tickets ({tickets.length})</h2>

        {loading ? (
          <p>Loading tickets...</p>
        ) : tickets.length === 0 ? (
          <div className="empty-state">No tickets found.</div>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Customer</th>
                  <th>Subject</th>
                  <th>Priority</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {tickets.map((t) => (
                  <tr key={t.id}>
                    <td>#{t.id}</td>
                    <td>#{t.user_id}</td>
                    <td>{t.subject}</td>
                    <td>{t.priority}</td>
                    <td>
                      <span className={`status-badge ${t.status}`}>
                        {t.status.replace(/_/g, " ")}
                      </span>
                    </td>
                    <td>
                      <button
                        className="primary-button"
                        disabled={busy || chatLoading}
                        onClick={() => openTicket(t.id)}
                      >
                        View Ticket
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {selected && (
        <div className="content-card">
          <h2>Ticket #{selected.id} - {selected.subject}</h2>

          <p style={{ marginBottom: 20 }}>
            {selected.description}
          </p>

          <div className="form-group">
            <label>Update Ticket Status</label>

            <select
              value=""
              disabled={busy || chatLoading ||
                selected.status === "closed"}
              onChange={(e) =>
                updateStatus(selected.id, e.target.value)
              }
            >
              <option value="">Select New Status</option>

              {(transitions[selected.status] || []).map((s) => (
                <option key={s} value={s}>
                  {s.replace(/_/g, " ")}
                </option>
              ))}
            </select>
          </div>

          <h2>Conversation History</h2>

          <div className="chat-window">
            {chatLoading ? (
              <p>Loading conversation...</p>
            ) : messages.length === 0 ? (
              <div className="empty-state">
                No messages yet.
              </div>
            ) : (
              messages.map((m) => (
                <div
                  key={m.id}
                  className={`chat-message ${m.sender_type}`}
                >
                  <div className="chat-bubble">
                    <strong>
                      {m.sender_type === "customer"
                        ? "Customer"
                        : m.sender_type === "ai"
                        ? "AI Assistant"
                        : "Support Agent"}
                    </strong>

                    <p>{m.content}</p>
                  </div>
                </div>
              ))
            )}
          </div>

          {selected.status !== "closed" ? (
            <form className="chat-input" onSubmit={sendReply}>
              <input
                value={reply}
                placeholder="Write your reply..."
                maxLength={5000}
                disabled={busy || chatLoading}
                onChange={(e) => setReply(e.target.value)}
              />

              <button
                className="primary-button"
                disabled={busy || chatLoading || !reply.trim()}
              >
                {busy ? "Please wait..." : "Send Reply"}
              </button>
            </form>
          ) : (
            <p>This ticket is closed.</p>
          )}
        </div>
      )}
    </div>
  );
}