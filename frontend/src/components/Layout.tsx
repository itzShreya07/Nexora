import { ReactNode } from "react";
import { Link } from "react-router-dom";

interface LayoutProps {
  children: ReactNode;
}

const linkStyle = {
  color: "#E5E7EB",
  textDecoration: "none",
  fontSize: "16px",
  fontWeight: "500",
  padding: "10px 12px",
  borderRadius: "8px",
  transition: "0.2s ease",
};

export default function Layout({
  children,
}: LayoutProps) {
  return (
    <div
      style={{
        display: "flex",
        minHeight: "100vh",
      }}
    >
      <aside
        style={{
          width: "240px",
          background: "#111827",
          color: "white",
          padding: "24px",
          boxSizing: "border-box",
        }}
      >
        <h1
          style={{
            margin: 0,
            fontSize: "32px",
            fontWeight: "700",
          }}
        >
          Nexora
        </h1>

        <p
          style={{
            color: "#9CA3AF",
            fontSize: "13px",
            marginTop: "6px",
          }}
        >
          Fraud Intelligence Platform
        </p>

        <div
          style={{
            marginTop: "40px",
            display: "flex",
            flexDirection: "column",
            gap: "10px",
          }}
        >
          <Link
            to="/dashboard"
            style={linkStyle}
          >
            Dashboard
          </Link>

          <Link
            to="/transactions"
            style={linkStyle}
          >
            Transactions
          </Link>

          <Link
            to="/cases"
            style={linkStyle}
          >
            Cases
          </Link>

          <Link
            to="/alerts"
            style={linkStyle}
          >
            Alerts
          </Link>
        </div>
      </aside>

      <main
        style={{
          flex: 1,
          background: "#F3F4F6",
        }}
      >
        {children}
      </main>
    </div>
  );
}