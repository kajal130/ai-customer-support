import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Plus } from "lucide-react";
import api from "../services/api";
import type { Ticket, Order } from "../types";

export default function Tickets() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [subject, setSubject] = useState("");
  const [description, setDescription] = useState("");
  const [orderId, setOrderId] = useState("");
  const [priority, setPriority] = useState("medium");
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    Promise.all([
      api.get<Ticket[]>("/tickets"),
      api.get<Order[]>("/orders"),
    ])
      .then(([t, o]) => {
        setTickets(t.data);
        setOrders(o.data);
      })
      .catch(() => setError("Unable to load tickets."))
      .finally(() => setLoading(false));
  }, []);

  const createTicket = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    setSaving(true);

    try {
      const res = await api.post<Ticket>("/tickets", {
        subject: subject.trim(),
        description: description.trim(),
        order_id: orderId ? Number(orderId) : null,
        priority,
      });

      setTickets((prev) => [res.data, ...prev]);
      setSubject("");
      setDescription("");
      setOrderId("");
      setPriority("medium");
      setShowForm(false);
      setSuccess("Ticket created successfully!");
    } catch {
      setError("Unable to create ticket.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>Support Tickets</h1>
        <p>Create and track your support requests.</p>
      </div>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      <button className="primary-button"
        style={{ marginBottom: 20 }}
        onClick={() => setShowForm(!showForm)}>
        <Plus size={18} />
        {showForm ? "Cancel" : "Create Ticket"}
      </button>

      {showForm && (
        <div className="content-card">
          <h2>Create Support Ticket</h2>

          <form onSubmit={createTicket}>
            <div className="form-group">
              <label>Related Order</label>
              <select value={orderId}
                onChange={(e) => setOrderId(e.target.value)}>
                <option value="">No related order</option>
                {orders.map((o) => (
                  <option key={o.id} value={o.id}>
                    #{o.id} - {o.product_name}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label>Subject</label>
              <input value={subject}
                minLength={3} maxLength={255} required
                onChange={(e) => setSubject(e.target.value)} />
            </div>

            <div className="form-group">
              <label>Description</label>
              <textarea value={description}
                minLength={10} maxLength={5000} required
                onChange={(e) => setDescription(e.target.value)} />
            </div>

            <div className="form-group">
              <label>Priority</label>
              <select value={priority}
                onChange={(e) => setPriority(e.target.value)}>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </div>

            <button className="primary-button" disabled={saving}>
              {saving ? "Creating..." : "Submit Ticket"}
            </button>
          </form>
        </div>
      )}

      <div className="content-card">
        <h2>My Support Tickets</h2>

        {loading ? <p>Loading tickets...</p> : tickets.length === 0 ? (
          <div className="empty-state">No tickets found.</div>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Subject</th>
                  <th>Order</th>
                  <th>Priority</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {tickets.map((t) => (
                  <tr key={t.id}>
                    <td>#{t.id}</td>
                    <td>{t.subject}</td>
                    <td>{t.order_id ? `#${t.order_id}` : "—"}</td>
                    <td>{t.priority}</td>
                    <td>
                      <span className={`status-badge ${t.status}`}>
                        {t.status.replace(/_/g, " ")}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}