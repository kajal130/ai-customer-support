import { UserCircle, ShieldCheck } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user } = useAuth();

  return (
    <header className="navbar">
      <div className="navbar-title">
        <h2>
          {user?.role === "admin"
            ? "Admin Portal"
            : "Customer Portal"}
        </h2>

        <p>AI-Powered Customer Support System</p>
      </div>

      <div className="navbar-profile">
        <div className="profile-info">
          <h4>{user?.name}</h4>
          <p>{user?.email}</p>

          <span className={`role-badge ${user?.role}`}>
            {user?.role === "admin" && (
              <ShieldCheck size={14} />
            )}

            {user?.role === "admin"
              ? "Administrator"
              : "Customer"}
          </span>
        </div>

        <div className="profile-avatar">
          <UserCircle size={42} />
        </div>
      </div>
    </header>
  );
}