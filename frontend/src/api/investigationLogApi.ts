import { api } from "./client";

import type { InvestigationLog } from "../types/investigationLog";

export async function getInvestigationLogs(
  caseId: string
): Promise<InvestigationLog[]> {
  const response = await api.get(
    `/investigation-logs/${caseId}`
  );

  return response.data;
}

export async function createInvestigationLog(
  payload: {
    case_id: string;
    investigator: string;
    action: string;
    notes: string;
  }
) {
  const response = await api.post(
    "/investigation-logs/",
    payload
  );

  return response.data;
}