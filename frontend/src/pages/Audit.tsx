import { useState, useEffect, useCallback } from "react";
import Layout from "../components/Layout";
import { api } from "../api/client";

interface AuditLog {
  id: string;
  timestamp: string;
  user_id: string | null;
  username: string | null;
  role: string | null;
  action: string;
  entity_type: string | null;
  entity_id: string | null;
  status: string;
  ip_address: string | null;
  user_agent: string | null;
  request_method: string | null;
  request_path: string | null;
  metadata_json: Record<string, unknown> | null;
  duration_ms: number | null;
}

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [total, setTotal] = useState(0);
  const [skip, setSkip] = useState(0);
  const limit = 20;

  // Filters
  const [search, setSearch] = useState("");
  const [userId, setUserId] = useState("");
  const [role, setRole] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [selectedLog, setSelectedLog] = useState<AuditLog | null>(null);

  const [loading, setLoading] = useState(false);

  const fetchLogs = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = {
        skip,
        limit,
        search: search.trim() || undefined,
        user_id: userId.trim() || undefined,
        role: role.trim() || undefined,
        status: statusFilter.trim() || undefined,
      };
      const response = await api.get("/audit/", { params });
      setLogs(response.data.logs);
      setTotal(response.data.total);
    } catch (err) {
      console.error("Failed to load audit logs:", err);
    } finally {
      setLoading(false);
    }
  }, [skip, limit, search, userId, role, statusFilter]);


  useEffect(() => {
    const timer = setTimeout(() => {
      fetchLogs();
    }, 0);
    return () => clearTimeout(timer);
  }, [fetchLogs]);

  async function handleSearchSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSkip(0);
    fetchLogs();
  }

  async function handleExport() {
    try {
      const params: Record<string, unknown> = {
        search: search.trim() || undefined,
        user_id: userId.trim() || undefined,
        role: role.trim() || undefined,
        status: statusFilter.trim() || undefined,
      };
      const response = await api.get("/audit/export", { params, responseType: "blob" });
      const blob = new Blob([response.data], { type: "text/csv" });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `audit_export_${new Date().toISOString().split("T")[0]}.csv`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      console.error("CSV Export failed:", err);
    }
  }

  const statusColors: Record<string, { bg: string; text: string }> = {
    SUCCESS: { bg: "#DCFCE7", text: "#15803D" },
    FAILED: { bg: "#FEE2E2", text: "#991B1B" },
  };

  return (
    <Layout>
      <div style={{ padding: "40px", display: "flex", flexDirection: "column", gap: "32px", maxWidth: "1400px" }}>
        
        {/* Header */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <h1 style={{ color: "#111827", fontSize: "36px", fontWeight: "700", margin: 0, marginBottom: "8px" }}>
              Enterprise Audit Trail
            </h1>
            <p style={{ color: "#6B7280", margin: 0, fontSize: "15px" }}>
              Secure activity records monitoring system configurations, authentication attempts, ML runs, and database mutations.
            </p>
          </div>
          
          <div style={{ display: "flex", gap: "12px" }}>
            <button
              onClick={fetchLogs}
              style={{
                padding: "10px 18px",
                background: "#FFFFFF",
                border: "1px solid #D1D5DB",
                borderRadius: "8px",
                fontWeight: "600",
                fontSize: "14px",
                color: "#374151",
                cursor: "pointer",
              }}
            >
              Refresh
            </button>
            <button
              onClick={handleExport}
              style={{
                padding: "10px 18px",
                background: "#2563EB",
                border: "none",
                borderRadius: "8px",
                fontWeight: "600",
                fontSize: "14px",
                color: "#FFFFFF",
                cursor: "pointer",
                boxShadow: "0px 4px 10px rgba(37, 99, 235, 0.15)",
              }}
            >
              Export CSV
            </button>
          </div>
        </div>

        {/* Filter bar */}
        <div style={{
          background: "#FFFFFF",
          borderRadius: "14px",
          padding: "20px",
          border: "1px solid #E5E7EB",
          boxShadow: "0px 2px 8px rgba(0,0,0,0.03)",
          display: "flex",
          flexWrap: "wrap",
          gap: "16px",
          alignItems: "flex-end"
        }}>
          <form onSubmit={handleSearchSubmit} style={{ display: "flex", gap: "10px", flex: 1, minWidth: "250px" }}>
            <input
              type="text"
              placeholder="Search logs..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              style={inputStyle}
            />
            <button
              type="submit"
              style={{
                padding: "10px 16px",
                background: "#4B5563",
                color: "#FFFFFF",
                border: "none",
                borderRadius: "8px",
                fontWeight: "600",
                fontSize: "14px",
                cursor: "pointer",
              }}
            >
              Search
            </button>
          </form>

          <div style={{ display: "flex", gap: "16px", flexWrap: "wrap" }}>
            <div>
              <label style={labelStyle}>User ID</label>
              <input
                type="text"
                placeholder="All Users"
                value={userId}
                onChange={(e) => { setUserId(e.target.value); setSkip(0); }}
                style={filterInputStyle}
              />
            </div>
            <div>
              <label style={labelStyle}>Role</label>
              <select
                value={role}
                onChange={(e) => { setRole(e.target.value); setSkip(0); }}
                style={filterSelectStyle}
              >
                <option value="">All Roles</option>
                <option value="admin">Admin</option>
                <option value="analyst">Analyst</option>
                <option value="investigator">Investigator</option>
              </select>
            </div>
            <div>
              <label style={labelStyle}>Status</label>
              <select
                value={statusFilter}
                onChange={(e) => { setStatusFilter(e.target.value); setSkip(0); }}
                style={filterSelectStyle}
              >
                <option value="">All Statuses</option>
                <option value="SUCCESS">SUCCESS</option>
                <option value="FAILED">FAILED</option>
              </select>
            </div>
          </div>
        </div>

        {/* Logs Table */}
        <div style={{ background: "#FFFFFF", borderRadius: "18px", padding: "24px", boxShadow: "0px 4px 14px rgba(0,0,0,0.06)", border: "1px solid #E5E7EB" }}>
          {loading ? (
            <div style={{ padding: "60px", textAlign: "center", color: "#6B7280", fontWeight: "600" }}>Loading audit records...</div>
          ) : logs.length === 0 ? (
            <div style={{ padding: "60px", textAlign: "center", color: "#6B7280" }}>No audit records matched the selected query.</div>
          ) : (
            <>
              <div style={{ overflowX: "auto" }}>
                <table style={{ width: "100%", borderCollapse: "collapse" }}>
                  <thead>
                    <tr style={{ borderBottom: "2px solid #E5E7EB" }}>
                      <th style={thStyle}>Timestamp (UTC)</th>
                      <th style={thStyle}>User context</th>
                      <th style={thStyle}>Action</th>
                      <th style={thStyle}>Target entity</th>
                      <th style={thStyle}>Status</th>
                      <th style={thStyle}>IP Address</th>
                      <th style={thStyle}>Duration</th>
                      <th style={{ ...thStyle, textAlign: "right" }}>Details</th>
                    </tr>
                  </thead>
                  <tbody>
                    {logs.map((log) => {
                      const stat = statusColors[log.status] || { bg: "#F3F4F6", text: "#374151" };
                      return (
                        <tr key={log.id} style={{ borderBottom: "1px solid #F3F4F6" }}>
                          <td style={{ ...tdStyle, color: "#6B7280", fontSize: "13px" }}>
                            {new Date(log.timestamp).toLocaleString()}
                          </td>
                          <td style={tdStyle}>
                            <div style={{ fontWeight: "600", color: "#111827" }}>{log.username || "System (automated)"}</div>
                            {log.role && <div style={{ fontSize: "11px", color: "#6B7280", textTransform: "capitalize" }}>{log.role}</div>}
                          </td>
                          <td style={{ ...tdStyle, fontWeight: "700", color: "#1E3A8A", fontSize: "13px" }}>{log.action}</td>
                          <td style={tdStyle}>
                            {log.entity_type ? (
                              <div style={{ fontSize: "13px", color: "#374151" }}>
                                <span style={{ fontWeight: "600" }}>{log.entity_type}</span>: <span style={{ fontFamily: "monospace" }}>{log.entity_id || "N/A"}</span>
                              </div>
                            ) : (
                              "—"
                            )}
                          </td>
                          <td style={tdStyle}>
                            <span style={{
                              background: stat.bg,
                              color: stat.text,
                              padding: "4px 10px",
                              borderRadius: "20px",
                              fontSize: "12px",
                              fontWeight: "700",
                            }}>
                              {log.status}
                            </span>
                          </td>
                          <td style={{ ...tdStyle, fontFamily: "monospace", fontSize: "13px", color: "#4B5563" }}>
                            {log.ip_address || "—"}
                          </td>
                          <td style={tdStyle}>
                            {log.duration_ms !== null ? `${log.duration_ms}ms` : "—"}
                          </td>
                          <td style={{ ...tdStyle, textAlign: "right" }}>
                            <button
                              onClick={() => setSelectedLog(log)}
                              style={{
                                padding: "6px 12px",
                                background: "#F3F4F6",
                                border: "none",
                                borderRadius: "6px",
                                fontSize: "12px",
                                fontWeight: "600",
                                color: "#374151",
                                cursor: "pointer",
                              }}
                            >
                              Inspect
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: "24px" }}>
                <span style={{ fontSize: "14px", color: "#6B7280" }}>
                  Showing <span style={{ fontWeight: "600", color: "#111827" }}>{skip + 1}</span> to <span style={{ fontWeight: "600", color: "#111827" }}>{Math.min(skip + limit, total)}</span> of <span style={{ fontWeight: "600", color: "#111827" }}>{total}</span> entries
                </span>
                <div style={{ display: "flex", gap: "8px" }}>
                  <button
                    disabled={skip === 0}
                    onClick={() => setSkip(Math.max(0, skip - limit))}
                    style={pageBtnStyle}
                  >
                    Previous
                  </button>
                  <button
                    disabled={skip + limit >= total}
                    onClick={() => setSkip(skip + limit)}
                    style={pageBtnStyle}
                  >
                    Next
                  </button>
                </div>
              </div>
            </>
          )}
        </div>

        {/* Details Drawer Modal */}
        {selectedLog && (
          <div style={{
            position: "fixed",
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: "rgba(0, 0, 0, 0.4)",
            display: "flex",
            justifyContent: "flex-end",
            zIndex: 999,
          }} onClick={() => setSelectedLog(null)}>
            <div style={{
              width: "500px",
              background: "#FFFFFF",
              height: "100%",
              boxShadow: "-4px 0px 24px rgba(0,0,0,0.15)",
              padding: "40px",
              boxSizing: "border-box",
              display: "flex",
              flexDirection: "column",
              gap: "24px",
              overflowY: "auto"
            }} onClick={(e) => e.stopPropagation()}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <h3 style={{ margin: 0, color: "#111827", fontSize: "20px", fontWeight: "700" }}>Inspect Log Entry</h3>
                <button
                  onClick={() => setSelectedLog(null)}
                  style={{
                    border: "none",
                    background: "transparent",
                    fontSize: "20px",
                    cursor: "pointer",
                    color: "#9CA3AF"
                  }}
                >
                  ✕
                </button>
              </div>

              <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                <div>
                  <div style={drawerLabelStyle}>Log ID</div>
                  <div style={drawerValueStyle}>{selectedLog.id}</div>
                </div>
                <div>
                  <div style={drawerLabelStyle}>Timestamp</div>
                  <div style={drawerValueStyle}>{new Date(selectedLog.timestamp).toUTCString()}</div>
                </div>
                <div>
                  <div style={drawerLabelStyle}>Action performed</div>
                  <div style={{ ...drawerValueStyle, fontWeight: "700", color: "#1E3A8A" }}>{selectedLog.action}</div>
                </div>
                <div>
                  <div style={drawerLabelStyle}>User context</div>
                  <div style={drawerValueStyle}>{selectedLog.username || "System"} ({selectedLog.role || "N/A"})</div>
                </div>
                <div>
                  <div style={drawerLabelStyle}>API Call Path</div>
                  <div style={{ ...drawerValueStyle, fontFamily: "monospace" }}>{selectedLog.request_method} {selectedLog.request_path}</div>
                </div>
                <div>
                  <div style={drawerLabelStyle}>User-Agent</div>
                  <div style={{ ...drawerValueStyle, fontSize: "12px", color: "#6B7280", wordBreak: "break-all" }}>{selectedLog.user_agent}</div>
                </div>
                <div>
                  <div style={drawerLabelStyle}>Metadata JSON</div>
                  <pre style={{
                    background: "#F9FAFB",
                    border: "1px solid #E5E7EB",
                    borderRadius: "8px",
                    padding: "12px",
                    fontSize: "12px",
                    fontFamily: "monospace",
                    overflowX: "auto"
                  }}>
                    {JSON.stringify(selectedLog.metadata_json, null, 2)}
                  </pre>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}

const inputStyle = {
  padding: "10px 14px",
  borderRadius: "8px",
  border: "1px solid #D1D5DB",
  fontSize: "14px",
  outline: "none",
  width: "250px",
};

const filterInputStyle = {
  padding: "8px 12px",
  borderRadius: "8px",
  border: "1px solid #D1D5DB",
  fontSize: "13px",
  outline: "none",
  width: "120px",
};

const filterSelectStyle = {
  padding: "8px 12px",
  borderRadius: "8px",
  border: "1px solid #D1D5DB",
  fontSize: "13px",
  outline: "none",
  background: "#FFFFFF",
};

const labelStyle = {
  display: "block",
  fontSize: "11px",
  fontWeight: "600",
  color: "#4B5563",
  marginBottom: "4px",
  textTransform: "uppercase" as const,
};

const thStyle = {
  padding: "12px 16px",
  textAlign: "left" as const,
  color: "#6B7280",
  fontSize: "13px",
  fontWeight: "600",
};

const tdStyle = {
  padding: "14px 16px",
  fontSize: "14px",
  color: "#374151",
};

const pageBtnStyle = {
  padding: "8px 14px",
  background: "#FFFFFF",
  border: "1px solid #D1D5DB",
  borderRadius: "6px",
  fontSize: "13px",
  fontWeight: "600",
  color: "#374151",
  cursor: "pointer",
};

const drawerLabelStyle = {
  fontSize: "11px",
  color: "#6B7280",
  fontWeight: "600",
  textTransform: "uppercase" as const,
  marginBottom: "4px",
};

const drawerValueStyle = {
  fontSize: "14px",
  color: "#111827",
  fontWeight: "500",
};
