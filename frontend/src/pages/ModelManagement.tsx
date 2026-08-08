import { useState, useEffect } from "react";
import axios from "axios";
import Layout from "../components/Layout";
import { api } from "../api/client";

interface ModelVersion {
  version_id: string;
  version: string;
  model_path: string;
  trained_at: string;
  dataset_size: number;
  precision: number;
  recall: number;
  f1: number;
  roc_auc: number;
  accuracy: number;
  is_active: boolean;
}

interface RetrainStatus {
  status: "IDLE" | "RUNNING" | "SUCCESS" | "FAILED";
  last_run: unknown;
  error: string | null;
}

export default function ModelManagement() {
  const [models, setModels] = useState<ModelVersion[]>([]);
  const [retrainStatus, setRetrainStatus] = useState<RetrainStatus>({
    status: "IDLE",
    last_run: null,
    error: null,
  });
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<{ text: string; isError: boolean } | null>(null);

  async function loadModels() {
    try {
      const response = await api.get("/ml/models");
      setModels(response.data);
    } catch (err) {
      console.error("Failed to load model versions:", err);
    }
  }

  async function checkRetrainStatus() {
    try {
      const response = await api.get("/ml/retrain/status");
      setRetrainStatus(response.data);
    } catch (err) {
      console.error("Failed to fetch retraining status:", err);
    }
  }

  useEffect(() => {
    async function init() {
      setLoading(true);
      await Promise.all([loadModels(), checkRetrainStatus()]);
      setLoading(false);
    }
    init();

    // Poll status while retraining
    const timer = setInterval(() => {
      checkRetrainStatus();
    }, 4000);

    return () => clearInterval(timer);
  }, []);

  // Reload models list when status changes from RUNNING to SUCCESS
  useEffect(() => {
    if (retrainStatus.status === "SUCCESS") {
      setTimeout(() => {
        loadModels();
      }, 0);
    }
  }, [retrainStatus.status]);

  async function handleRetrain() {
    setMessage(null);
    try {
      await api.post("/ml/retrain");
      setMessage({ text: "Retraining job started in background.", isError: false });
      checkRetrainStatus();
    } catch (err) {
      const errMsg = axios.isAxiosError(err) ? err.response?.data?.detail : "Failed to trigger retraining.";
      setMessage({ text: errMsg || "Failed to trigger retraining.", isError: true });
    }
  }

  async function handleActivate(version: string) {
    if (!window.confirm(`Are you sure you want to activate model version "${version}"?`)) return;

    setMessage(null);
    try {
      await api.post(`/ml/models/${version}/activate`);
      setMessage({ text: `Model version "${version}" activated successfully!`, isError: false });
      loadModels();
    } catch (err) {
      const errMsg = axios.isAxiosError(err) ? err.response?.data?.detail : "Failed to activate model.";
      setMessage({ text: errMsg || "Failed to activate model.", isError: true });
    }
  }

  async function handleDelete(version: string) {
    if (!window.confirm(`Are you sure you want to permanently delete model version "${version}"?`)) return;

    setMessage(null);
    try {
      await api.delete(`/ml/models/${version}`);
      setMessage({ text: `Model version "${version}" deleted successfully.`, isError: false });
      loadModels();
    } catch (err) {
      const errMsg = axios.isAxiosError(err) ? err.response?.data?.detail : "Failed to delete model.";
      setMessage({ text: errMsg || "Failed to delete model.", isError: true });
    }
  }

  const activeModel = models.find((m) => m.is_active);

  return (
    <Layout>
      <div style={{ padding: "40px", display: "flex", flexDirection: "column", gap: "32px", maxWidth: "1200px" }}>
        
        {/* Header */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <h1 style={{ color: "#111827", fontSize: "36px", fontWeight: "700", margin: 0, marginBottom: "8px" }}>
              ML Model Versioning & Retraining
            </h1>
            <p style={{ color: "#6B7280", margin: 0, fontSize: "15px" }}>
              Monitor model versions, evaluate metrics, retrain models on investigator feedback, or rollback active pipelines.
            </p>
          </div>
          
          <button
            onClick={handleRetrain}
            disabled={retrainStatus.status === "RUNNING"}
            style={{
              padding: "12px 24px",
              background: retrainStatus.status === "RUNNING" ? "#9CA3AF" : "#2563EB",
              color: "#FFFFFF",
              border: "none",
              borderRadius: "10px",
              fontWeight: "600",
              cursor: retrainStatus.status === "RUNNING" ? "not-allowed" : "pointer",
              boxShadow: "0px 4px 10px rgba(37, 99, 235, 0.2)",
            }}
          >
            {retrainStatus.status === "RUNNING" ? "Retraining..." : "Retrain Model"}
          </button>
        </div>

        {/* Retraining Progress Banner */}
        {retrainStatus.status === "RUNNING" && (
          <div style={{ background: "#EFF6FF", border: "1px solid #BFDBFE", borderRadius: "12px", padding: "16px 20px", display: "flex", alignItems: "center", gap: "16px" }}>
            <div className="spinner" style={{
              width: "20px",
              height: "20px",
              border: "3px solid #3B82F6",
              borderTopColor: "transparent",
              borderRadius: "50%",
              animation: "spin 1s linear infinite"
            }} />
            <div style={{ color: "#1E40AF", fontSize: "14px", fontWeight: "600" }}>
              Training Job Progress: Fitting CatBoostClassifier using current investigator feedback...
            </div>
            <style>{`
              @keyframes spin {
                to { transform: rotate(360deg); }
              }
            `}</style>
          </div>
        )}

        {message && (
          <div style={{
            background: message.isError ? "#FEE2E2" : "#DCFCE7",
            border: `1px solid ${message.isError ? "#FCA5A5" : "#BBF7D0"}`,
            borderRadius: "10px",
            padding: "12px 16px",
            color: message.isError ? "#991B1B" : "#166534",
            fontSize: "14px",
            fontWeight: "600",
          }}>
            {message.text}
          </div>
        )}

        {/* Active Model Summary & Metrics Comparison */}
        {activeModel && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr", gap: "32px" }}>
            <div style={panelStyle}>
              <h2 style={panelTitleStyle}>Active Model Version</h2>
              <div style={{ display: "flex", flexDirection: "column", gap: "12px", marginTop: "16px" }}>
                <div>
                  <span style={labelStyle}>Version Name:</span>
                  <span style={{ fontSize: "16px", fontWeight: "700", color: "#111827" }}>{activeModel.version}</span>
                </div>
                <div>
                  <span style={labelStyle}>Trained At:</span>
                  <span style={valStyle}>{new Date(activeModel.trained_at).toLocaleString()}</span>
                </div>
                <div>
                  <span style={labelStyle}>Dataset Size:</span>
                  <span style={valStyle}>{activeModel.dataset_size} samples</span>
                </div>
              </div>
            </div>

            <div style={panelStyle}>
              <h2 style={panelTitleStyle}>Active Performance Metrics</h2>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: "16px", marginTop: "16px" }}>
                <div style={metricCardStyle}>
                  <div style={metricLabelStyle}>ROC-AUC</div>
                  <div style={metricValueStyle}>{activeModel.roc_auc.toFixed(4)}</div>
                </div>
                <div style={metricCardStyle}>
                  <div style={metricLabelStyle}>F1 Score</div>
                  <div style={metricValueStyle}>{activeModel.f1.toFixed(4)}</div>
                </div>
                <div style={metricCardStyle}>
                  <div style={metricLabelStyle}>Precision</div>
                  <div style={metricValueStyle}>{activeModel.precision.toFixed(4)}</div>
                </div>
                <div style={metricCardStyle}>
                  <div style={metricLabelStyle}>Recall</div>
                  <div style={metricValueStyle}>{activeModel.recall.toFixed(4)}</div>
                </div>
                <div style={metricCardStyle}>
                  <div style={metricLabelStyle}>Accuracy</div>
                  <div style={metricValueStyle}>{activeModel.accuracy.toFixed(4)}</div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* All Model Versions List */}
        <div style={panelStyle}>
          <h2 style={panelTitleStyle}>Model Version History</h2>
          {loading ? (
            <div style={{ padding: "40px", textAlign: "center", color: "#6B7280" }}>Loading models...</div>
          ) : models.length === 0 ? (
            <div style={{ padding: "40px", textAlign: "center", color: "#6B7280" }}>No custom model versions registered. Trigger a retrain to generate models.</div>
          ) : (
            <div style={{ overflowX: "auto", marginTop: "16px" }}>
              <table style={{ width: "100%", borderCollapse: "collapse" }}>
                <thead>
                  <tr style={{ borderBottom: "2px solid #E5E7EB" }}>
                    <th style={thStyle}>Status</th>
                    <th style={thStyle}>Version</th>
                    <th style={thStyle}>Trained Date</th>
                    <th style={thStyle}>Dataset Size</th>
                    <th style={thStyle}>ROC-AUC</th>
                    <th style={thStyle}>F1</th>
                    <th style={thStyle}>Precision</th>
                    <th style={thStyle}>Recall</th>
                    <th style={thStyle}>Accuracy</th>
                    <th style={{ ...thStyle, textAlign: "right" }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {models.map((m) => (
                    <tr key={m.version_id} style={{ borderBottom: "1px solid #F3F4F6" }}>
                      <td style={tdStyle}>
                        {m.is_active ? (
                          <span style={{ background: "#DCFCE7", color: "#15803D", padding: "4px 8px", borderRadius: "12px", fontSize: "12px", fontWeight: "700" }}>
                            Active
                          </span>
                        ) : (
                          <span style={{ background: "#F3F4F6", color: "#6B7280", padding: "4px 8px", borderRadius: "12px", fontSize: "12px", fontWeight: "600" }}>
                            Inactive
                          </span>
                        )}
                      </td>
                      <td style={{ ...tdStyle, fontWeight: "600" }}>{m.version}</td>
                      <td style={{ ...tdStyle, color: "#6B7280", fontSize: "13px" }}>{new Date(m.trained_at).toLocaleString()}</td>
                      <td style={tdStyle}>{m.dataset_size}</td>
                      <td style={tdStyle}>{m.roc_auc.toFixed(4)}</td>
                      <td style={tdStyle}>{m.f1.toFixed(4)}</td>
                      <td style={tdStyle}>{m.precision.toFixed(4)}</td>
                      <td style={tdStyle}>{m.recall.toFixed(4)}</td>
                      <td style={tdStyle}>{m.accuracy.toFixed(4)}</td>
                      <td style={{ ...tdStyle, textAlign: "right" }}>
                        <div style={{ display: "flex", gap: "8px", justifyContent: "flex-end" }}>
                          {!m.is_active && (
                            <>
                              <button
                                onClick={() => handleActivate(m.version)}
                                style={{
                                  padding: "6px 12px",
                                  background: "#2563EB",
                                  color: "#FFFFFF",
                                  border: "none",
                                  borderRadius: "6px",
                                  fontSize: "12px",
                                  fontWeight: "600",
                                  cursor: "pointer",
                                }}
                              >
                                Activate
                              </button>
                              <button
                                onClick={() => handleDelete(m.version)}
                                style={{
                                  padding: "6px 12px",
                                  background: "#DC2626",
                                  color: "#FFFFFF",
                                  border: "none",
                                  borderRadius: "6px",
                                  fontSize: "12px",
                                  fontWeight: "600",
                                  cursor: "pointer",
                                }}
                              >
                                Delete
                              </button>
                            </>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}

const panelStyle = {
  background: "#FFFFFF",
  borderRadius: "18px",
  padding: "24px",
  boxShadow: "0px 4px 14px rgba(0,0,0,0.06)",
  border: "1px solid #E5E7EB",
};

const panelTitleStyle = {
  margin: 0,
  color: "#111827",
  fontSize: "18px",
  fontWeight: "700",
};

const labelStyle = {
  display: "block",
  fontSize: "12px",
  color: "#6B7280",
  fontWeight: "600",
  textTransform: "uppercase" as const,
  marginBottom: "4px",
};

const valStyle = {
  fontSize: "15px",
  color: "#374151",
  fontWeight: "500",
};

const metricCardStyle = {
  background: "#F9FAFB",
  border: "1px solid #F3F4F6",
  borderRadius: "12px",
  padding: "16px",
  textAlign: "center" as const,
};

const metricLabelStyle = {
  fontSize: "11px",
  color: "#6B7280",
  fontWeight: "700",
  textTransform: "uppercase" as const,
  marginBottom: "6px",
};

const metricValueStyle = {
  fontSize: "20px",
  color: "#111827",
  fontWeight: "800",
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
  color: "#111827",
};
