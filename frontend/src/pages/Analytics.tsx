import { useEffect, useState } from "react";

import Layout from "../components/Layout";

import {
  getSlaMetrics,
  getInvestigatorPerformance,
  getInvestigatorSummary,
} from "../api/dashboardApi";

import type { SlaMetrics } from "../types/slaMetrics";

export default function Analytics() {
  const [slaMetrics, setSlaMetrics] =
    useState<SlaMetrics | null>(null);

  const [performance, setPerformance] =
    useState<any>({});

  const [summary, setSummary] =
    useState<any>(null);

  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const slaData =
          await getSlaMetrics();

        const performanceData =
          await getInvestigatorPerformance();

        const summaryData =
          await getInvestigatorSummary();

        setSlaMetrics(slaData);
        setPerformance(performanceData);
        setSummary(summaryData);
      } catch (error) {
        console.error(
          "Analytics Error:",
          error
        );
      } finally {
        setLoading(false);
      }
    }

    fetchData();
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
          Analytics
        </h1>

        <p
          style={{
            color: "#6B7280",
            marginBottom: "30px",
          }}
        >
          Fraud monitoring and analytics
          dashboard.
        </p>

        {loading ? (
          <h2>Loading Analytics...</h2>
        ) : (
          <>
            <div
              style={{
                display: "grid",
                gridTemplateColumns:
                  "repeat(auto-fit, minmax(250px, 1fr))",
                gap: "24px",
                marginBottom: "30px",
              }}
            >
              <AnalyticsCard
                title="Within SLA"
                value={String(
                  slaMetrics?.within_sla ?? 0
                )}
                color="#16A34A"
              />

              <AnalyticsCard
                title="Breached SLA"
                value={String(
                  slaMetrics?.breached_sla ?? 0
                )}
                color="#DC2626"
              />

              <AnalyticsCard
                title="Open Cases"
                value={String(
                  slaMetrics?.total_open_cases ?? 0
                )}
                color="#2563EB"
              />

              <AnalyticsCard
                title="SLA Hours"
                value={String(
                  slaMetrics?.sla_hours ?? 0
                )}
                color="#EA580C"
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
                  color: "#111827",
                  fontSize: "28px",
                  fontWeight: "700",
                  marginBottom: "20px",
                }}
              >
                SLA Overview
              </h2>

              <p style={{ color: "#16A34A" }}>
                Cases Within SLA:{" "}
                {slaMetrics?.within_sla}
              </p>

              <p style={{ color: "#DC2626" }}>
                Cases Breaching SLA:{" "}
                {slaMetrics?.breached_sla}
              </p>

              <p style={{ color: "#2563EB" }}>
                Total Open Cases:{" "}
                {slaMetrics?.total_open_cases}
              </p>

              <p style={{ color: "#6B7280" }}>
                SLA Threshold:{" "}
                {slaMetrics?.sla_hours} Hours
              </p>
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
                  color: "#111827",
                  fontSize: "28px",
                  fontWeight: "700",
                  marginBottom: "20px",
                }}
              >
                Investigator Performance
              </h2>

              {summary && (
                <>
                  <p>
                    <strong>
                      Total Investigators:
                    </strong>{" "}
                    {
                      summary.total_investigators
                    }
                  </p>

                  <p>
                    <strong>
                      Top Investigator:
                    </strong>{" "}
                    {
                      summary.top_investigator
                    }
                  </p>

                  <p>
                    <strong>
                      Resolved Cases:
                    </strong>{" "}
                    {summary.resolved_cases}
                  </p>
                </>
              )}

              <div
                style={{
                  marginTop: "20px",
                }}
              >
                {Object.entries(
                  performance
                ).map(
                  ([name, stats]: any) => (
                    <div
                      key={name}
                      style={{
                        padding: "16px",
                        border:
                          "1px solid #E5E7EB",
                        borderRadius: "12px",
                        marginBottom: "12px",
                      }}
                    >
                      <h3
                        style={{
                          margin: 0,
                          marginBottom: "10px",
                          color: "#111827",
                        }}
                      >
                        {name}
                      </h3>

                      <p>
                        Assigned Cases:{" "}
                        {
                          stats.assigned_cases
                        }
                      </p>

                      <p>
                        Resolved Cases:{" "}
                        {
                          stats.resolved_cases
                        }
                      </p>

                      <p>
                        Open Cases:{" "}
                        {stats.open_cases}
                      </p>
                    </div>
                  )
                )}
              </div>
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
                  color: "#111827",
                  fontSize: "28px",
                  fontWeight: "700",
                  marginBottom: "20px",
                }}
              >
                Fraud Insights
              </h2>

              <ul>
                <li>
                  Monitor cases that are
                  approaching SLA breach.
                </li>

                <li>
                  Escalate overdue cases
                  proactively.
                </li>

                <li>
                  Review investigator
                  workload regularly.
                </li>

                <li>
                  Prioritize critical-risk
                  investigations.
                </li>
              </ul>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}

function AnalyticsCard({
  title,
  value,
  color,
}: {
  title: string;
  value: string;
  color: string;
}) {
  return (
    <div
      style={{
        background: "#FFFFFF",
        borderRadius: "16px",
        padding: "24px",
        boxShadow:
          "0px 4px 12px rgba(0,0,0,0.08)",
      }}
    >
      <div
        style={{
          color: "#374151",
          fontSize: "18px",
          fontWeight: "600",
          marginBottom: "12px",
        }}
      >
        {title}
      </div>

      <div
        style={{
          fontSize: "36px",
          fontWeight: "700",
          color,
        }}
      >
        {value}
      </div>
    </div>
  );
}