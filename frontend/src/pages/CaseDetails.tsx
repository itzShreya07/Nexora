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
    async function handleCaseAction(
    status: string
  ) {
    if (!caseData) return;

    try {
      await updateCase(
        caseData.case_id,
        {
          status,
          assigned_to:
            caseData.assigned_to ??
            "INVESTIGATOR_1",
          comments: `Case moved to ${status}`,
        }
      );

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

      alert(
        `Case updated to ${status}`
      );
    }catch (error: any) {
    console.error(error);

    alert(
      error?.response?.data?.detail ||
      "Failed to update case"
    );
  }
  }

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
console.log(
  "STATUS =",
  caseData.status
);
  

  return (
    <Layout>
      <div style={{ padding: "40px" }}>
        <button
          onClick={() => navigate(-1)}
          style={{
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
          }}
        >
          ← Back
        </button>

        <h1
          style={{
            color: "#111827",
            fontSize: "36px",
            fontWeight: "700",
            marginBottom: "30px",
          }}
        >
          Case Details
        </h1>

        <div
          style={{
            background: "#FFFFFF",
            borderRadius: "16px",
            padding: "24px",
            boxShadow:
              "0px 4px 12px rgba(0,0,0,0.08)",
            marginBottom: "30px",
          }}
        >
          <DetailRow
            label="Case ID"
            value={caseData.case_id}
          />

          <div
            style={{
              padding: "16px 0",
              borderBottom:
                "1px solid #E5E7EB",
            }}
          >
            <div
              style={{
                color: "#6B7280",
                fontSize: "14px",
                marginBottom: "6px",
              }}
            >
              Transaction ID
            </div>

            <Link
              to={`/transactions/${caseData.transaction_id}`}
              style={{
                color: "#2563EB",
                fontWeight: "600",
                textDecoration: "none",
              }}
            >
              {caseData.transaction_id}
            </Link>
          </div>

          <div
            style={{
              padding: "16px 0",
              borderBottom:
                "1px solid #E5E7EB",
            }}
          >
            <div
              style={{
                color: "#6B7280",
                fontSize: "14px",
                marginBottom: "6px",
              }}
            >
              Priority
            </div>

            <StatusBadge
              value={caseData.priority}
            />
          </div>

          <div
            style={{
              padding: "16px 0",
              borderBottom:
                "1px solid #E5E7EB",
            }}
          >
            <div
              style={{
                color: "#6B7280",
                fontSize: "14px",
                marginBottom: "6px",
              }}
            >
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
          <div
          style={{
            marginTop: "24px",
            display: "flex",
            gap: "12px",
            flexWrap: "wrap",
          }}
        >
          {allowedActions[
            caseData.status
          ]?.map((action) => (
            <button
              key={action}
              style={{
                ...actionButton,
                background:
                  action === "ESCALATED"
                    ? "#DC2626"
                    : action === "RESOLVED"
                    ? "#16A34A"
                    : action ===
                      "FALSE_POSITIVE"
                    ? "#6B7280"
                    : "#2563EB",
              }}
              onClick={() =>
                handleCaseAction(action)
              }
            >
              {action.replaceAll("_", " ")}
            </button>
          ))}
        </div>
        </div>

        <div
          style={{
            marginTop: "30px",
          }}
        >
          <h2
            style={{
              color: "#111827",
              fontSize: "28px",
              fontWeight: "700",
              marginBottom: "20px",
            }}
          >
            Investigation Logs
          </h2>

          {logs.length === 0 ? (
            <div
              style={{
                background: "#FFFFFF",
                padding: "24px",
                borderRadius: "16px",
                boxShadow:
                  "0px 4px 12px rgba(0,0,0,0.08)",
              }}
            >
              No investigation logs found.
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
    <div
      style={{
        padding: "16px 0",
        borderBottom:
          "1px solid #E5E7EB",
      }}
    >
      <div
        style={{
          color: "#6B7280",
          fontSize: "14px",
          marginBottom: "6px",
        }}
      >
        {label}
      </div>

      <div
        style={{
          fontSize: "18px",
          fontWeight: "600",
          color: "#111827",
        }}
      >
        {value}
      </div>
    </div>
  );
}
const actionButton = {
  background: "#2563EB",
  color: "#FFFFFF",
  border: "none",
  padding: "12px 18px",
  borderRadius: "10px",
  cursor: "pointer",
  fontWeight: "600",
  boxShadow:
    "0px 4px 10px rgba(0,0,0,0.08)",
};