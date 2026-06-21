import type { InvestigationLog } from "../types/investigationLog";

interface InvestigationLogCardProps {
  log: InvestigationLog;
}

export default function InvestigationLogCard({
  log,
}: InvestigationLogCardProps) {
  return (
    <div
      style={{
        background: "#FFFFFF",
        borderRadius: "12px",
        padding: "20px",
        marginBottom: "16px",
        boxShadow:
          "0px 2px 8px rgba(0,0,0,0.08)",
      }}
    >
      <div
        style={{
          fontSize: "18px",
          fontWeight: "600",
          color: "#111827",
          marginBottom: "8px",
        }}
      >
        {log.action}
      </div>

      <div
        style={{
          color: "#6B7280",
          marginBottom: "8px",
        }}
      >
        Investigator: {log.investigator}
      </div>

      <div
        style={{
          color: "#374151",
          marginBottom: "8px",
        }}
      >
        {log.notes}
      </div>

      <div
        style={{
          color: "#9CA3AF",
          fontSize: "13px",
        }}
      >
        Log ID: {log.log_id}
      </div>
    </div>
  );
}