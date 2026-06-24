import { useEffect, useMemo, useState } from "react";
import Layout from "../components/Layout";
import { getNotifications } from "../api/notificationApi";
import type { Notification } from "../types/notification";

function getNotificationTypeColor(type: string) {
  switch (type?.toUpperCase()) {
    case "CASE_ASSIGNED":
      return "#7C3AED";
    case "CASE_ESCALATED":
      return "#DC2626";
    case "CASE_RESOLVED":
      return "#16A34A";
    case "CASE_UPDATED":
      return "#2563EB";
    case "ALERT":
      return "#EA580C";
    case "REMINDER":
      return "#0891B2";
    default:
      return "#374151";
  }
}

function getNotificationStatusStyles(status: string) {
  switch (status?.toUpperCase()) {
    case "UNREAD":
      return {
        background: "#FEF3C7",
        color: "#92400E",
        border: "1px solid #FCD34D",
      };
    case "READ":
      return {
        background: "#ECFDF5",
        color: "#166534",
        border: "1px solid #BBF7D0",
      };
    case "PENDING":
      return {
        background: "#DBEAFE",
        color: "#1D4ED8",
        border: "1px solid #93C5FD",
      };
    default:
      return {
        background: "#F3F4F6",
        color: "#374151",
        border: "1px solid #E5E7EB",
      };
  }
}

