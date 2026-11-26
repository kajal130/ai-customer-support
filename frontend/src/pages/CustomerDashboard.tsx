import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ShoppingBag, Ticket as TicketIcon, Wallet, Bot } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import type { Order, Ticket, Refund } from "../types";

export default function CustomerDashboard() {
  const { user } = useAuth();
  const [orders, setOrders] = useState<Order[]>([]);
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [refunds, setRefunds] = useState<Refund[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [o, t, r] = await Promise.all([
          api.get<Order[]>("/orders"),
          api.get<Ticket[]>("/tickets"),
          api.get<Refund[]>("/refunds"),
        ]);
        setOrders(o.data);
        setTickets(t.data);
        setRefunds(r.data);
      } catch {
        setError("Unable to load dashboard data.");
      } finally {
        setLoading(false);
      }
    };
    void fetchData();
  }, []);

  const openTickets = tickets.filter(
    (t) => !["resolved", "closed"].includes(t.status)
  ).length;

  const stats = [
    { label: "Total Orders", value: orders.length, icon: ShoppingBag },
    { label: "Open Tickets", value: openTickets, icon: TicketIcon },
    { label: "Total Refunds", value: refunds.length, icon: Wallet },
    { label: "AI Support", value: "24/7", icon: Bot },
  ];

  if (loading) return <div className="loading-message">Loading dashboard...</div>;
  if (error) return <div className="error-message">{error}</div>;

  return (
    <div>
      <div className="page-header">
        <h1>Welcome, {user?.name}!</h1>
        <p>Manage your orders, tickets and refund requests.</p>
      </div>

      <div className="stats-grid">
        {stats.map(({ label, value, icon: Icon }) => (
          <div className="stat-card" key={label}>
            <div className="stat-icon"><Icon size={26} /></div>
            <h3>{label}</h3>
            <h2>{value}</h2>
          </div>
        ))}
      </div>

      <div className="content-card">
        <h2>Need Help?</h2>
        <p style={{ marginBottom: 18 }}>
          Get assistance with orders, refunds and support policies.
        </p>
        <Link to="/customer/chat" className="primary-button">
          <Bot size={20} /> Start AI Chat
        </Link>
      </div>

      <div className="content-card">
        <h2>Recent Support Tickets</h2>
        {tickets.length === 0 ? (
          <div className="empty-state">No support tickets found.</div>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr><th>ID</th><th>Subject</th><th>Priority</th><th>Status</th></tr>
              </thead>
              <tbody>
                {tickets.slice(0, 5).map((t) => (
                  <tr key={t.id}>
                    <td>#{t.id}</td>
                    <td>{t.subject}</td>
                    <td>{t.priority}</td>
                    <td><span className={`status-badge ${t.status}`}>
                      {t.status.replace(/_/g, " ")}
                    </span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Link to="/customer/tickets" className="primary-button"
          style={{ marginTop: 20 }}>View All Tickets</Link>
      </div>
    </div>
  );
}