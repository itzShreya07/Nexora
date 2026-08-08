import { api } from "./client";
import type { Notification } from "../types/notification";

export async function getNotifications(): Promise<Notification[]> {
  const response = await api.get("/notifications/");

  if (Array.isArray(response.data)) {
    return response.data;
  }

  if (Array.isArray(response.data?.notifications)) {
    return response.data.notifications;
  }

  return [];
}

export async function getNotificationCount(): Promise<{ pending_count: number }> {
  const response = await api.get("/notifications/count/pending");
  return response.data;
}

export async function updateNotificationStatus(
  notificationId: string,
  status: string
): Promise<Notification> {
  const response = await api.patch(`/notifications/${notificationId}`, { status });
  return response.data;
}