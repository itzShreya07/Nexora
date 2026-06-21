import { useEffect, useState } from "react";
import {
  useParams,
  Link,
  useNavigate,
} from "react-router-dom";

import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";

import { getCaseById } from "../api/caseApi";

import type { Case } from "../types/case";

export default function CaseDetails() {
  const { id } = useParams();

  const navigate = useNavigate();

  const [caseData, setCaseData] =
    useState<Case | null>(null);

  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    async function fetchCase() {
      if (!id) return;

      try {
        const data =
          await getCaseById(id);

        setCaseData(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    fetchCase();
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

  return (
    <Layout>
      <div style={{ padding: "40px" }}>
        <button
          onClick={() => navigate(-1)}
          style={{
            marginBottom: "20px",
            padding: "8px 16px",
            cursor: "pointer",
            border: "none",
            borderRadius: "8px",
            background: "#E5E7EB",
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