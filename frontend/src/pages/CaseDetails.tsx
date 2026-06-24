import { useEffect, useState } from "react";
import {
  useParams,
  Link,
  useNavigate,
} from "react-router-dom";
import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import InvestigationLogCard from "../components/InvestigationLogCard";
import {
  getCaseById,
  updateCase,
} from "../api/caseApi";
import { getInvestigationLogs } from "../api/investigationLogApi";
import type { Case } from "../types/case";
import type { InvestigationLog } from "../types/investigationLog";

export default function CaseDetails() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [caseData, setCaseData] =
    useState<Case | null>(null);

  const [logs, setLogs] = useState<
    InvestigationLog[]
  >([]);

  const [loading, setLoading] =
    useState(true);

  const [isModalOpen, setIsModalOpen] =
    useState(false);

  const [selectedAction, setSelectedAction] =
    useState("");

  const [isSubmitting, setIsSubmitting] =
    useState(false);

  const [formData, setFormData] = useState({
    assigned_to: "",
    comments: "",
    notes: "",
  });

  const allowedActions: Record<
    string,
    string[]
  > = {
    OPEN: [
      "ASSIGNED",
      "UNDER_REVIEW",
    ],
    ASSIGNED: [
      "UNDER_REVIEW",
    ],
    UNDER_REVIEW: [
      "ESCALATED",
      "RESOLVED",
      "FALSE_POSITIVE",
    ],
    ESCALATED: [
      "ASSIGNED",
      "RESOLVED",
    ],
    RESOLVED: [
      "ASSIGNED",
    ],
    FALSE_POSITIVE: [
      "ASSIGNED",
    ],
  };

  useEffect(() => {
    async function fetchData() {
      if (!id) return;

      try {
        const caseResult =
          await getCaseById(id);
        setCaseData(caseResult);

        const logResult =
          await getInvestigationLogs(id);
        setLogs(logResult);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    fetchData();
  }, [id]);

  function openActionModal(
    action: string
  ) {
    setSelectedAction(action);

    setFormData({
      assigned_to:
        caseData?.assigned_to ?? "",
      comments: "",
      notes: "",
    });

    setIsModalOpen(true);
  }

  function closeModal() {
    if (isSubmitting) return;

    setIsModalOpen(false);
    setSelectedAction("");
    setFormData({
      assigned_to: "",
      comments: "",
      notes: "",
    });
  }

  const requiresInvestigator =
    selectedAction === "ASSIGNED";

  const requiresComments =
    selectedAction === "ASSIGNED" ||
    selectedAction === "UNDER_REVIEW" ||
    selectedAction === "ESCALATED" ||
    selectedAction === "RESOLVED" ||
    selectedAction === "FALSE_POSITIVE";

  const requiresNotes =
    selectedAction === "RESOLVED" ||
    selectedAction === "FALSE_POSITIVE";

  const formattedActionTitle =
    selectedAction
      .replaceAll("_", " ")
      .toLowerCase()
      .replace(/\b\w/g, (char) =>
        char.toUpperCase()
      );

  function getActionColor(
    action: string
  ) {
    if (action === "ESCALATED")
      return "#DC2626";
    if (action === "RESOLVED")
      return "#16A34A";
    if (action === "FALSE_POSITIVE")
      return "#6B7280";
    if (action === "ASSIGNED")
      return "#7C3AED";
    if (action === "UNDER_REVIEW")
      return "#0891B2";

    return "#2563EB";
  }

  function getModalDescription() {
    switch (selectedAction) {
      case "ASSIGNED":
        return "Assign this case to an investigator and add a short update.";
      case "UNDER_REVIEW":
        return "Add investigation comments before moving the case under review.";
      case "ESCALATED":
        return "Explain why this case needs escalation.";
      case "RESOLVED":
        return "Add final resolution comments and closing notes.";
      case "FALSE_POSITIVE":
        return "Explain why this case is being marked as false positive.";
      default:
        return "Update the case workflow details.";
    }
  }

  async function submitCaseAction() {
    if (!caseData || !selectedAction) return;

    if (
      requiresInvestigator &&
      !formData.assigned_to.trim()
    ) {
      alert("Investigator name is required");
      return;
    }

    if (
      requiresComments &&
      !formData.comments.trim()
    ) {
      alert("Comments are required");
      return;
    }

    if (
      requiresNotes &&
      !formData.notes.trim()
    ) {
      alert("Notes are required");
      return;
    }

    try {
      setIsSubmitting(true);

      await updateCase(caseData.case_id, {
        status: selectedAction,
        assigned_to:
          requiresInvestigator
            ? formData.assigned_to.trim()
            : caseData.assigned_to ||
              "INVESTIGATOR_1",
        comments: requiresNotes
          ? `${formData.comments.trim()} | ${formData.notes.trim()}`
          : formData.comments.trim(),
      });

      const updatedCase =
        await getCaseById(
          caseData.case_id
        );

      const updatedLogs =
        await getInvestigationLogs(
          caseData.case_id
        );

      setCaseData(updatedCase);
      setLogs(updatedLogs);

      closeModal();

      alert(
        `Case updated to ${formattedActionTitle}`
      );
    } catch (error: any) {
      console.error(error);

      alert(
        error?.response?.data?.detail ||
          "Failed to update case"
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  if (loading) {
    return (
      <Layout>
        <div style={{ padding: "40px" }}>
          <h2>Loading Case...</h2>
        </div>
      </Layout>
    );
  }

  if (!caseData) {
    return (
      <Layout>
        <div style={{ padding: "40px" }}>
          <h2>Case Not Found</h2>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div style={{ padding: "40px" }}>
        <button
          onClick={() => navigate(-1)}
          style={backButtonStyle}
        >
          ← Back
        </button>

        <h1 style={pageTitleStyle}>
          Case Details
        </h1>

        <div style={cardStyle}>
          <DetailRow
            label="Case ID"
            value={caseData.case_id}
          />

          <div style={detailSectionStyle}>
            <div style={detailLabelStyle}>
              Transaction ID
            </div>

            <Link
              to={`/transactions/${caseData.transaction_id}`}
              style={transactionLinkStyle}
            >
              {caseData.transaction_id}
            </Link>
          </div>

          <div style={detailSectionStyle}>
            <div style={detailLabelStyle}>
              Priority
            </div>

            <StatusBadge
              value={caseData.priority}
            />
          </div>

          <div style={detailSectionStyle}>
            <div style={detailLabelStyle}>
              Status
            </div>

            <StatusBadge
              value={caseData.status}
            />
          </div>

          <DetailRow
            label="Assigned To"
            value={
              caseData.assigned_to ?? "-"
            }
          />

          <DetailRow
            label="Created At"
            value={new Date(
              caseData.created_at
            ).toLocaleString()}
          />

          <div style={actionsWrapperStyle}>
            {allowedActions[
              caseData.status
            ]?.map((action) => (
              <button
                key={action}
                style={{
                  ...actionButton,
                  background:
                    getActionColor(action),
                }}
                onClick={() =>
                  openActionModal(action)
                }
              >
                {action.replaceAll(
                  "_",
                  " "
                )}
              </button>
            ))}
          </div>
        </div>

        <div style={{ marginTop: "30px" }}>
          <h2 style={sectionTitleStyle}>
            Investigation Logs
          </h2>

          {logs.length === 0 ? (
            <div style={emptyLogsCardStyle}>
              <div
                style={{
                  fontSize: "24px",
                  marginBottom: "10px",
                }}
              >
                📋
              </div>
              <div
                style={{
                  fontSize: "20px",
                  fontWeight: "700",
                  color: "#111827",
                  marginBottom: "8px",
                }}
              >
                No Investigation Activity
              </div>
              <div
                style={{
                  color: "#6B7280",
                  fontSize: "15px",
                }}
              >
                Actions performed on this case
                will appear here.
              </div>
            </div>
          ) : (
            logs.map((log) => (
              <InvestigationLogCard
                key={log.log_id}
                log={log}
              />
            ))
          )}
        </div>
      </div>

      {isModalOpen && (
        <div style={overlayStyle}>
          <div style={modalStyle}>
            <div
              style={{
                display: "flex",
                flexDirection: "column",
                gap: "8px",
              }}
            >
              <div
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  justifyContent: "center",
                  alignSelf: "flex-start",
                  padding: "8px 14px",
                  borderRadius: "999px",
                  background:
                    getActionColor(
                      selectedAction
                    ),
                  color: "#FFFFFF",
                  fontWeight: "700",
                  fontSize: "13px",
                  letterSpacing: "0.4px",
                }}
              >
                {selectedAction.replaceAll(
                  "_",
                  " "
                )}
              </div>

              <h2
                style={{
                  margin: 0,
                  color: "#111827",
                  fontSize: "28px",
                  fontWeight: "700",
                }}
              >
                {formattedActionTitle} Case
              </h2>

              <p
                style={{
                  margin: 0,
                  color: "#6B7280",
                  fontSize: "15px",
                  lineHeight: "1.6",
                }}
              >
                {getModalDescription()}
              </p>
            </div>

            {requiresInvestigator && (
              <div style={fieldWrapperStyle}>
                <label style={labelStyle}>
                  Investigator Name *
                </label>
                <input
                  value={formData.assigned_to}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      assigned_to:
                        e.target.value,
                    })
                  }
                  style={inputStyle}
                  placeholder="Enter investigator name"
                />
              </div>
            )}

            {requiresComments && (
              <div style={fieldWrapperStyle}>
                <label style={labelStyle}>
                  Comments *
                </label>
                <textarea
                  value={formData.comments}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      comments:
                        e.target.value,
                    })
                  }
                  style={textareaStyle}
                  placeholder={
                    selectedAction ===
                    "ASSIGNED"
                      ? "Why is this case being assigned?"
                      : selectedAction ===
                        "UNDER_REVIEW"
                      ? "What did you review?"
                      : selectedAction ===
                        "ESCALATED"
                      ? "Why should this case be escalated?"
                      : selectedAction ===
                        "RESOLVED"
                      ? "How was the case resolved?"
                      : "Why is this case a false positive?"
                  }
                />
              </div>
            )}

            {requiresNotes && (
              <div style={fieldWrapperStyle}>
                <label style={labelStyle}>
                  Notes *
                </label>
                <textarea
                  value={formData.notes}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      notes:
                        e.target.value,
                    })
                  }
                  style={textareaStyle}
                  placeholder={
                    selectedAction ===
                    "RESOLVED"
                      ? "Enter final resolution notes"
                      : "Enter false positive reasoning / notes"
                  }
                />
              </div>
            )}

            <div style={modalFooterStyle}>
              <button
                onClick={closeModal}
                style={{
                  ...cancelButton,
                  opacity: isSubmitting
                    ? 0.7
                    : 1,
                  cursor: isSubmitting
                    ? "not-allowed"
                    : "pointer",
                }}
                disabled={isSubmitting}
              >
                Cancel
              </button>

              <button
                onClick={submitCaseAction}
                style={{
                  ...submitButton,
                  background:
                    getActionColor(
                      selectedAction
                    ),
                  opacity: isSubmitting
                    ? 0.7
                    : 1,
                  cursor: isSubmitting
                    ? "not-allowed"
                    : "pointer",
                }}
                disabled={isSubmitting}
              >
                {isSubmitting
                  ? "Saving..."
                  : `Submit ${formattedActionTitle}`}
              </button>
            </div>
          </div>
        </div>
      )}
    </Layout>
  );
}

