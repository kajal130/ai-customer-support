import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import DashboardLayout from "./layouts/DashboardLayout";

import Login from "./pages/Login";
import Register from "./pages/Register";

import CustomerDashboard from "./pages/CustomerDashboard";
import Orders from "./pages/Orders";
import Tickets from "./pages/Tickets";
import Chat from "./pages/Chat";
import Refunds from "./pages/Refunds";

import AdminDashboard from "./pages/AdminDashboard";
import AdminOrders from "./pages/AdminOrders";
import AdminTickets from "./pages/AdminTickets";
import AdminRefunds from "./pages/AdminRefunds";

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/" element={<Navigate to="/login" replace />} />

          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          {/* Customer Routes */}

          <Route element={<ProtectedRoute role="customer" />}>
            <Route element={<DashboardLayout />}>

              <Route
                path="/customer/dashboard"
                element={<CustomerDashboard />}
              />

              <Route
                path="/customer/orders"
                element={<Orders />}
              />

              <Route
                path="/customer/tickets"
                element={<Tickets />}
              />

              <Route
                path="/customer/chat"
                element={<Chat />}
              />

              <Route
                path="/customer/refunds"
                element={<Refunds />}
              />

            </Route>
          </Route>

          {/* Admin Routes */}

          <Route element={<ProtectedRoute role="admin" />}>
            <Route element={<DashboardLayout />}>

              <Route
                path="/admin/dashboard"
                element={<AdminDashboard />}
              />

              <Route
                path="/admin/orders"
                element={<AdminOrders />}
              />

              <Route
                path="/admin/tickets"
                element={<AdminTickets />}
              />

              <Route
                path="/admin/refunds"
                element={<AdminRefunds />}
              />

            </Route>
          </Route>

          <Route
            path="*"
            element={<Navigate to="/login" replace />}
          />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}