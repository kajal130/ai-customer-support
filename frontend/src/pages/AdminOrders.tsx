import { useEffect, useState } from "react";
import api from "../services/api";
import type { Order } from "../types";

const transitions: Record<string, string[]> = {
  pending: ["confirmed", "cancelled"],
  confirmed: ["shipped", "cancelled"],
  shipped: ["delivered"],
  delivered: [],
  cancelled: [],
};

export default function AdminOrders() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    api.get<Order[]>("/admin/orders")
      .then((res) => setOrders(res.data))
      .catch(() => setError("Unable to load orders."))
      .finally(() => setLoading(false));
  }, []);

  const updateStatus = async (
    orderId: number,
    status: string
  ) => {
    if (!status || updating !== null) return;

    setUpdating(orderId);
    setError("");
    setSuccess("");

    try {
      const res = await api.patch<Order>(
        `/admin/orders/${orderId}`,
        { status }
      );

      setOrders((prev) =>
        prev.map((order) =>
          order.id === orderId ? res.data : order
        )
      );

      setSuccess("Order status updated successfully!");
    } catch {
      setError("Unable to update order status.");
    } finally {
      setUpdating(null);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>Manage Orders</h1>
        <p>View and update all customer orders.</p>
      </div>

      {error && (
        <div className="error-message">{error}</div>
      )}

      {success && (
        <div className="success-message">{success}</div>
      )}

      <div className="content-card">
        <h2>All Customer Orders ({orders.length})</h2>

        {loading ? (
          <p>Loading orders...</p>
        ) : orders.length === 0 ? (
          <div className="empty-state">
            No orders found.
          </div>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Order ID</th>
                  <th>Customer ID</th>
                  <th>Product</th>
                  <th>Amount</th>
                  <th>Status</th>
                  <th>Update Status</th>
                </tr>
              </thead>

              <tbody>
                {orders.map((order) => (
                  <tr key={order.id}>
                    <td>#{order.id}</td>
                    <td>#{order.user_id}</td>
                    <td>{order.product_name}</td>
                    <td>
                      ₹{Number(order.amount).toFixed(2)}
                    </td>

                    <td>
                      <span
                        className={`status-badge ${order.status}`}
                      >
                        {order.status}
                      </span>
                    </td>

                    <td>
                      {(transitions[order.status] || [])
                        .length === 0 ? (
                        <span>No further action</span>
                      ) : (
                        <select
                          value=""
                          disabled={updating !== null}
                          onChange={(e) =>
                            updateStatus(
                              order.id,
                              e.target.value
                            )
                          }
                          style={{
                            padding: 8,
                            borderRadius: 8,
                            border: "1px solid #cbd5e1",
                          }}
                        >
                          <option value="">
                            {updating === order.id
                              ? "Updating..."
                              : "Change Status"}
                          </option>

                          {transitions[order.status].map(
                            (status) => (
                              <option
                                key={status}
                                value={status}
                              >
                                {status}
                              </option>
                            )
                          )}
                        </select>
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