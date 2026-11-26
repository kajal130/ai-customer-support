import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Plus } from "lucide-react";
import api from "../services/api";
import type { Refund, Ticket } from "../types";

export default function Refunds() {
  const [refunds, setRefunds] = useState<Refund[]>([]);
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [ticketId, setTicketId] = useState("");
  const [amount, setAmount] = useState("");
  const [reason, setReason] = useState("");
  const [confirm, setConfirm] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    Promise.all([
      api.get<Refund[]>("/refunds"),
      api.get<Ticket[]>("/tickets"),
    ])
      .then(([r, t]) => {
        setRefunds(r.data);
        setTickets(t.data);
      })
      .catch(() => setError("Unable to load refund data."))
      .finally(() => setLoading(false));
  }, []);

  const requestRefund = async (e: FormEvent) => {
    e.preventDefault();

    if (!ticketId || !confirm || saving) return;

    setSaving(true);
    setError("");
    setSuccess("");

    try {
      const res = await api.post<Refund>(
        `/tickets/${ticketId}/refund`,
        {
          amount,
          reason: reason.trim(),
          confirm,
        }
      );

      setRefunds((prev) => [res.data, ...prev]);

      setSuccess(
        res.data.status === "pending_approval"
          ? "Refund submitted for human approval."
          : "Refund request approved successfully."
      );

      setTicketId("");
      setAmount("");
      setReason("");
      setConfirm(false);
      setShowForm(false);
    } catch (err: unknown) {
      const response = err as {
        response?: { data?: { detail?: unknown } };
      };

      const detail = response.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Unable to submit refund request."
      );
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>My Refunds</h1>
        <p>Request refunds and track approval status.</p>
      </div>

      {error && (
        <div className="error-message">{error}</div>
      )}

      {success && (
        <div className="success-message">{success}</div>
      )}

      <div className="content-card">
        <h2>Refund Policy</h2>
        <p style={{ lineHeight: 1.8 }}>
          Eligible refunds up to ₹5,000 may be
          automatically approved. Refunds above ₹5,000
          require human approval.
        </p>
      </div>

      <button
        className="primary-button"
        style={{ marginBottom: 20 }}
        onClick={() => setShowForm(!showForm)}
      >
        <Plus size={18} />
        {showForm ? "Cancel" : "Request Refund"}
      </button>

      {showForm && (
        <div className="content-card">
          <h2>New Refund Request</h2>

          <form onSubmit={requestRefund}>
            <div className="form-group">
              <label>Support Ticket</label>
              <select
                value={ticketId}
                required
                onChange={(e) => setTicketId(e.target.value)}
              >
                <option value="">Select a ticket</option>

                {tickets
                  .filter(
                    (t) => t.order_id && t.status !== "closed"
                  )
                  .map((t) => (
                    <option key={t.id} value={t.id}>
                      #{t.id} - {t.subject}
                    </option>
                  ))}
              </select>
            </div>

            <div className="form-group">
              <label>Refund Amount (₹)</label>
              <input
                type="number"
                min="0.01"
                step="0.01"
                value={amount}
                required
                onChange={(e) => setAmount(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label>Reason</label>
              <textarea
                value={reason}
                minLength={5}
                maxLength={5000}
                required
                onChange={(e) => setReason(e.target.value)}
              />
            </div>

            {Number(amount) > 5000 && (
              <div
                style={{
                  background: "#fef3c7",
                  color: "#92400e",
                  padding: 12,
                  borderRadius: 8,
                  marginBottom: 18,
                }}
              >
                This refund requires human approval.
              </div>
            )}

            <label
              style={{
                display: "flex",
                alignItems: "center",
                gap: 10,
                marginBottom: 20,
              }}
            >
              <input
                type="checkbox"
                checked={confirm}
                required
                onChange={(e) => setConfirm(e.target.checked)}
              />
              I confirm this refund request.
            </label>

            <button
              className="primary-button"
              disabled={saving || !confirm}
            >
              {saving ? "Submitting..." : "Submit Refund"}
            </button>
          </form>
        </div>
      )}

      <div className="content-card">
        <h2>Refund History</h2>

        {loading ? (
          <p>Loading refunds...</p>
        ) : refunds.length === 0 ? (
          <div className="empty-state">
            No refund requests found.
          </div>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Refund ID</th>
                  <th>Order ID</th>
                  <th>Amount</th>
                  <th>Reason</th>
                  <th>Human Approval</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                {refunds.map((r) => (
                  <tr key={r.id}>
                    <td>#{r.id}</td>
                    <td>#{r.order_id}</td>
                    <td>₹{Number(r.amount).toFixed(2)}</td>
                    <td>{r.reason}</td>
                    <td>{r.requires_approval ? "Required" : "No"}</td>
                    <td>
                      <span className={`status-badge ${r.status}`}>
                        {r.status.replace(/_/g, " ")}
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