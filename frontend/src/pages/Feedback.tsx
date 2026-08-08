import { useState, useEffect } from "react";
import axios from "axios";
import Layout from "../components/Layout";
import { submitFeedback, getFeedbackList, getFeedbackStats } from "../api/feedbackApi";
import type { FeedbackResponse } from "../api/feedbackApi";

export default function FeedbackPage() {
  const [transactionId, setTransactionId] = useState("");
  const [investigator, setInvestigator] = useState("admin");
  const [label, setLabel] = useState("FRAUD");
  const [notes, setNotes] = useState("");
  const [feedbackList, setFeedbackList] = useState<FeedbackResponse[]>([]);
  const [stats, setStats] = useState<{ total_feedback: number; by_label: Record<string, number> }>({
    total_feedback: 0,
    by_label: { FRAUD: 0, FALSE_POSITIVE: 0, FALSE_NEGATIVE: 0 },
  });
  
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState<{ text: string; isError: boolean } | null>(null);

  async function loadData() {
    try {
      const [list, statData] = await Promise.all([
        getFeedbackList(),
        getFeedbackStats(),
      ]);
      setFeedbackList(list);
      setStats(statData);
    } catch (err) {
      console.error("Failed to load feedback data:", err);
    }
  }

  useEffect(() => {
    setTimeout(() => {
      loadData();
    }, 0);
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!transactionId.trim()) return;

    setSubmitting(true);
    setMessage(null);
    try {
      await submitFeedback({
        transaction_id: transactionId.trim(),
        investigator,
        label,
        notes: notes.trim() || undefined,
      });
      setMessage({ text: "✓ Feedback submitted successfully!", isError: false });
      setTransactionId("");
      setNotes("");
      loadData();
    } catch (err) {
      const errMsg = axios.isAxiosError(err) && err.response?.data?.detail 
        ? err.response.data.detail 
        : "Failed to submit feedback.";
      setMessage({ text: `✗ ${errMsg}`, isError: true });
    } finally {
      setSubmitting(false);
    }
  }

  const labelColors: Record<string, string> = {
    FRAUD: "#DC2626",
    FALSE_POSITIVE: "#2563EB",
    FALSE_NEGATIVE: "#EA580C",
  };

  return (
    <Layout>
      <div style={{ padding: "40px", display: "flex", flexDirection: "column", gap: "32px", maxWidth: "1200px" }}>
        
        {/* Header */}
        <div>
          <h1 style={{ color: "#111827", fontSize: "36px", fontWeight: "700", margin: 0, marginBottom: "8px" }}>
            Investigator Feedback
          </h1>
          <p style={{ color: "#6B7280", margin: 0, fontSize: "15px" }}>
            Submit and review investigator labels to retrain the ML fraud detection models.
          </p>
        </div>

        {/* Analytics cards */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "20px" }}>
          <div style={cardStyle}>
            <div style={cardLabelStyle}>Total Feedback Labels</div>
            <div style={cardValueStyle}>{stats.total_feedback}</div>
          </div>
          <div style={{ ...cardStyle, borderLeft: `6px solid ${labelColors.FRAUD}` }}>
            <div style={cardLabelStyle}>Confirmed Fraud</div>
            <div style={{ ...cardValueStyle, color: labelColors.FRAUD }}>{stats.by_label.FRAUD}</div>
          </div>
          <div style={{ ...cardStyle, borderLeft: `6px solid ${labelColors.FALSE_POSITIVE}` }}>
            <div style={cardLabelStyle}>False Positives</div>
            <div style={{ ...cardValueStyle, color: labelColors.FALSE_POSITIVE }}>{stats.by_label.FALSE_POSITIVE}</div>
          </div>
          <div style={{ ...cardStyle, borderLeft: `6px solid ${labelColors.FALSE_NEGATIVE}` }}>
            <div style={cardLabelStyle}>False Negatives</div>
            <div style={{ ...cardValueStyle, color: labelColors.FALSE_NEGATIVE }}>{stats.by_label.FALSE_NEGATIVE}</div>
          </div>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr", gap: "32px", alignItems: "start" }}>
          
          {/* Submission Form */}
          <div style={{ background: "#FFFFFF", borderRadius: "18px", padding: "28px", boxShadow: "0px 4px 14px rgba(0,0,0,0.06)", border: "1px solid #E5E7EB" }}>
            <h2 style={{ margin: 0, marginBottom: "20px", color: "#111827", fontSize: "18px", fontWeight: "700" }}>
              Submit Label
            </h2>

            {message && (
              <div style={{
                background: message.isError ? "#FEE2E2" : "#DCFCE7",
                border: `1px solid ${message.isError ? "#FCA5A5" : "#BBF7D0"}`,
                borderRadius: "10px",
                padding: "10px 14px",
                marginBottom: "20px",
                color: message.isError ? "#991B1B" : "#166534",
                fontSize: "14px",
                fontWeight: "600",
              }}>
                {message.text}
              </div>
            )}

            <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
              <div>
                <label style={labelStyle}>Transaction ID</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. TXN_001"
                  value={transactionId}
                  onChange={(e) => setTransactionId(e.target.value)}
                  style={inputStyle}
                />
              </div>

              <div>
                <label style={labelStyle}>Investigator</label>
                <input
                  type="text"
                  required
                  value={investigator}
                  onChange={(e) => setInvestigator(e.target.value)}
                  style={inputStyle}
                />
              </div>

              <div>
                <label style={labelStyle}>Label Assignment</label>
                <select
                  value={label}
                  onChange={(e) => setLabel(e.target.value)}
                  style={inputStyle}
                >
                  <option value="FRAUD">FRAUD</option>
                  <option value="FALSE_POSITIVE">FALSE POSITIVE</option>
                  <option value="FALSE_NEGATIVE">FALSE NEGATIVE</option>
                </select>
              </div>

              <div>
                <label style={labelStyle}>Notes</label>
                <textarea
                  rows={4}
                  placeholder="Enter supporting details..."
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  style={{ ...inputStyle, fontFamily: "inherit", resize: "vertical" }}
                />
              </div>

              <button
                type="submit"
                disabled={submitting}
                style={{
                  padding: "12px",
                  background: "#2563EB",
                  color: "#FFFFFF",
                  border: "none",
                  borderRadius: "10px",
                  fontWeight: "600",
                  fontSize: "15px",
                  cursor: "pointer",
                  transition: "background 0.2s ease",
                  opacity: submitting ? 0.7 : 1,
                }}
              >
                {submitting ? "Submitting..." : "Submit Label"}
              </button>
            </form>
          </div>

          {/* Feedback History List */}
          <div style={{ background: "#FFFFFF", borderRadius: "18px", padding: "28px", boxShadow: "0px 4px 14px rgba(0,0,0,0.06)", border: "1px solid #E5E7EB" }}>
            <h2 style={{ margin: 0, marginBottom: "20px", color: "#111827", fontSize: "18px", fontWeight: "700" }}>
              Feedback History
            </h2>

            {feedbackList.length === 0 ? (
              <div style={{ padding: "40px", textAlign: "center", color: "#6B7280" }}>
                No feedback labels submitted yet.
              </div>
            ) : (
              <div style={{ overflowX: "auto" }}>
                <table style={{ width: "100%", borderCollapse: "collapse" }}>
                  <thead>
                    <tr style={{ borderBottom: "2px solid #E5E7EB" }}>
                      <th style={thStyle}>Transaction ID</th>
                      <th style={thStyle}>Label</th>
                      <th style={thStyle}>Investigator</th>
                      <th style={thStyle}>Date</th>
                      <th style={thStyle}>Notes</th>
                    </tr>
                  </thead>
                  <tbody>
                    {feedbackList.map((item) => (
                      <tr key={item.feedback_id} style={{ borderBottom: "1px solid #F3F4F6" }}>
                        <td style={{ ...tdStyle, fontFamily: "monospace", fontWeight: "600" }}>{item.transaction_id}</td>
                        <td style={tdStyle}>
                          <span style={{
                            background: labelColors[item.label] + "18",
                            color: labelColors[item.label],
                            padding: "4px 10px",
                            borderRadius: "20px",
                            fontSize: "12px",
                            fontWeight: "700",
                          }}>
                            {item.label}
                          </span>
                        </td>
                        <td style={tdStyle}>{item.investigator}</td>
                        <td style={{ ...tdStyle, color: "#6B7280", fontSize: "12px" }}>
                          {new Date(item.created_at).toLocaleDateString()}
                        </td>
                        <td style={{ ...tdStyle, color: "#6B7280", maxWidth: "200px", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                          {item.notes || "—"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </div>
    </Layout>
  );
}

const cardStyle = {
  background: "#FFFFFF",
  borderRadius: "16px",
  padding: "20px",
  boxShadow: "0px 4px 12px rgba(0,0,0,0.06)",
  border: "1px solid #E5E7EB",
};

const cardLabelStyle = {
  color: "#6B7280",
  fontSize: "12px",
  fontWeight: "600",
  textTransform: "uppercase" as const,
  marginBottom: "8px",
};

const cardValueStyle = {
  color: "#111827",
  fontSize: "28px",
  fontWeight: "700",
};

const labelStyle = {
  display: "block",
  fontSize: "13px",
  fontWeight: "600",
  color: "#374151",
  marginBottom: "6px",
};

const inputStyle = {
  width: "100%",
  padding: "10px 12px",
  borderRadius: "8px",
  border: "1px solid #D1D5DB",
  fontSize: "14px",
  outline: "none",
  boxSizing: "border-box" as const,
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
