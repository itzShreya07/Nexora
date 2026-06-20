import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import Layout from "../components/Layout";

import { getCases } from "../api/caseApi";

import type { Case } from "../types/case";

export default function Cases() {
  const [cases, setCases] =
    useState<Case[]>([]);

  const [loading, setLoading] =
    useState(true);

  const navigate = useNavigate();

  useEffect(() => {
    async function fetchCases() {
      try {
        const data = await getCases();

        setCases(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    fetchCases();
  }, []);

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
          Cases
        </h1>

        <p
          style={{
            color: "#6B7280",
            marginBottom: "30px",
          }}
        >
          Investigate high-risk transactions.
        </p>

        {loading ? (
          <h3>Loading...</h3>
        ) : (
          <div
            style={{
              background: "#FFFFFF",
              borderRadius: "16px",
              overflow: "hidden",
              boxShadow:
                "0px 4px 12px rgba(0,0,0,0.08)",
            }}
          >
            <table
              style={{
                width: "100%",
                borderCollapse: "collapse",
              }}
            >
              <thead>
                <tr
                  style={{
                    background: "#F9FAFB",
                  }}
                >
                  <th style={thStyle}>
                    Case ID
                  </th>

                  <th style={thStyle}>
                    Transaction
                  </th>

                  <th style={thStyle}>
                    Priority
                  </th>

                  <th style={thStyle}>
                    Status
                  </th>

                  <th style={thStyle}>
                    Assigned To
                  </th>

                  <th style={thStyle}>
                    Created At
                  </th>
                </tr>
              </thead>

              <tbody>
                {cases.map((item) => (
                  <tr
                    key={item.case_id}
                    onClick={() =>
                      navigate(
                        `/cases/${item.case_id}`
                      )
                    }
                    style={{
                      cursor: "pointer",
                    }}
                  >
                    <td style={tdStyle}>
                      {item.case_id.slice(
                        0,
                        8
                      )}
                      ...
                    </td>

                    <td style={tdStyle}>
                      {
                        item.transaction_id
                      }
                    </td>

                    <td style={tdStyle}>
                      <span
                        style={{
                          padding:
                            "6px 12px",
                          borderRadius:
                            "999px",
                          fontWeight:
                            "600",
                          color:
                            "#FFFFFF",
                          backgroundColor:
                            item.priority ===
                            "CRITICAL"
                              ? "#DC2626"
                              : item.priority ===
                                "HIGH"
                              ? "#EA580C"
                              : item.priority ===
                                "MEDIUM"
                              ? "#CA8A04"
                              : "#16A34A",
                        }}
                      >
                        {item.priority}
                      </span>
                    </td>

                    <td style={tdStyle}>
                      <span
                        style={{
                          padding:
                            "6px 12px",
                          borderRadius:
                            "999px",
                          fontWeight:
                            "600",
                          color:
                            "#FFFFFF",
                          backgroundColor:
                            item.status ===
                            "OPEN"
                              ? "#2563EB"
                              : "#6B7280",
                        }}
                      >
                        {item.status}
                      </span>
                    </td>

                    <td style={tdStyle}>
                      {item.assigned_to ??
                        "-"}
                    </td>

                    <td style={tdStyle}>
                      {new Date(
                        item.created_at
                      ).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </Layout>
  );
}

const thStyle = {
  padding: "16px",
  textAlign: "left" as const,
  borderBottom:
    "1px solid #E5E7EB",
};

const tdStyle = {
  padding: "16px",
  borderBottom:
    "1px solid #F3F4F6",
};