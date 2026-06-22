import Layout from "../components/Layout";

const reports = [
  {
    title: "Transactions Report",
    description:
      "Export all transaction records for audit and compliance.",
    endpoint:
      "http://localhost:8000/reports/transactions",
    color: "#2563EB",
  },
  {
    title: "Cases Report",
    description:
      "Export investigation case history and workflow data.",
    endpoint:
      "http://localhost:8000/reports/cases",
    color: "#EA580C",
  },
  {
    title: "Alerts Report",
    description:
      "Export fraud alerts and risk events.",
    endpoint:
      "http://localhost:8000/reports/alerts",
    color: "#DC2626",
  },
  {
    title: "Notifications Report",
    description:
      "Export notification delivery history.",
    endpoint:
      "http://localhost:8000/reports/notifications",
    color: "#16A34A",
  },
];

export default function Reports() {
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
          Reports Center
        </h1>

        <p
          style={{
            color: "#6B7280",
            marginBottom: "32px",
          }}
        >
          Generate compliance, audit,
          investigation, and operational
          reports.
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns:
              "repeat(auto-fit, minmax(320px, 1fr))",
            gap: "24px",
          }}
        >
          {reports.map((report) => (
            <div
              key={report.title}
              style={{
                background: "#FFFFFF",
                borderRadius: "18px",
                padding: "24px",
                boxShadow:
                  "0px 4px 14px rgba(0,0,0,0.08)",
                borderTop: `5px solid ${report.color}`,
              }}
            >
              <h2
                style={{
                  margin: 0,
                  marginBottom: "12px",
                  color: "#111827",
                  fontSize: "22px",
                  fontWeight: "700",
                }}
              >
                {report.title}
              </h2>

              <p
                style={{
                  color: "#6B7280",
                  minHeight: "50px",
                }}
              >
                {report.description}
              </p>

              <a
                href={report.endpoint}
                target="_blank"
                rel="noreferrer"
                style={{
                  display: "inline-block",
                  marginTop: "16px",
                  background:
                    report.color,
                  color: "#FFFFFF",
                  textDecoration: "none",
                  padding:
                    "12px 20px",
                  borderRadius: "10px",
                  fontWeight: "600",
                }}
              >
                Generate CSV Report
              </a>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  );
}