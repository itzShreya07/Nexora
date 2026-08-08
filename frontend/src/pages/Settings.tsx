import { useState } from "react";
import Layout from "../components/Layout";

interface SettingSection {
  id: string;
  title: string;
  icon: string;
  settings: Setting[];
}

interface Setting {
  key: string;
  label: string;
  description: string;
  type: "toggle" | "input" | "select";
  value: string | boolean;
  options?: string[];
}

const defaultSections: SettingSection[] = [
  {
    id: "fraud",
    title: "Fraud Detection",
    icon: "🔍",
    settings: [
      {
        key: "ml_enabled",
        label: "Enable ML Scoring",
        description: "Use CatBoost machine learning model for fraud probability scoring.",
        type: "toggle",
        value: true,
      },
      {
        key: "graph_enabled",
        label: "Enable Graph Intelligence",
        description: "Use Neo4j graph analysis for pattern and cycle detection.",
        type: "toggle",
        value: true,
      },
      {
        key: "auto_case_creation",
        label: "Auto Case Creation",
        description: "Automatically create investigation cases for HIGH/CRITICAL risk transactions.",
        type: "toggle",
        value: true,
      },
      {
        key: "risk_threshold",
        label: "High Risk Threshold",
        description: "Score above which transactions are auto-flagged as HIGH risk.",
        type: "select",
        value: "60",
        options: ["50", "60", "70", "80"],
      },
    ],
  },
  {
    id: "notifications",
    title: "Notifications",
    icon: "🔔",
    settings: [
      {
        key: "email_alerts",
        label: "Email Alerts",
        description: "Send email notifications for critical fraud events.",
        type: "toggle",
        value: true,
      },
      {
        key: "alert_recipient",
        label: "Alert Recipient",
        description: "Email address to receive fraud alert notifications.",
        type: "input",
        value: "fraud-team@nexora.com",
      },
    ],
  },
  {
    id: "sla",
    title: "SLA Configuration",
    icon: "⏱",
    settings: [
      {
        key: "sla_hours",
        label: "Case SLA Window",
        description: "Hours before an unresolved case is automatically escalated.",
        type: "select",
        value: "24",
        options: ["12", "24", "48", "72"],
      },
      {
        key: "auto_escalate",
        label: "Auto Escalation",
        description: "Automatically escalate cases that breach SLA window.",
        type: "toggle",
        value: true,
      },
    ],
  },
  {
    id: "graph",
    title: "Graph Intelligence",
    icon: "🕸",
    settings: [
      {
        key: "neo4j_uri",
        label: "Neo4j Connection URI",
        description: "Bolt URI for Neo4j graph database connection.",
        type: "input",
        value: "bolt://localhost:7687",
      },
      {
        key: "graph_sync_interval",
        label: "Graph Sync Interval",
        description: "How often to sync transactions to graph database.",
        type: "select",
        value: "realtime",
        options: ["realtime", "1min", "5min", "15min"],
      },
    ],
  },
];

