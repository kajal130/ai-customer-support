import { NavLink } from "react-router-dom";
import {
  Bot,
  LayoutDashboard,
  ShoppingBag,
  Ticket,
  MessageSquare,
  Wallet,
  LogOut,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Sidebar() {
  const { user, logout } = useAuth();

  const customerLinks = [
    {
      name: "Dashboard",
      path: "/customer/dashboard",
      icon: LayoutDashboard,
    },
    {
      name: "My Orders",
      path: "/customer/orders",
      icon: ShoppingBag,
    },
    {
      name: "Support Tickets",
      path: "/customer/tickets",
      icon: Ticket,
    },
    {
      name: "AI Chat",
      path: "/customer/chat",
      icon: MessageSquare,
    },
    {
      name: "My Refunds",
      path: "/customer/refunds",
      icon: Wallet,
    },
  ];

  const adminLinks = [
    {
      name: "Dashboard",
      path: "/admin/dashboard",
      icon: LayoutDashboard,
    },
    {
      name: "Manage Orders",
      path: "/admin/orders",
      icon: ShoppingBag,
    },
    {
      name: "Manage Tickets",
      path: "/admin/tickets",
      icon: Ticket,
    },
    {
      name: "Manage Refunds",
      path: "/admin/refunds",
      icon: Wallet,
    },
  ];

  const links =
    user?.role === "admin" ? adminLinks : customerLinks;

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <Bot size={32} />
        <span>AI Support</span>
      </div>

      <div className="sidebar-role">
        {user?.role === "admin"
          ? "Admin Panel"
          : "Customer Panel"}
      </div>

      <nav className="sidebar-nav">
        {links.map(({ name, path, icon: Icon }) => (
          <NavLink key={path} to={path}
            className={({ isActive }) =>
              isActive ? "nav-item active" : "nav-item"
            }>
            <Icon size={20} />
            <span>{name}</span>
          </NavLink>
        ))}
      </nav>

      <button className="logout-button" onClick={logout}>
        <LogOut size={20} />
        <span>Logout</span>
      </button>
    </aside>
  );
}