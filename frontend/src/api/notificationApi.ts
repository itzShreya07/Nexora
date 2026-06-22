import { api } from "./client";

import type { Notification } from "../types/notification";

export async function getNotifications(): Promise<Notification[]> {
  const response = await api.get(
    "/notifications/"
  );

  return response.data;
}