function DetailRow({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div style={detailSectionStyle}>
      <div style={detailLabelStyle}>
        {label}
      </div>

      <div style={detailValueStyle}>
        {value}
      </div>
    </div>
  );
}

const backButtonStyle = {
  display: "flex",
  alignItems: "center",
  gap: "8px",
  marginBottom: "24px",
  padding: "12px 20px",
  background: "#FFFFFF",
  color: "#111827",
  border: "1px solid #E5E7EB",
  borderRadius: "12px",
  cursor: "pointer",
  fontWeight: "600",
  fontSize: "15px",
  boxShadow:
    "0px 4px 12px rgba(0,0,0,0.08)",
};

const pageTitleStyle = {
  color: "#111827",
  fontSize: "36px",
  fontWeight: "700",
  marginBottom: "30px",
};

const cardStyle = {
  background: "#FFFFFF",
  borderRadius: "16px",
  padding: "24px",
  boxShadow:
    "0px 4px 12px rgba(0,0,0,0.08)",
  marginBottom: "30px",
};

const detailSectionStyle = {
  padding: "16px 0",
  borderBottom: "1px solid #E5E7EB",
};

const detailLabelStyle = {
  color: "#6B7280",
  fontSize: "14px",
  marginBottom: "6px",
};

const detailValueStyle = {
  fontSize: "18px",
  fontWeight: "600",
  color: "#111827",
};

