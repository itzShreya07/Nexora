import Layout from "../components/Layout";

export default function Analytics() {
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
          Fraud monitoring and analytics dashboard.
        </p>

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
            title="High Risk Transactions"
            value="142"
            color="#DC2626"
          />

          <AnalyticsCard
            title="Critical Alerts"
            value="27"
            color="#EA580C"
          />

          <AnalyticsCard
            title="Open Cases"
            value="58"
            color="#2563EB"
          />

          <AnalyticsCard
            title="Resolved Cases"
            value="311"
            color="#16A34A"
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
            Risk Distribution
          </h2>

          <p style={{ color: "#6B7280" }}>
            Low Risk: 62%
          </p>

          <p style={{ color: "#CA8A04" }}>
            Medium Risk: 23%
          </p>

          <p style={{ color: "#EA580C" }}>
            High Risk: 10%
          </p>

          <p style={{ color: "#DC2626" }}>
            Critical Risk: 5%
          </p>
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
              Transaction spikes are the
              strongest fraud indicator.
            </li>

            <li>
              High-value transfers show
              elevated risk.
            </li>

            <li>
              Merchant anomalies are
              increasing this week.
            </li>

            <li>
              Critical alerts require
              immediate investigation.
            </li>
          </ul>
        </div>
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
          color: "#6B7280",
          fontSize: "14px",
          marginBottom: "10px",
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