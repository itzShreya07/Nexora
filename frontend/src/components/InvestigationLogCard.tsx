import type { InvestigationLog } from "../types/investigationLog";

interface InvestigationLogCardProps {
  log: InvestigationLog;
}

function getActionColor(action: string) {
  switch (action) {
    case "OPEN":
      return "#2563EB";

    case "ASSIGNED":
      return "#7C3AED";

    case "UNDER_REVIEW":
      return "#0891B2";

    case "ESCALATED":
      return "#DC2626";

    case "RESOLVED":
      return "#16A34A";

    case "FALSE_POSITIVE":
      return "#6B7280";

    default:
      return "#374151";
  }
}

export default function InvestigationLogCard({
  log,
}: InvestigationLogCardProps) {
  const color = getActionColor(
    log.action
  );

  return (
    <div
      style={{
        background: "#FFFFFF",
        borderRadius: "16px",
        padding: "24px",
        marginBottom: "16px",
        boxShadow:
          "0px 4px 12px rgba(0,0,0,0.08)",
        borderLeft: `6px solid ${color}`,
      }}
    >
      <div
        style={{
          display: "flex",
          justifyContent:
            "space-between",
          alignItems: "center",
          marginBottom: "12px",
        }}
      >
        <div
          style={{
            fontSize: "18px",
            fontWeight: "700",
            color,
          }}
        >
          {log.action.replace(
            "_",
            " "
          )}
        </div>
      </div>

      <div
        style={{
          color: "#6B7280",
          marginBottom: "10px",
          fontSize: "14px",
        }}
      >
        Investigator:{" "}
        <strong>
          {log.investigator}
        </strong>
      </div>

      <div
        style={{
          color: "#374151",
          marginBottom: "12px",
          lineHeight: "1.6",
        }}
      >
        {log.notes}
      </div>

      <div
        style={{
          color: "#9CA3AF",
          fontSize: "12px",
        }}
      >
        Log ID: {log.log_id}
      </div>
    </div>
  );
}