import { useEffect, useState } from "react";
import { CheckCircle, XCircle } from "lucide-react";
import api from "../services/api";
import type { Refund } from "../types";

export default function AdminRefunds() {
  const [refunds, setRefunds] = useState<Refund[]>([]);
  const [filter, setFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    api.get<Refund[]>("/admin/refunds")
      .then((res) => setRefunds(res.data))
      .catch(() => setError("Unable to load refunds."))
      .finally(() => setLoading(false));
  }, []);

  const decideRefund = async (
    id: number,
    decision: "approved" | "rejected"
  ) => {
    if (busy !== null) return;

    const confirmed = window.confirm(
      `Are you sure you want this refund to be ${decision}?`
    );

    if (!confirmed) return;

    setBusy(id);
    setError("");
    setSuccess("");

    try {
      const res = await api.patch<Refund>(
        `/admin/refunds/${id}/decision`,
        { decision }
      );

      setRefunds((prev) =>
        prev.map((r) => r.id === id ? res.data : r)
      );

      setSuccess(`Refund #${id} ${decision} successfully!`);
    } catch {
      setError("Unable to update refund decision.");
    } finally {
      setBusy(null);
    }
  };

  const filteredRefunds = refunds.filter(
    (r) => filter === "all" || r.status === filter
  );

  const pendingCount = refunds.filter(
    (r) => r.status === "pending_approval"
  ).length;

  return (
    <div>
      <div className="page-header">
        <h1>Manage Refunds</h1>
        <p>Review and manage customer refund requests.</p>
      </div>

      {error && (
        <div className="error-message">{error}</div>
      )}

      {success && (
        <div className="success-message">{success}</div>
      )}

      <div className="content-card">
        <h2>Refund Approval Policy</h2>

        <p style={{ lineHeight: 1.8 }}>
          Eligible refunds up to ₹5,000 may be automatically
          approved. Refunds above ₹5,000 require human
          review and approval.
        </p>

        <p style={{ marginTop: 12 }}>
          <strong>Pending Approvals: {pendingCount}</strong>
        </p>
      </div>

      <div className="content-card">
        <div className="form-group">
          <label>Filter by Status</label>

          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="all">All Refunds</option>
            <option value="pending_approval">
              Pending Approval
            </option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
            <option value="processed">Processed</option>
          </select>
        </div>

        <h2>Refund Requests ({filteredRefunds.length})</h2>

        {loading ? (
          <p>Loading refunds...</p>
        ) : filteredRefunds.length === 0 ? (
          <div className="empty-state">
            No refund requests found.
          </div>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Refund ID</th>
                  <th>Customer</th>
                  <th>Order</th>
                  <th>Amount</th>
                  <th>Reason</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {filteredRefunds.map((r) => (
                  <tr key={r.id}>
                    <td>#{r.id}</td>
                    <td>#{r.user_id}</td>
                    <td>#{r.order_id}</td>
                    <td>₹{Number(r.amount).toFixed(2)}</td>
                    <td>{r.reason}</td>

                    <td>
                      <span
                        className={`status-badge ${r.status}`}
                      >
                        {r.status.replace(/_/g, " ")}
                      </span>
                    </td>

                    <td>
                      {r.status === "pending_approval" ? (
                        <div
                          style={{
                            display: "flex",
                            gap: 8,
                            flexWrap: "wrap",
                          }}
                        >
                          <button
                            className="primary-button"
                            style={{ background: "#16a34a" }}
                            disabled={busy !== null}
                            onClick={() =>
                              decideRefund(r.id, "approved")
                            }
                          >
                            <CheckCircle size={16} />
                            Approve
                          </button>

                          <button
                            className="primary-button"
                            style={{ background: "#dc2626" }}
                            disabled={busy !== null}
                            onClick={() =>
                              decideRefund(r.id, "rejected")
                            }
                          >
                            <XCircle size={16} />
                            Reject
                          </button>
                        </div>
                      ) : (
                        <span>No action required</span>
                      )}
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