import { useEffect, useState } from "react";

import Layout from "../components/Layout";

import {
  getSlaMetrics,
  getInvestigatorPerformance,
  getInvestigatorSummary,
  getChartData,
} from "../api/dashboardApi";

import type { SlaMetrics } from "../types/slaMetrics";
import type { ChartData } from "../types/chartData";

import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
} from "recharts";

export default function Analytics() {
  const [slaMetrics, setSlaMetrics] =
    useState<SlaMetrics | null>(null);

  const [performance, setPerformance] =
    useState<any>({});

  const [summary, setSummary] =
    useState<any>(null);

  const [charts, setCharts] =
    useState<ChartData | null>(null);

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

        const chartData =
          await getChartData();

        setSlaMetrics(slaData);
        setPerformance(performanceData);
        setSummary(summaryData);
        setCharts(chartData);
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

  const COLORS = [
    "#2563EB",
    "#16A34A",
    "#EA580C",
    "#DC2626",
    "#7C3AED",
    "#0891B2",
  ];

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

            {/* ================= Dashboard Charts ================= */}

            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit,minmax(420px,1fr))",
                gap: "24px",
                marginBottom: "24px",
              }}
            >
              {/* Case Status */}
              <div
                style={{
                  background: "#FFFFFF",
                  borderRadius: "16px",
                  padding: "24px",
                  boxShadow: "0px 4px 12px rgba(0,0,0,0.08)",
                }}
              >
                <h2
                  style={{
                    marginTop: 0,
                    marginBottom: "20px",
                    color: "#111827",
                  }}
                >
                  Case Status Distribution
                </h2>

                <ResponsiveContainer
                  width="100%"
                  height={320}
                >
                  <PieChart>
                    <Pie
                      data={charts?.status_distribution ?? []}
                      dataKey="count"
                      nameKey="status"
                      outerRadius={110}
                      label
                    >
                      {(charts?.status_distribution ?? []).map(
                        (_: any, index: number) => (
                          <Cell
                            key={index}
                            fill={
                              COLORS[
                                index % COLORS.length
                              ]
                            }
                          />
                        )
                      )}
                    </Pie>

                    <Tooltip />

                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              {/* Priority */}
              <div
                style={{
                  background: "#FFFFFF",
                  borderRadius: "16px",
                  padding: "24px",
                  boxShadow: "0px 4px 12px rgba(0,0,0,0.08)",
                }}
              >
                <h2
                  style={{
                    marginTop: 0,
                    marginBottom: "20px",
                    color: "#111827",
                  }}
                >
                  Priority Distribution
                </h2>

                <ResponsiveContainer
                  width="100%"
                  height={320}
                >
                  <BarChart
                    data={
                      charts?.priority_distribution ??
                      []
                    }
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                    />

                    <XAxis dataKey="priority" />

                    <YAxis />

                    <Tooltip />

                    <Bar
                      dataKey="count"
                      fill="#2563EB"
                      radius={[8, 8, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit,minmax(420px,1fr))",
                gap: "24px",
                marginBottom: "24px",
              }}
            >
              {/* Investigator Workload */}
              <div
                style={{
                  background: "#FFFFFF",
                  borderRadius: "16px",
                  padding: "24px",
                  boxShadow: "0px 4px 12px rgba(0,0,0,0.08)",
                }}
              >
                <h2
                  style={{
                    marginTop: 0,
                    marginBottom: "20px",
                    color: "#111827",
                  }}
                >
                  Investigator Workload
                </h2>

                <ResponsiveContainer
                  width="100%"
                  height={340}
                >
                  <BarChart
                    layout="vertical"
                    data={
                      charts?.investigator_workload ?? []
                    }
                  >
                    <CartesianGrid strokeDasharray="3 3" />

                    <XAxis type="number" />

                    <YAxis
                      type="category"
                      dataKey="investigator"
                      width={120}
                    />

                    <Tooltip />

                    <Bar
                    dataKey="count"
                    fill="#2563EB"
                    radius={[0, 8, 8, 0]}
                    name="Assigned Cases"
                  />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              {/* Resolution Rate */}
              <div
                style={{
                  background: "#FFFFFF",
                  borderRadius: "16px",
                  padding: "24px",
                  boxShadow: "0px 4px 12px rgba(0,0,0,0.08)",
                }}
              >
                <h2
                  style={{
                    marginTop: 0,
                    marginBottom: "20px",
                    color: "#111827",
                  }}
                >
                  Resolution Overview
                </h2>

                {charts?.resolution_distribution?.length ? (
                <ResponsiveContainer
                  width="100%"
                  height={340}
                >
                  <PieChart>
                    <Pie
                      data={charts.resolution_distribution}
                      dataKey="count"
                      nameKey="status"
                      innerRadius={70}
                      outerRadius={110}
                      paddingAngle={3}
                      label
                    >
                      {charts.resolution_distribution.map(
                        (_: any, index: number) => (
                          <Cell
                            key={index}
                            fill={
                              COLORS[index % COLORS.length]
                            }
                          />
                        )
                      )}
                    </Pie>

                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div
                  style={{
                    height: 340,
                    display: "flex",
                    justifyContent: "center",
                    alignItems: "center",
                    color: "#6B7280",
                    fontSize: "18px",
                    fontWeight: 500,
                  }}
                >
                  No resolved cases available yet.
                </div>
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
                Fraud Insights & Recommendations
              </h2>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns:
                    "repeat(auto-fit, minmax(250px,1fr))",
                  gap: "16px",
                }}
              >
                <InsightCard
                  color="#2563EB"
                  title="Monitor SLA"
                  text="Track cases approaching SLA breach to prevent delays."
                />

                <InsightCard
                  color="#DC2626"
                  title="Escalate High Risk"
                  text="Immediately review critical-risk and overdue investigations."
                />

                <InsightCard
                  color="#16A34A"
                  title="Balance Workload"
                  text="Redistribute investigator workload to improve resolution time."
                />

                <InsightCard
                  color="#EA580C"
                  title="Review Performance"
                  text="Analyze investigator productivity using dashboard metrics."
                />
              </div>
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

function InsightCard({
  title,
  text,
  color,
}: {
  title: string;
  text: string;
  color: string;
}) {
  return (
    <div
      style={{
        borderLeft: `5px solid ${color}`,
        background: "#F9FAFB",
        padding: "18px",
        borderRadius: "12px",
      }}
    >
      <h3
        style={{
          margin: 0,
          marginBottom: "10px",
          color,
          fontSize: "18px",
        }}
      >
        {title}
      </h3>

      <p
        style={{
          margin: 0,
          color: "#4B5563",
          lineHeight: 1.6,
        }}
      >
        {text}
      </p>
    </div>
  );
}