function formatNotificationType(type: string) {
  return type
    ?.replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

export default function Notifications() {
  const [notifications, setNotifications] =
    useState<Notification[]>([]);
  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const data = await getNotifications();
        setNotifications(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    fetchData();
  }, []);

  const sortedNotifications = useMemo(() => {
    return [...notifications].sort(
      (a, b) =>
        new Date(b.created_at).getTime() -
        new Date(a.created_at).getTime()
    );
  }, [notifications]);

  const unreadCount = notifications.filter(
    (n) => n.status?.toUpperCase() === "UNREAD"
  ).length;

  return (
    <Layout>
      <div style={{ padding: "40px" }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: "16px",
            flexWrap: "wrap",
            marginBottom: "30px",
          }}
        >
          <div>
            <h1
              style={{
                color: "#111827",
                fontSize: "36px",
                fontWeight: "700",
                margin: 0,
                marginBottom: "8px",
              }}
            >
              Notifications
            </h1>
            <p
              style={{
                margin: 0,
                color: "#6B7280",
                fontSize: "15px",
              }}
            >
              Track case alerts, assignments and workflow updates.
            </p>
          </div>

          <div
            style={{
              background: "#FFFFFF",
              borderRadius: "16px",
              padding: "16px 20px",
              minWidth: "220px",
              boxShadow:
                "0px 4px 12px rgba(0,0,0,0.08)",
              border: "1px solid #E5E7EB",
            }}
          >
            <div
              style={{
                color: "#6B7280",
                fontSize: "13px",
                marginBottom: "6px",
                fontWeight: 600,
                letterSpacing: "0.04em",
                textTransform: "uppercase",
              }}
            >
              Summary
            </div>
            <div
              style={{
                color: "#111827",
                fontSize: "18px",
                fontWeight: "700",
                marginBottom: "4px",
              }}
            >
              {notifications.length} Total Notifications
            </div>
            <div
              style={{
                color:
                  unreadCount > 0
                    ? "#D97706"
                    : "#6B7280",
                fontSize: "14px",
                fontWeight: "600",
              }}
            >
              {unreadCount} unread
            </div>
          </div>
        </div>

        {loading ? (
          <div
            style={{
              background: "#FFFFFF",
              borderRadius: "18px",
              padding: "32px",
              boxShadow:
                "0px 4px 12px rgba(0,0,0,0.08)",
              color: "#6B7280",
              fontSize: "18px",
              fontWeight: "600",
            }}
          >
            Loading notifications...
          </div>
        ) : sortedNotifications.length === 0 ? (
          <div
            style={{
              background: "#FFFFFF",
              borderRadius: "24px",
              padding: "48px 32px",
              boxShadow:
                "0px 6px 18px rgba(0,0,0,0.08)",
              textAlign: "center",
              border: "1px solid #E5E7EB",
            }}
          >
            <div
              style={{
                width: "76px",
                height: "76px",
                margin: "0 auto 18px",
                borderRadius: "20px",
                background:
                  "linear-gradient(135deg, #EEF2FF 0%, #E0E7FF 100%)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                boxShadow:
                  "inset 0 1px 0 rgba(255,255,255,0.8)",
              }}
            >
              <svg
                width="34"
                height="34"
                viewBox="0 0 24 24"
                fill="none"
                xmlns="http://www.w3.org/2000/svg"
              >
                <path
                  d="M15 17H9M10.3078 20C10.7567 20.6211 11.4825 21 12.2727 21C13.0629 21 13.7888 20.6211 14.2376 20M18 8.72727C18 7.13676 17.3675 5.61167 16.2423 4.48646C15.1171 3.36125 13.5921 2.72876 12.0015 2.72876C10.4109 2.72876 8.88585 3.36125 7.76064 4.48646C6.63543 5.61167 6.00294 7.13676 6.00294 8.72727C6.00294 11.8182 5.22474 13.9455 4.35567 15.36C3.62243 16.5537 4.47855 18 5.87995 18H18.123C19.5244 18 20.3805 16.5537 19.6473 15.36C18.7782 13.9455 18 11.8182 18 8.72727Z"
                  stroke="#4F46E5"
                  strokeWidth="1.7"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </div>

            <h2
              style={{
                margin: 0,
                marginBottom: "10px",
                color: "#111827",
                fontSize: "24px",
                fontWeight: "700",
              }}
            >
              No notifications yet
            </h2>

            <p
              style={{
                margin: 0,
                color: "#6B7280",
                fontSize: "15px",
                lineHeight: "1.7",
                maxWidth: "560px",
                marginInline: "auto",
              }}
            >
              Case alerts, escalations, assignments and workflow
              updates will appear here once activity starts flowing
              through the platform.
            </p>
          </div>
        ) : (
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              gap: "18px",
            }}
          >
            {sortedNotifications.map((n) => {
              const typeColor =
                getNotificationTypeColor(
                  n.notification_type
                );

              const statusStyles =
                getNotificationStatusStyles(
                  n.status
                );

              return (
                <div
                  key={n.notification_id}
                  style={{
                    background: "#FFFFFF",
                    borderRadius: "20px",
                    padding: "24px",
                    boxShadow:
                      "0px 6px 18px rgba(0,0,0,0.08)",
                    borderLeft: `6px solid ${typeColor}`,
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      justifyContent:
                        "space-between",
                      alignItems: "flex-start",
                      gap: "16px",
                      flexWrap: "wrap",
                      marginBottom: "18px",
                    }}
                  >
                    <div>
                      <div
                        style={{
                          display: "inline-flex",
                          alignItems: "center",
                          padding: "8px 14px",
                          borderRadius: "999px",
                          background: `${typeColor}15`,
                          color: typeColor,
                          fontWeight: "700",
                          fontSize: "14px",
                          marginBottom: "12px",
                        }}
                      >
                        {formatNotificationType(
                          n.notification_type
                        )}
                      </div>

                      <h3
                        style={{
                          margin: 0,
                          color: "#111827",
                          fontSize: "24px",
                          fontWeight: "700",
                        }}
                      >
                        {formatNotificationType(
                          n.notification_type
                        )}
                      </h3>
                    </div>

                    <div
                      style={{
                        minWidth: "200px",
                        textAlign: "right",
                      }}
                    >
                      <div
                        style={{
                          color: "#9CA3AF",
                          fontSize: "13px",
                          fontWeight: 600,
                          letterSpacing: "0.04em",
                          textTransform: "uppercase",
                          marginBottom: "8px",
                        }}
                      >
                        Status
                      </div>

                      <span
                        style={{
                          display: "inline-flex",
                          alignItems: "center",
                          justifyContent: "center",
                          padding: "8px 14px",
                          borderRadius: "999px",
                          fontSize: "13px",
                          fontWeight: "700",
                          ...statusStyles,
                        }}
                      >
                        {n.status}
                      </span>
                    </div>
                  </div>

                  <div
                    style={{
                      display: "grid",
                      gridTemplateColumns:
                        "repeat(auto-fit, minmax(260px, 1fr))",
                      gap: "16px",
                    }}
                  >
                    <InfoBox
                      label="Recipient"
                      value={n.recipient || "-"}
                    />

                    <InfoBox
                      label="Created At"
                      value={new Date(
                        n.created_at
                      ).toLocaleString()}
                    />

                    <div
                      style={{
                        background: "#F9FAFB",
                        border: "1px solid #E5E7EB",
                        borderRadius: "16px",
                        padding: "20px",
                        gridColumn: "1 / -1",
                      }}
                    >
                      <div
                        style={{
                          color: "#9CA3AF",
                          fontSize: "13px",
                          fontWeight: 600,
                          letterSpacing: "0.04em",
                          textTransform: "uppercase",
                          marginBottom: "12px",
                        }}
                      >
                        Message
                      </div>

                      <div
                        style={{
                          color: "#374151",
                          fontSize: "18px",
                          lineHeight: "1.7",
                          fontWeight: "500",
                        }}
                      >
                        {n.message}
                      </div>
                    </div>

                    <div
                      style={{
                        background: "#F9FAFB",
                        border: "1px solid #E5E7EB",
                        borderRadius: "16px",
                        padding: "16px 20px",
                        gridColumn: "1 / -1",
                      }}
                    >
                      <div
                        style={{
                          color: "#9CA3AF",
                          fontSize: "13px",
                          fontWeight: 600,
                          letterSpacing: "0.04em",
                          textTransform: "uppercase",
                          marginBottom: "8px",
                        }}
                      >
                        Notification ID
                      </div>

                      <div
                        style={{
                          color: "#374151",
                          fontSize: "15px",
                          fontWeight: "600",
                          wordBreak: "break-all",
                        }}
                      >
                        {n.notification_id}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </Layout>
  );
}

function InfoBox({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div
      style={{
        background: "#F9FAFB",
        border: "1px solid #E5E7EB",
        borderRadius: "16px",
        padding: "20px",
      }}
    >
      <div
        style={{
          color: "#9CA3AF",
          fontSize: "13px",
          fontWeight: 600,
          letterSpacing: "0.04em",
          textTransform: "uppercase",
          marginBottom: "10px",
        }}
      >
        {label}
      </div>

      <div
        style={{
          color: "#111827",
          fontSize: "18px",
          fontWeight: "700",
          lineHeight: "1.5",
          wordBreak: "break-word",
        }}
      >
        {value}
      </div>
    </div>
  );
}