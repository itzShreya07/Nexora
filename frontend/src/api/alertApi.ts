import { api } from "./client";

import type { Alert } from "../types/alert";

export async function getAlerts(): Promise<Alert[]> {
  const response = await api.get("/alerts/");

  return response.data;
}

export async function getAlertById(
  alertId: string
): Promise<Alert> {
  const response = await api.get(
    `/alerts/${alertId}`
  );

  return response.data;
}