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
      : value === "CLOSED"
      ? "#6B7280"
      : value === "RESOLVED"
      ? "#16A34A"
      : "#6B7280";

  return (
    <span
      style={{
        display: "inline-block",
        minWidth: "90px",
        textAlign: "center",
        padding: "6px 12px",
        borderRadius: "999px",
        fontWeight: "600",
        fontSize: "13px",
        textTransform: "uppercase",
        letterSpacing: "0.5px",
        color: "#FFFFFF",
        backgroundColor: color,
        transition: "0.2s ease",
      }}
    >
      {value}
    </span>
  );
}