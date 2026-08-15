import { api } from "./client";
import type { Alert } from "../types/alert";

interface AlertsResponse {
  total: number;
  skip: number;
  limit: number;
  alerts: Alert[];
}

export async function getAlerts(): Promise<Alert[]> {
  const response = await api.get<AlertsResponse>("/alerts/");

  return Array.isArray(response.data.alerts)
    ? response.data.alerts
    : [];
}

export async function getAlertById(
  alertId: string
): Promise<Alert> {
  const response = await api.get<Alert>(
    `/alerts/${alertId}`
  );

  return response.data;
}