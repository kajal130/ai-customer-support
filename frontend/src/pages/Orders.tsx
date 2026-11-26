import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { ShoppingBag, Plus } from "lucide-react";
import api from "../services/api";
import type { Order } from "../types";

export default function Orders() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [productName, setProductName] = useState("");
  const [amount, setAmount] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    api.get<Order[]>("/orders")
      .then((res) => setOrders(res.data))
      .catch(() => setError("Unable to load orders."))
      .finally(() => setLoading(false));
  }, []);

  const createOrder = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    setSaving(true);
    try {
      const res = await api.post<Order>("/orders", {
        product_name: productName.trim(),
        amount: amount,
      });
      setOrders((prev) => [res.data, ...prev]);
      setProductName("");
      setAmount("");
      setShowForm(false);
      setSuccess("Order created successfully!");
    } catch {
      setError("Unable to create order.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>My Orders</h1>
        <p>View and manage your orders.</p>
      </div>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      <button className="primary-button"
        onClick={() => setShowForm(!showForm)}
        style={{ marginBottom: 20 }}>
        <Plus size={18} />
        {showForm ? "Cancel" : "Create Order"}
      </button>

      {showForm && (
        <div className="content-card">
          <h2>Create New Order</h2>
          <form onSubmit={createOrder}>
            <div className="form-group">
              <label>Product Name</label>
              <input value={productName} required
                maxLength={255}
                onChange={(e) => setProductName(e.target.value)} />
            </div>
            <div className="form-group">
              <label>Amount (₹)</label>
              <input type="number" min="0.01" step="0.01"
                value={amount} required
                onChange={(e) => setAmount(e.target.value)} />
            </div>
            <button className="primary-button" disabled={saving}>
              {saving ? "Creating..." : "Submit Order"}
            </button>
          </form>
        </div>
      )}

      <div className="content-card">
        <h2><ShoppingBag size={20} /> Order History</h2>
        {loading ? <p>Loading orders...</p> : orders.length === 0 ? (
          <div className="empty-state">No orders found.</div>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Order ID</th><th>Product</th><th>Amount</th>
                  <th>Status</th><th>Date</th>
                </tr>
              </thead>
              <tbody>
                {orders.map((order) => (
                  <tr key={order.id}>
                    <td>#{order.id}</td>
                    <td>{order.product_name}</td>
                    <td>₹{Number(order.amount).toFixed(2)}</td>
                    <td><span className={`status-badge ${order.status}`}>
                      {order.status}
                    </span></td>
                    <td>{order.created_at
                      ? new Date(order.created_at).toLocaleDateString()
                      : "—"}</td>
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