const transactionLinkStyle = {
  color: "#2563EB",
  fontWeight: "600",
  textDecoration: "none",
};

const actionsWrapperStyle = {
  marginTop: "24px",
  display: "flex",
  gap: "12px",
  flexWrap: "wrap" as const,
};

const sectionTitleStyle = {
  color: "#111827",
  fontSize: "28px",
  fontWeight: "700",
  marginBottom: "20px",
};

const emptyLogsCardStyle = {
  background: "#FFFFFF",
  padding: "32px",
  borderRadius: "16px",
  boxShadow:
    "0px 4px 12px rgba(0,0,0,0.08)",
  textAlign: "center" as const,
};

const actionButton = {
  color: "#FFFFFF",
  border: "none",
  padding: "12px 18px",
  borderRadius: "10px",
  cursor: "pointer",
  fontWeight: "600",
  boxShadow:
    "0px 4px 10px rgba(0,0,0,0.08)",
};

const overlayStyle = {
  position: "fixed" as const,
  top: 0,
  left: 0,
  right: 0,
  bottom: 0,
  background: "rgba(15,23,42,0.45)",
  backdropFilter: "blur(4px)",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  zIndex: 1000,
  padding: "20px",
};

const modalStyle = {
  background: "#FFFFFF",
  width: "580px",
  maxWidth: "100%",
  borderRadius: "22px",
  padding: "28px",
  boxShadow:
    "0px 20px 50px rgba(0,0,0,0.18)",
  display: "flex",
  flexDirection: "column" as const,
  gap: "18px",
};

