import { useEffect, useState } from "react";

import StatCard from "../components/StatCard";
import Layout from "../components/Layout";

import { getDashboardSummary } from "../api/dashboardApi";

import type { DashboardSummary } from "../types/dashboard";

export default function Dashboard() {
  const [data, setData] =
    useState<DashboardSummary | null>(
      null
    );

  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const result =
          await getDashboardSummary();

        setData(result);
      } catch (error) {
        console.error(
          "Dashboard Load Error:",
          error
        );
      } finally {
        setLoading(false);
      }
    }

    fetchData();
  }, []);

  if (loading) {
    return (
      <Layout>
        <div
          style={{
            padding: "40px",
          }}
        >
          <h2>Loading Dashboard...</h2>
        </div>
      </Layout>
    );
  }

  if (!data) {
    return (
      <Layout>
        <div
          style={{
            padding: "40px",
          }}
        >
          <h2>No dashboard data found.</h2>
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
            marginBottom: "8px",
            color: "#111827",
            fontSize: "36px",
            fontWeight: "700",
          }}
        >
          Nexora Fraud Intelligence Platform
        </h1>

        <p
          style={{
            color: "#6B7280",
            marginBottom: "32px",
            fontSize: "16px",
          }}
        >
          Real-time fraud monitoring and investigation overview
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns:
              "repeat(auto-fit, minmax(280px, 1fr))",
            gap: "24px",
          }}
        >
          <StatCard
            title="Total Transactions"
            value={data.total_transactions}
          />

          <StatCard
            title="Flagged Transactions"
            value={data.flagged_transactions}
          />

          <StatCard
            title="Open Cases"
            value={data.open_cases}
          />

          <StatCard
            title="High Priority Cases"
            value={data.high_priority_cases}
          />

          <StatCard
            title="Resolved Cases"
            value={data.resolved_cases}
          />

          <StatCard
            title="Open Alerts"
            value={data.open_alerts}
          />

          <StatCard
            title="Critical Alerts"
            value={data.critical_alerts}
          />
        </div>
      </div>
    </Layout>
  );
}