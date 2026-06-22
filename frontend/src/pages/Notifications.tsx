import { useEffect, useState } from "react";

import Layout from "../components/Layout";

import { getNotifications } from "../api/notificationApi";

import type { Notification } from "../types/notification";

export default function Notifications() {
  const [notifications, setNotifications] =
    useState<Notification[]>([]);

  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const data =
          await getNotifications();

        setNotifications(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    fetchData();
  }, []);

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
          Notifications
        </h1>

        {loading ? (
          <h2>Loading...</h2>
        ) : (
          notifications.map((n) => (
            <div
              key={n.notification_id}
              style={{
                background: "#FFFFFF",
                padding: "20px",
                borderRadius: "16px",
                marginBottom: "16px",
                boxShadow:
                  "0px 4px 12px rgba(0,0,0,0.08)",
              }}
            >
              <h3>{n.notification_type}</h3>

              <p>
                <strong>
                  Recipient:
                </strong>{" "}
                {n.recipient}
              </p>

              <p>{n.message}</p>

              <p>
                <strong>Status:</strong>{" "}
                {n.status}
              </p>

              <p>
                <strong>Created:</strong>{" "}
                {new Date(
                  n.created_at
                ).toLocaleString()}
              </p>
            </div>
          ))
        )}
      </div>
    </Layout>
  );
}