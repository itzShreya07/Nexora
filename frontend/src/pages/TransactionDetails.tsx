import { useEffect, useState } from "react";
import {
  useParams,
  useNavigate,
} from "react-router-dom";

import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import ExplanationCard from "../components/ExplanationCard";

import { getTransactionById } from "../api/transactionApi";
import { getRiskScore } from "../api/riskScoreApi";
import { getExplanation } from "../api/explanationApi";

import type { Transaction } from "../types/transaction";
import type { RiskScore } from "../types/riskScore";
import type { Explanation } from "../types/explanation";

export default function TransactionDetails() {
  const { id } = useParams();

  const navigate = useNavigate();

  const [transaction, setTransaction] =
    useState<Transaction | null>(null);

  const [riskScore, setRiskScore] =
    useState<RiskScore | null>(null);

  const [explanation, setExplanation] =
    useState<Explanation | null>(null);

  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    async function fetchData() {
      if (!id) return;

      try {
        const transactionData =
          await getTransactionById(id);

        setTransaction(transactionData);

        const riskData =
          await getRiskScore(id);

        if (
          riskData &&
          typeof riskData.risk_score ===
            "number"
        ) {
          setRiskScore(riskData);
        }

        try {
          const explanationData =
            await getExplanation(id);

          setExplanation(
            explanationData
          );
        } catch (error) {
          console.error(
            "Explanation Error:",
            error
          );
        }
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
          <h2>
            Loading Transaction...
          </h2>
        </div>
      </Layout>
    );
  }

  if (!transaction) {
    return (
      <Layout>
        <div style={{ padding: "40px" }}>
          <h2>
            Transaction Not Found
          </h2>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div
        style={{
          padding: "40px",
        }}
      >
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
            marginBottom: "8px",
          }}
        >
          Transaction Details
        </h1>

        <p
          style={{
            color: "#6B7280",
            marginBottom: "30px",
          }}
        >
          Detailed transaction information.
        </p>

        <div
          style={{
            background: "#FFFFFF",
            borderRadius: "16px",
            padding: "24px",
            marginBottom: "24px",
            boxShadow:
              "0px 4px 12px rgba(0,0,0,0.08)",
          }}
        >
          <h2
            style={{
              marginTop: 0,
              marginBottom: "20px",
            }}
          >
            Transaction Information
          </h2>

          <DetailRow
            label="Transaction ID"
            value={
              transaction.transaction_id
            }
          />

          <DetailRow
            label="Customer ID"
            value={
              transaction.customer_id
            }
          />

          <DetailRow
            label="Account ID"
            value={
              transaction.account_id
            }
          />

          <DetailRow
            label="Amount"
            value={`₹${transaction.amount.toLocaleString()}`}
          />

          <DetailRow
            label="Transaction Type"
            value={
              transaction.transaction_type
            }
          />

          <DetailRow
            label="Status"
            value={transaction.status}
          />
        </div>

        <div
          style={{
            background: "#FFFFFF",
            borderRadius: "16px",
            padding: "24px",
            marginBottom: "24px",
            boxShadow:
              "0px 4px 12px rgba(0,0,0,0.08)",
          }}
        >
          <h2
            style={{
              marginTop: 0,
              marginBottom: "20px",
            }}
          >
            Risk Assessment
          </h2>

          {riskScore ? (
            <>
              <DetailRow
                label="Risk Score"
                value={riskScore.risk_score.toFixed(
                  2
                )}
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
                  Risk Level
                </div>

                <StatusBadge
                  value={
                    riskScore.risk_level
                  }
                />
              </div>

              <DetailRow
                label="Flagged"
                value={
                  riskScore.is_flagged
                    ? "YES"
                    : "NO"
                }
              />
            </>
          ) : (
            <p>
              No risk assessment found.
            </p>
          )}
        </div>
        {/* Related Case */}
        <div
        style={{
          background: "#FFFFFF",
          borderRadius: "16px",
          padding: "24px",
          marginBottom: "24px",
          boxShadow:
            "0px 4px 12px rgba(0,0,0,0.08)",
        }}
        >
        <h2
          style={{
            marginTop: 0,
            marginBottom: "20px",
          }}
        >
          Related Case
        </h2>

        {transaction.related_case ? (
          <>
            <DetailRow
              label="Case ID"
              value={transaction.related_case.case_id}
            />

            <DetailRow
              label="Priority"
              value={transaction.related_case.priority}
            />

            <div
              style={{
                padding: "16px 0",
                borderBottom: "1px solid #E5E7EB",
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
                value={transaction.related_case.status}
              />
            </div>
          </>
        ) : (
          <p>No related case found.</p>
        )}
      </div>

      {/* Related Alert */}
      <div
        style={{
          background: "#FFFFFF",
          borderRadius: "16px",
          padding: "24px",
          marginBottom: "24px",
          boxShadow:
            "0px 4px 12px rgba(0,0,0,0.08)",
        }}
      >
        <h2
          style={{
            marginTop: 0,
            marginBottom: "20px",
          }}
        >
          Related Alert
        </h2>

        {transaction.related_alert ? (
          <>
            <DetailRow
              label="Alert ID"
              value={transaction.related_alert.alert_id}
            />

            <DetailRow
              label="Risk Level"
              value={transaction.related_alert.risk_level}
            />

            <div
              style={{
                padding: "16px 0",
                borderBottom: "1px solid #E5E7EB",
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
                value={transaction.related_alert.status}
              />
            </div>
          </>
        ) : (
          <p>No related alert found.</p>
        )}
      </div>

      {explanation &&
        explanation.top_factors &&
        explanation.top_factors.length > 0 && (
          <ExplanationCard
            factors={explanation.top_factors}
          />
      )}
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