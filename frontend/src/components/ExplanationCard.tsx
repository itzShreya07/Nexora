import type { TopFactor } from "../types/explanation";

interface Props {
  factors: TopFactor[];
}

export default function ExplanationCard({
  factors,
}: Props) {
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
      <h2
        style={{
          marginTop: 0,
          marginBottom: "20px",
        }}
      >
        Top Risk Factors
      </h2>

      {factors.map((factor, index) => (
        <div
          key={index}
          style={{
            padding: "14px 0",
            borderBottom:
              "1px solid #E5E7EB",
            display: "flex",
            justifyContent:
              "space-between",
            alignItems: "center",
          }}
        >
          <span>{factor.label}</span>

          <span
            style={{
              fontWeight: "700",
              color:
                factor.impact >= 0
                  ? "#DC2626"
                  : "#16A34A",
            }}
          >
            {factor.impact >= 0
              ? "▲ "
              : "▼ "}
            {factor.impact.toFixed(3)}
          </span>
        </div>
      ))}
    </div>
  );
}