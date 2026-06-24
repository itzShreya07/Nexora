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

function formatAction(action: string) {
  return action
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (char) =>
      char.toUpperCase()
    );
}

function formatTimestamp(date?: string) {
  if (!date) return "—";

  const parsedDate = new Date(date);

  if (Number.isNaN(parsedDate.getTime())) {
    return "—";
  }

  return parsedDate.toLocaleString();
}

export default function InvestigationLogCard({
  log,
}: InvestigationLogCardProps) {
  const color = getActionColor(log.action);
  const actionLabel = formatAction(
    log.action
  );

  return (
    <div
      style={{
        background: "#FFFFFF",
        borderRadius: "18px",
        padding: "24px",
        marginBottom: "18px",
        boxShadow:
          "0px 8px 24px rgba(15,23,42,0.08)",
        border: "1px solid #E5E7EB",
        borderLeft: `6px solid ${color}`,
      }}
    >
      <div
        style={{
          display: "flex",
          justifyContent:
            "space-between",
          alignItems: "flex-start",
          gap: "16px",
          marginBottom: "18px",
          flexWrap: "wrap",
        }}
      >
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            gap: "10px",
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              padding: "8px 14px",
              borderRadius: "999px",
              background: `${color}15`,
              color,
              fontSize: "13px",
              fontWeight: "700",
              letterSpacing: "0.3px",
              width: "fit-content",
            }}
          >
            {actionLabel}
          </div>

          <div
            style={{
              color: "#111827",
              fontSize: "20px",
              fontWeight: "700",
            }}
          >
            {actionLabel}
          </div>
        </div>

        <div
          style={{
            textAlign: "right",
            minWidth: "180px",
          }}
        >
          <div
            style={{
              color: "#9CA3AF",
              fontSize: "12px",
              marginBottom: "4px",
              textTransform: "uppercase",
              letterSpacing: "0.4px",
            }}
          >
            Timestamp
          </div>

          <div
            style={{
              color: "#374151",
              fontSize: "14px",
              fontWeight: "600",
            }}
          >
            {formatTimestamp(
              (log as any).created_at
            )}
          </div>
        </div>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns:
            "repeat(auto-fit, minmax(220px, 1fr))",
          gap: "16px",
          marginBottom: "18px",
        }}
      >
        <div
          style={{
            background: "#F9FAFB",
            border: "1px solid #E5E7EB",
            borderRadius: "14px",
            padding: "14px 16px",
          }}
        >
          <div
            style={{
              color: "#9CA3AF",
              fontSize: "12px",
              marginBottom: "6px",
              textTransform: "uppercase",
              letterSpacing: "0.4px",
            }}
          >
            Investigator
          </div>

          <div
            style={{
              color: "#111827",
              fontSize: "16px",
              fontWeight: "700",
            }}
          >
            {log.investigator || "—"}
          </div>
        </div>

        <div
          style={{
            background: "#F9FAFB",
            border: "1px solid #E5E7EB",
            borderRadius: "14px",
            padding: "14px 16px",
          }}
        >
          <div
            style={{
              color: "#9CA3AF",
              fontSize: "12px",
              marginBottom: "6px",
              textTransform: "uppercase",
              letterSpacing: "0.4px",
            }}
          >
            Log ID
          </div>

          <div
            style={{
              color: "#374151",
              fontSize: "14px",
              fontWeight: "600",
              wordBreak: "break-word",
            }}
          >
            {log.log_id}
          </div>
        </div>
      </div>

      <div
        style={{
          background: "#F9FAFB",
          border: "1px solid #E5E7EB",
          borderRadius: "14px",
          padding: "16px",
        }}
      >
        <div
          style={{
            color: "#9CA3AF",
            fontSize: "12px",
            marginBottom: "8px",
            textTransform: "uppercase",
            letterSpacing: "0.4px",
          }}
        >
          Notes
        </div>

        <div
          style={{
            color: "#374151",
            fontSize: "15px",
            lineHeight: "1.7",
            whiteSpace: "pre-wrap",
            wordBreak: "break-word",
          }}
        >
          {log.notes || "No notes added."}
        </div>
      </div>
    </div>
  );
}