export default function Settings() {
  const [sections, setSections] = useState<SettingSection[]>(defaultSections);
  const [saved, setSaved] = useState(false);

  function toggleSetting(sectionId: string, key: string) {
    setSections((prev) =>
      prev.map((s) =>
        s.id !== sectionId
          ? s
          : {
              ...s,
              settings: s.settings.map((setting) =>
                setting.key !== key
                  ? setting
                  : { ...setting, value: !setting.value }
              ),
            }
      )
    );
  }

  function updateSetting(sectionId: string, key: string, value: string) {
    setSections((prev) =>
      prev.map((s) =>
        s.id !== sectionId
          ? s
          : {
              ...s,
              settings: s.settings.map((setting) =>
                setting.key !== key ? setting : { ...setting, value }
              ),
            }
      )
    );
  }

  function handleSave() {
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  }

  return (
    <Layout>
      <div style={{ padding: "40px", maxWidth: "900px" }}>
        {/* Header */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "32px" }}>
          <div>
            <h1 style={{ color: "#111827", fontSize: "36px", fontWeight: "700", margin: 0, marginBottom: "8px" }}>
              Platform Settings
            </h1>
            <p style={{ color: "#6B7280", margin: 0, fontSize: "15px" }}>
              Configure fraud detection thresholds, ML models, and notification rules.
            </p>
          </div>

          <button
            onClick={handleSave}
            style={{
              padding: "12px 24px",
              background: saved ? "#16A34A" : "#2563EB",
              color: "#FFFFFF",
              border: "none",
              borderRadius: "10px",
              fontWeight: "600",
              fontSize: "15px",
              cursor: "pointer",
              transition: "background 0.2s ease",
            }}
          >
            {saved ? "✓ Saved" : "Save Settings"}
          </button>
        </div>

        {saved && (
          <div
            style={{
              background: "#DCFCE7",
              border: "1px solid #BBF7D0",
              borderRadius: "12px",
              padding: "14px 20px",
              marginBottom: "24px",
              color: "#166534",
              fontWeight: "600",
            }}
          >
            ✓ Settings saved successfully.
          </div>
        )}

        {/* Setting Sections */}
        <div style={{ display: "flex", flexDirection: "column", gap: "24px" }}>
          {sections.map((section) => (
            <div
              key={section.id}
              style={{
                background: "#FFFFFF",
                borderRadius: "18px",
                padding: "28px",
                boxShadow: "0px 4px 14px rgba(0,0,0,0.06)",
                border: "1px solid #E5E7EB",
              }}
            >
              <h2 style={{ margin: 0, marginBottom: "20px", color: "#111827", fontSize: "18px", fontWeight: "700" }}>
                {section.icon} {section.title}
              </h2>

              <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                {section.settings.map((setting) => (
                  <div
                    key={setting.key}
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      padding: "16px",
                      background: "#F9FAFB",
                      borderRadius: "12px",
                      border: "1px solid #E5E7EB",
                      gap: "16px",
                    }}
                  >
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ fontWeight: "600", color: "#111827", fontSize: "14px" }}>{setting.label}</div>
                      <div style={{ color: "#6B7280", fontSize: "13px", marginTop: "4px" }}>{setting.description}</div>
                    </div>

                    <div style={{ flexShrink: 0 }}>
                      {setting.type === "toggle" && (
                        <button
                          onClick={() => toggleSetting(section.id, setting.key)}
                          style={{
                            width: "52px",
                            height: "28px",
                            borderRadius: "999px",
                            border: "none",
                            background: setting.value ? "#2563EB" : "#D1D5DB",
                            cursor: "pointer",
                            position: "relative",
                            transition: "background 0.2s ease",
                          }}
                        >
                          <span
                            style={{
                              position: "absolute",
                              top: "3px",
                              left: setting.value ? "27px" : "3px",
                              width: "22px",
                              height: "22px",
                              borderRadius: "999px",
                              background: "#FFFFFF",
                              transition: "left 0.2s ease",
                            }}
                          />
                        </button>
                      )}

                      {setting.type === "input" && (
                        <input
                          type="text"
                          value={String(setting.value)}
                          onChange={(e) => updateSetting(section.id, setting.key, e.target.value)}
                          style={{
                            padding: "8px 12px",
                            borderRadius: "8px",
                            border: "1px solid #D1D5DB",
                            fontSize: "14px",
                            width: "240px",
                            outline: "none",
                          }}
                        />
                      )}

                      {setting.type === "select" && setting.options && (
                        <select
                          value={String(setting.value)}
                          onChange={(e) => updateSetting(section.id, setting.key, e.target.value)}
                          style={{
                            padding: "8px 12px",
                            borderRadius: "8px",
                            border: "1px solid #D1D5DB",
                            fontSize: "14px",
                            background: "#FFFFFF",
                            cursor: "pointer",
                          }}
                        >
                          {setting.options.map((opt) => (
                            <option key={opt} value={opt}>{opt}</option>
                          ))}
                        </select>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        {/* Version Info */}
        <div style={{ marginTop: "32px", padding: "16px", color: "#9CA3AF", fontSize: "13px", textAlign: "center" }}>
          Nexora Fraud Intelligence Platform v1.0.0 • Backend: FastAPI • Graph: Neo4j • ML: CatBoost
        </div>
      </div>
    </Layout>
  );
}
