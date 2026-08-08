import { useEffect, useState } from "react";
import Layout from "../components/Layout";
import { api } from "../api/client";

interface SystemStats {
  total_transactions: number;
  flagged_transactions: number;
  total_cases: number;
  open_cases: number;
  total_alerts: number;
  open_alerts: number;
}

const DEMO_USERS = [
  { id: "USR001", username: "admin", role: "ADMIN", status: "Active", lastLogin: "2024-01-15 09:23 AM" },
  { id: "USR002", username: "analyst", role: "ANALYST", status: "Active", lastLogin: "2024-01-15 08:45 AM" },
  { id: "USR003", username: "investigator", role: "INVESTIGATOR", status: "Active", lastLogin: "2024-01-14 06:12 PM" },
];

const ROLE_COLORS: Record<string, string> = {
  ADMIN: "#DC2626",
  ANALYST: "#2563EB",
  INVESTIGATOR: "#EA580C",
};

export default function Admin() {
  const [stats, setStats] = useState<SystemStats | null>(null);
  const [selectedTab, setSelectedTab] = useState<"users" | "system" | "audit">("users");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadStats() {
      try {
        const [dashRes] = await Promise.all([
          api.get("/dashboard/summary"),
        ]);

        const dash = dashRes.data;
        setStats({
          total_transactions: dash.total_transactions ?? 0,
          flagged_transactions: dash.flagged_transactions ?? 0,
          total_cases: (dash.open_cases ?? 0) + (dash.resolved_cases ?? 0),
          open_cases: dash.open_cases ?? 0,
          total_alerts: (dash.open_alerts ?? 0) + (dash.critical_alerts ?? 0),
          open_alerts: dash.open_alerts ?? 0,
        });
      } catch {
        // Graceful degradation — stats unavailable
      } finally {
        setLoading(false);
      }
    }
    loadStats();
  }, []);

  const tabStyle = (tab: string) => ({
    padding: "10px 20px",
    borderRadius: "10px",
    border: "none",
    fontWeight: "600",
    cursor: "pointer",
    background: selectedTab === tab ? "#2563EB" : "#F3F4F6",
    color: selectedTab === tab ? "#FFFFFF" : "#6B7280",
    fontSize: "14px",
  });

  return (
    <Layout>
      <div style={{ padding: "40px" }}>
        {/* Header */}
        <div style={{ marginBottom: "32px" }}>
          <h1 style={{ color: "#111827", fontSize: "36px", fontWeight: "700", margin: 0, marginBottom: "8px" }}>
            Admin Panel
          </h1>
          <p style={{ color: "#6B7280", margin: 0, fontSize: "15px" }}>
            Manage platform users, monitor system health, and review audit logs.
          </p>
        </div>

        {/* System Health Cards */}
        {!loading && stats && (
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
              gap: "20px",
              marginBottom: "32px",
            }}
          >
            <StatCard label="Total Transactions" value={stats.total_transactions.toLocaleString()} color="#2563EB" />
            <StatCard label="Flagged Transactions" value={stats.flagged_transactions.toLocaleString()} color="#DC2626" />
            <StatCard label="Open Cases" value={stats.open_cases.toLocaleString()} color="#EA580C" />
            <StatCard label="Open Alerts" value={stats.open_alerts.toLocaleString()} color="#DC2626" />
            <StatCard label="Registered Users" value={DEMO_USERS.length.toString()} color="#16A34A" />
          </div>
        )}

        {/* Tabs */}
        <div style={{ display: "flex", gap: "12px", marginBottom: "24px" }}>
          <button style={tabStyle("users")} onClick={() => setSelectedTab("users")}>👥 Users</button>
          <button style={tabStyle("system")} onClick={() => setSelectedTab("system")}>⚙️ System</button>
          <button style={tabStyle("audit")} onClick={() => setSelectedTab("audit")}>📋 Audit Log</button>
        </div>

        {/* Users Tab */}
        {selectedTab === "users" && (
          <div style={{ background: "#FFFFFF", borderRadius: "18px", padding: "24px", boxShadow: "0px 4px 14px rgba(0,0,0,0.06)", border: "1px solid #E5E7EB" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "20px" }}>
              <h2 style={{ margin: 0, color: "#111827", fontSize: "20px", fontWeight: "700" }}>User Management</h2>
              <span style={{ fontSize: "13px", color: "#6B7280", background: "#F3F4F6", padding: "6px 12px", borderRadius: "20px" }}>
                {DEMO_USERS.length} active users
              </span>
            </div>

            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr style={{ borderBottom: "2px solid #E5E7EB" }}>
                  {["User ID", "Username", "Role", "Status", "Last Login"].map((h) => (
                    <th key={h} style={{ padding: "12px 16px", textAlign: "left", color: "#6B7280", fontSize: "13px", fontWeight: "600" }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {DEMO_USERS.map((user) => (
                  <tr key={user.id} style={{ borderBottom: "1px solid #F3F4F6" }}>
                    <td style={{ padding: "14px 16px", color: "#6B7280", fontSize: "13px", fontFamily: "monospace" }}>{user.id}</td>
                    <td style={{ padding: "14px 16px", fontWeight: "600", color: "#111827" }}>{user.username}</td>
                    <td style={{ padding: "14px 16px" }}>
                      <span style={{
                        background: ROLE_COLORS[user.role] + "18",
                        color: ROLE_COLORS[user.role],
                        padding: "4px 10px",
                        borderRadius: "20px",
                        fontSize: "12px",
                        fontWeight: "700",
                      }}>
                        {user.role}
                      </span>
                    </td>
                    <td style={{ padding: "14px 16px" }}>
                      <span style={{ background: "#DCFCE7", color: "#166534", padding: "4px 10px", borderRadius: "20px", fontSize: "12px", fontWeight: "600" }}>
                        {user.status}
                      </span>
                    </td>
                    <td style={{ padding: "14px 16px", color: "#6B7280", fontSize: "13px" }}>{user.lastLogin}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* System Tab */}
        {selectedTab === "system" && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "24px" }}>
            <ServiceCard
              name="FastAPI Backend"
              endpoint="http://127.0.0.1:8000/health"
              icon="🚀"
            />
            <ServiceCard
              name="PostgreSQL Database"
              endpoint="http://127.0.0.1:8000/health/db"
              icon="🗄"
            />
            <ServiceCard
              name="Neo4j Graph Database"
              endpoint="http://127.0.0.1:8000/health/graph"
              icon="🕸"
            />
            <ServiceCard
              name="ML Model (CatBoost)"
              endpoint="http://127.0.0.1:8000/fraud/test"
              icon="🤖"
            />
          </div>
        )}

        {/* Audit Tab */}
        {selectedTab === "audit" && (
          <div style={{ background: "#FFFFFF", borderRadius: "18px", padding: "24px", boxShadow: "0px 4px 14px rgba(0,0,0,0.06)", border: "1px solid #E5E7EB" }}>
            <h2 style={{ margin: 0, marginBottom: "20px", color: "#111827", fontSize: "20px", fontWeight: "700" }}>Recent Audit Events</h2>

            {AUDIT_EVENTS.map((event, i) => (
              <div
                key={i}
                style={{
                  padding: "12px 16px",
                  borderBottom: "1px solid #F3F4F6",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                }}
              >
                <div>
                  <span style={{ fontWeight: "600", color: "#111827", fontSize: "14px" }}>{event.action}</span>
                  <span style={{ color: "#6B7280", fontSize: "13px", marginLeft: "8px" }}>by {event.user}</span>
                </div>
                <span style={{ color: "#9CA3AF", fontSize: "12px" }}>{event.time}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </Layout>
  );
}

function StatCard({ label, value, color }: { label: string; value: string; color: string }) {
  return (
    <div style={{ background: "#FFFFFF", borderRadius: "16px", padding: "20px", boxShadow: "0px 4px 12px rgba(0,0,0,0.06)", border: "1px solid #E5E7EB" }}>
      <div style={{ color: "#6B7280", fontSize: "12px", fontWeight: "600", textTransform: "uppercase", marginBottom: "8px" }}>{label}</div>
      <div style={{ color, fontSize: "28px", fontWeight: "700" }}>{value}</div>
    </div>
  );
}

function ServiceCard({ name, endpoint, icon }: { name: string; endpoint: string; icon: string }) {
  const [status, setStatus] = useState<"loading" | "healthy" | "unhealthy">("loading");

  useEffect(() => {
    fetch(endpoint)
      .then((res) => setStatus(res.ok ? "healthy" : "unhealthy"))
      .catch(() => setStatus("unhealthy"));
  }, [endpoint]);

  return (
    <div style={{ background: "#FFFFFF", borderRadius: "18px", padding: "24px", boxShadow: "0px 4px 14px rgba(0,0,0,0.06)", border: "1px solid #E5E7EB" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
          <span style={{ fontSize: "28px" }}>{icon}</span>
          <div>
            <div style={{ fontWeight: "700", color: "#111827", fontSize: "16px" }}>{name}</div>
            <div style={{ color: "#9CA3AF", fontSize: "12px", marginTop: "2px" }}>{endpoint}</div>
          </div>
        </div>
        <span
          style={{
            padding: "6px 14px",
            borderRadius: "20px",
            fontSize: "12px",
            fontWeight: "700",
            background: status === "healthy" ? "#DCFCE7" : status === "unhealthy" ? "#FEE2E2" : "#F3F4F6",
            color: status === "healthy" ? "#166534" : status === "unhealthy" ? "#991B1B" : "#6B7280",
          }}
        >
          {status === "loading" ? "Checking..." : status === "healthy" ? "● Healthy" : "● Offline"}
        </span>
      </div>
    </div>
  );
}

const AUDIT_EVENTS = [
  { action: "Case RESOLVED", user: "investigator", time: "2024-01-15 09:12 AM" },
  { action: "Alert ACKNOWLEDGED", user: "analyst", time: "2024-01-15 09:05 AM" },
  { action: "Transaction Created", user: "SYSTEM", time: "2024-01-15 08:58 AM" },
  { action: "Case ESCALATED (SLA Breach)", user: "SYSTEM", time: "2024-01-15 08:45 AM" },
  { action: "User Login", user: "admin", time: "2024-01-15 08:30 AM" },
  { action: "Graph Sync Completed", user: "SYSTEM", time: "2024-01-15 08:01 AM" },
  { action: "Report Generated", user: "analyst", time: "2024-01-14 05:30 PM" },
];
