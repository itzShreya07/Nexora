import { api } from "./client";

import type { DashboardSummary } from "../types/dashboard";
import type { SlaMetrics } from "../types/slaMetrics";

export async function getDashboardSummary(): Promise<DashboardSummary> {
  const response = await api.get(
    "/dashboard/summary"
  );

  return response.data;
}

export async function getSlaMetrics(): Promise<SlaMetrics> {
  const response = await api.get(
    "/dashboard/sla-metrics"
  );

  return response.data;
}

export async function getInvestigatorPerformance() {
  const response = await api.get(
    "/dashboard/investigator-performance"
  );

  return response.data;
}

export async function getInvestigatorSummary() {
  const response = await api.get(
    "/dashboard/investigator-summary"
  );

  return response.data;
}

export async function autoEscalateCases() {
  const response = await api.post(
    "/dashboard/auto-escalate"
  );

  return response.data;
}
export async function getChartData() {
  const response = await api.get(
    "/dashboard/chart-data"
  );

  return response.data;
}