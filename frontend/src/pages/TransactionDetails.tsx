import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import Layout from "../components/Layout";

import { getTransactionById } from "../api/transactionApi";
import { getRiskScore } from "../api/riskScoreApi";

import type { Transaction } from "../types/transaction";
import type { RiskScore } from "../types/riskScore";

export default function TransactionDetails() {
  const { id } = useParams();

  const [transaction, setTransaction] =
    useState<Transaction | null>(null);

  const [riskScore, setRiskScore] =
    useState<RiskScore | null>(null);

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
        } else {
          setRiskScore(null);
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
        <div
          style={{
            padding: "40px",
          }}
        >
          <h2>Loading Transaction...</h2>
        </div>
      </Layout>
    );
  }

  if (!transaction) {
    return (
      <Layout>
        <div
          style={{
            padding: "40px",
          }}
        >
          <h2>Transaction Not Found</h2>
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
            value={transaction.transaction_id}
          />

          <DetailRow
            label="Customer ID"
            value={transaction.customer_id}
          />

          <DetailRow
            label="Account ID"
            value={transaction.account_id}
          />

          <DetailRow
            label="Amount"
            value={`₹${transaction.amount.toLocaleString()}`}
          />

          <DetailRow
            label="Transaction Type"
            value={transaction.transaction_type}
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

                <span
                  style={{
                    padding: "6px 12px",
                    borderRadius: "999px",
                    fontWeight: "600",
                    color: "#FFFFFF",
                    backgroundColor:
                      riskScore.risk_level ===
                      "CRITICAL"
                        ? "#DC2626"
                        : riskScore.risk_level ===
                          "HIGH"
                        ? "#EA580C"
                        : riskScore.risk_level ===
                          "MEDIUM"
                        ? "#CA8A04"
                        : "#16A34A",
                  }}
                >
                  {riskScore.risk_level}
                </span>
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
            <p
              style={{
                color: "#6B7280",
                margin: 0,
              }}
            >
              No risk assessment found for
              this transaction.
            </p>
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