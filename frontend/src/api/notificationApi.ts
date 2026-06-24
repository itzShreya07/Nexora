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