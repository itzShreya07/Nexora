import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import Layout from "../components/Layout";

import { getAlertById } from "../api/alertApi";

import type { Alert } from "../types/alert";

export default function AlertDetails() {
  const { id } = useParams();

  const [alertData, setAlertData] =
    useState<Alert | null>(null);

  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    async function fetchAlert() {
      if (!id) return;

      try {
        const data =
          await getAlertById(id);

        setAlertData(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    fetchAlert();
  }, [id]);

  if (loading) {
    return (
      <Layout>
        <div style={{ padding: "40px" }}>
          <h2>Loading Alert...</h2>
        </div>
      </Layout>
    );
  }

  if (!alertData) {
    return (
      <Layout>
        <div style={{ padding: "40px" }}>
          <h2>Alert Not Found</h2>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div style={{ padding: "40px" }}>
        <h1
          style={{
            color: "#111827",
            fontSize: "36px",
            fontWeight: "700",
            marginBottom: "30px",
          }}
        >
          Alert Details
        </h1>

        <div
          style={{
            background: "#FFFFFF",
            borderRadius: "16px",
            padding: "24px",
            boxShadow:
              "0px 4px 12px rgba(0,0,0,0.08)",
          }}
        >
          <DetailRow
            label="Alert ID"
            value={alertData.alert_id}
          />

          <DetailRow
            label="Transaction ID"
            value={alertData.transaction_id}
          />

          <DetailRow
            label="Risk Level"
            value={alertData.risk_level}
          />

          <DetailRow
            label="Status"
            value={alertData.status}
          />

          <DetailRow
            label="Message"
            value={alertData.message}
          />

          <DetailRow
            label="Created At"
            value={new Date(
              alertData.created_at
            ).toLocaleString()}
          />
        </div>
      </div>
    </Layout>
  );
}

function DetailRow({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div
      style={{
        padding: "16px 0",
        borderBottom:
          "1px solid #E5E7EB",
      }}
    >
      <div
        style={{
          color: "#6B7280",
          fontSize: "14px",
          marginBottom: "6px",
        }}
      >
        {label}
      </div>

      <div
        style={{
          fontSize: "18px",
          fontWeight: "600",
          color: "#111827",
        }}
      >
        {value}
      </div>
    </div>
  );
}