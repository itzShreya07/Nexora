import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import Layout from "../components/Layout";

import { getAlerts } from "../api/alertApi";

import type { Alert } from "../types/alert";

export default function Alerts() {
  const [alerts, setAlerts] =
    useState<Alert[]>([]);

  const [loading, setLoading] =
    useState(true);

  const navigate = useNavigate();

  useEffect(() => {
    async function fetchAlerts() {
      try {
        const data = await getAlerts();

        setAlerts(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    fetchAlerts();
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
          Alerts
        </h1>

        <p
          style={{
            color: "#6B7280",
            marginBottom: "30px",
          }}
        >
          Monitor fraud alerts and investigations.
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
                    Alert ID
                  </th>

                  <th style={thStyle}>
                    Transaction
                  </th>

                  <th style={thStyle}>
                    Risk Level
                  </th>

                  <th style={thStyle}>
                    Status
                  </th>

                  <th style={thStyle}>
                    Message
                  </th>

                  <th style={thStyle}>
                    Created At
                  </th>
                </tr>
              </thead>

              <tbody>
                {alerts.map((item) => (
                  <tr
                    key={item.alert_id}
                    onClick={() =>
                      navigate(
                        `/alerts/${item.alert_id}`
                      )
                    }
                    style={{
                      cursor: "pointer",
                    }}
                  >
                    <td style={tdStyle}>
                      {item.alert_id.slice(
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
                            item.risk_level ===
                            "CRITICAL"
                              ? "#DC2626"
                              : item.risk_level ===
                                "HIGH"
                              ? "#EA580C"
                              : item.risk_level ===
                                "MEDIUM"
                              ? "#CA8A04"
                              : "#16A34A",
                        }}
                      >
                        {item.risk_level}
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
                              ? "#DC2626"
                              : "#16A34A",
                        }}
                      >
                        {item.status}
                      </span>
                    </td>

                    <td style={tdStyle}>
                      {item.message}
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