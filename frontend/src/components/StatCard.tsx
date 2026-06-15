interface StatCardProps {
  title: string;
  value: number;
}

export default function StatCard({
  title,
  value,
}: StatCardProps) {
  return (
    <div
      style={{
        backgroundColor: "#FFFFFF",
        padding: "24px",
        borderRadius: "16px",
        boxShadow:
          "0px 4px 12px rgba(0, 0, 0, 0.08)",
        border: "1px solid #E5E7EB",
        transition: "0.2s ease",
      }}
    >
      <h3
        style={{
          margin: 0,
          color: "#6B7280",
          fontSize: "14px",
          fontWeight: "600",
          textTransform: "uppercase",
          letterSpacing: "0.5px",
        }}
      >
        {title}
      </h3>

      <h1
        style={{
          marginTop: "16px",
          marginBottom: 0,
          fontSize: "42px",
          color: "#111827",
          fontWeight: "700",
        }}
      >
        {value.toLocaleString()}
      </h1>
    </div>
  );
}