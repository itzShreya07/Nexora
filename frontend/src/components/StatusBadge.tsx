interface StatusBadgeProps {
  value: string;
}

export default function StatusBadge({
  value,
}: StatusBadgeProps) {
  const color =
    value === "CRITICAL"
      ? "#DC2626"
      : value === "HIGH"
      ? "#EA580C"
      : value === "MEDIUM"
      ? "#CA8A04"
      : value === "LOW"
      ? "#16A34A"
      : value === "OPEN"
      ? "#2563EB"
      : value === "ASSIGNED"
      ? "#7C3AED"
      : value === "UNDER_REVIEW"
      ? "#0891B2"
      : value === "ESCALATED"
      ? "#B91C1C"
      : value === "FALSE_POSITIVE"
      ? "#6B7280"
      : value === "RESOLVED"
      ? "#16A34A"
      : value === "CLOSED"
      ? "#6B7280"
      : "#6B7280";

  return (
    <span
      style={{
        display: "inline-block",
        minWidth: "110px",
        textAlign: "center",
        padding: "8px 14px",
        borderRadius: "999px",
        fontWeight: "700",
        fontSize: "13px",
        textTransform: "uppercase",
        letterSpacing: "0.5px",
        color: "#FFFFFF",
        backgroundColor: color,
      }}
    >
      {value.replace("_", " ")}
    </span>
  );
}