const fieldWrapperStyle = {
  display: "flex",
  flexDirection: "column" as const,
  gap: "8px",
};

const labelStyle = {
  color: "#374151",
  fontSize: "14px",
  fontWeight: "600",
};

const inputStyle = {
  width: "100%",
  padding: "12px 14px",
  borderRadius: "12px",
  border: "1px solid #D1D5DB",
  fontSize: "14px",
  outline: "none",
  boxSizing: "border-box" as const,
  background: "#FFFFFF",
  color: "#111827",
};

const textareaStyle = {
  width: "100%",
  minHeight: "110px",
  padding: "12px 14px",
  borderRadius: "12px",
  border: "1px solid #D1D5DB",
  fontSize: "14px",
  outline: "none",
  resize: "vertical" as const,
  boxSizing: "border-box" as const,
  background: "#FFFFFF",
  color: "#111827",
};

const modalFooterStyle = {
  display: "flex",
  justifyContent: "flex-end",
  gap: "12px",
  marginTop: "8px",
};

const cancelButton = {
  background: "#F3F4F6",
  color: "#111827",
  border: "none",
  padding: "12px 18px",
  borderRadius: "10px",
  cursor: "pointer",
  fontWeight: "600",
};

const submitButton = {
  color: "#FFFFFF",
  border: "none",
  padding: "12px 18px",
  borderRadius: "10px",
  cursor: "pointer",
  fontWeight: "600",
  boxShadow:
    "0px 4px 10px rgba(0,0,0,0.08)",
};