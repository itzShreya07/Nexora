import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import StatCard from "../components/StatCard";
import SearchBar from "../components/SearchBar";
import Layout from "../components/Layout";

import {
  getDashboardSummary,
  autoEscalateCases,
} from "../api/dashboardApi";

import { searchTransactions } from "../api/transactionApi";

import type { DashboardSummary } from "../types/dashboard";

export default function Dashboard() {
  const [data, setData] =
    useState<DashboardSummary | null>(
      null
    );

  const [loading, setLoading] =
    useState(true);

  const [searchResults, setSearchResults] =
    useState<any[]>([]);

  const [message, setMessage] =
    useState("");

  const navigate = useNavigate();

  async function loadDashboard() {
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

  useEffect(() => {
    loadDashboard();
  }, []);

  async function handleSearch(
    query: string
  ) {
    try {
      const results =
        await searchTransactions(query);

      setSearchResults(results);
    } catch (error) {
      console.error(
        "Search Error:",
        error
      );
    }
  }

  async function handleAutoEscalate() {
    try {
      const result =
        await autoEscalateCases();

      setMessage(
        `Successfully escalated ${result.count} case(s).`
      );

      await loadDashboard();
    } catch (error) {
      console.error(error);

      setMessage(
        "Failed to auto escalate cases."
      );
    }
  }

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
          <h2>
            No dashboard data found.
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
        <h1
          style={{
            marginBottom: "8px",
            color: "#111827",
            fontSize: "36px",
            fontWeight: "700",
          }}
        >
          Nexora Fraud Intelligence
          Platform
        </h1>

        <p
          style={{
            color: "#6B7280",
            marginBottom: "8px",
            fontSize: "16px",
          }}
        >
          Real-time fraud monitoring
          and investigation overview
        </p>

        <p
          style={{
            color: "#9CA3AF",
            marginBottom: "32px",
            fontSize: "14px",
          }}
        >
          Last updated:{" "}
          {new Date().toLocaleString()}
        </p>

        <SearchBar
          onSearch={handleSearch}
        />

        {message && (
          <div
            style={{
              background: "#DCFCE7",
              color: "#166534",
              padding: "14px",
              borderRadius: "12px",
              marginBottom: "24px",
              fontWeight: "600",
            }}
          >
            {message}
          </div>
        )}

        {searchResults.length > 0 && (
          <div
            style={{
              background: "#FFFFFF",
              borderRadius: "16px",
              padding: "24px",
              marginBottom: "30px",
              boxShadow:
                "0px 4px 12px rgba(0,0,0,0.08)",
            }}
          >
            <h2
              style={{
                marginTop: 0,
                marginBottom: "20px",
                color: "#111827",
                fontSize: "28px",
                fontWeight: "700",
              }}
            >
              Search Results
            </h2>

            {searchResults.map(
              (transaction) => (
                <div
                  key={
                    transaction.transaction_id
                  }
                  style={{
                    padding: "12px 0",
                    borderBottom:
                      "1px solid #E5E7EB",
                  }}
                >
                  <div>
                    <strong>
                      {
                        transaction.transaction_id
                      }
                    </strong>
                  </div>

                  <div>
                    Customer:{" "}
                    {
                      transaction.customer_id
                    }
                  </div>

                  <div>
                    Amount: ₹
                    {transaction.amount}
                  </div>

                  <div>
                    Status:{" "}
                    {
                      transaction.status
                    }
                  </div>
                </div>
              )
            )}
          </div>
        )}

        <h2
          style={{
            color: "#111827",
            marginBottom: "20px",
          }}
        >
          Key Risk Indicators
        </h2>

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
            value={
              data.total_transactions
            }
          />

          <StatCard
            title="Flagged Transactions"
            value={
              data.flagged_transactions
            }
          />

          <StatCard
            title="Open Cases"
            value={data.open_cases}
          />

          <StatCard
            title="High Priority Cases"
            value={
              data.high_priority_cases
            }
          />

          <StatCard
            title="Resolved Cases"
            value={
              data.resolved_cases
            }
          />

          <StatCard
            title="Open Alerts"
            value={data.open_alerts}
          />

          <StatCard
            title="Critical Alerts"
            value={
              data.critical_alerts
            }
          />
        </div>

        <h2
          style={{
            marginTop: "40px",
            marginBottom: "20px",
            color: "#111827",
          }}
        >
          Quick Actions
        </h2>

        <div
          style={{
            display: "flex",
            gap: "16px",
            flexWrap: "wrap",
          }}
        >
          <button
            onClick={() =>
              navigate("/transactions")
            }
            style={buttonStyle}
          >
            View Transactions
          </button>

          <button
            onClick={() =>
              navigate("/cases")
            }
            style={buttonStyle}
          >
            View Cases
          </button>

          <button
            onClick={() =>
              navigate("/alerts")
            }
            style={buttonStyle}
          >
            View Alerts
          </button>

          <button
            onClick={() =>
              navigate("/analytics")
            }
            style={buttonStyle}
          >
            View Analytics
          </button>

          <button
            onClick={
              handleAutoEscalate
            }
            style={{
              ...buttonStyle,
              background:
                "#DC2626",
            }}
          >
            Auto Escalate Cases
          </button>
        </div>
      </div>
    </Layout>
  );
}

const buttonStyle = {
  background: "#2563EB",
  color: "#FFFFFF",
  border: "none",
  padding: "12px 20px",
  borderRadius: "8px",
  cursor: "pointer",
  fontWeight: "600",
};