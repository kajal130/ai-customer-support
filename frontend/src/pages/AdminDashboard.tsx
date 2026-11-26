import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ShoppingBag,
  Ticket as TicketIcon,
  Wallet,
  AlertTriangle,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import type { Order, Ticket, Refund } from "../types";

export default function AdminDashboard() {
  const { user } = useAuth();
  const [orders, setOrders] = useState<Order[]>([]);
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [refunds, setRefunds] = useState<Refund[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      api.get<Order[]>("/admin/orders"),
      api.get<Ticket[]>("/admin/tickets"),
      api.get<Refund[]>("/admin/refunds"),
    ])
      .then(([o, t, r]) => {
        setOrders(o.data);
        setTickets(t.data);
        setRefunds(r.data);
      })
      .catch(() => setError("Unable to load admin dashboard."))
      .finally(() => setLoading(false));
  }, []);

  const pendingRefunds = refunds.filter(
    (r) => r.status === "pending_approval"
  );

  const escalatedTickets = tickets.filter(
    (t) => t.status === "escalated"
  );

  const stats = [
    {
      label: "Total Orders",
      value: orders.length,
      icon: ShoppingBag,
    },
    {
      label: "Total Tickets",
      value: tickets.length,
      icon: TicketIcon,
    },
    {
      label: "Pending Refunds",
      value: pendingRefunds.length,
      icon: Wallet,
    },
    {
      label: "Escalated Tickets",
      value: escalatedTickets.length,
      icon: AlertTriangle,
    },
  ];

  if (loading) {
    return (
      <div className="loading-message">
        Loading admin dashboard...
      </div>
    );
  }

  if (error) {
    return <div className="error-message">{error}</div>;
  }

  return (
    <div>
      <div className="page-header">
        <h1>Welcome, {user?.name}!</h1>
        <p>Monitor and manage customer support operations.</p>
      </div>

      <div className="stats-grid">
        {stats.map(({ label, value, icon: Icon }) => (
          <div className="stat-card" key={label}>
            <div className="stat-icon">
              <Icon size={26} />
            </div>
            <h3>{label}</h3>
            <h2>{value}</h2>
          </div>
        ))}
      </div>

      <div className="content-card">
        <h2>Pending Refund Approvals</h2>

        {pendingRefunds.length === 0 ? (
          <div className="empty-state">
            No pending refund approvals.
          </div>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Refund ID</th>
                  <th>Order ID</th>
                  <th>Amount</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                {pendingRefunds.map((r) => (
                  <tr key={r.id}>
                    <td>#{r.id}</td>
                    <td>#{r.order_id}</td>
                    <td>₹{Number(r.amount).toFixed(2)}</td>
                    <td>
                      <span className="status-badge pending_approval">
                        Pending Approval
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <Link
          to="/admin/refunds"
          className="primary-button"
          style={{ marginTop: 20 }}
        >
          Manage Refunds
        </Link>
      </div>

      <div className="content-card">
        <h2>Escalated Support Tickets</h2>

        {escalatedTickets.length === 0 ? (
          <div className="empty-state">
            No escalated tickets.
          </div>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Ticket ID</th>
                  <th>Subject</th>
                  <th>Priority</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                {escalatedTickets.map((t) => (
                  <tr key={t.id}>
                    <td>#{t.id}</td>
                    <td>{t.subject}</td>
                    <td>{t.priority}</td>
                    <td>
                      <span className="status-badge escalated">
                        Escalated
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <Link
          to="/admin/tickets"
          className="primary-button"
          style={{ marginTop: 20 }}
        >
          Manage Tickets
        </Link>
      </div>
    </div>
  );
}