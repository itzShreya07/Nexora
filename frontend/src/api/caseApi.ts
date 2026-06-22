import { api } from "./client";

import type { Case } from "../types/case";

export async function getCases(): Promise<Case[]> {
  const response = await api.get("/cases/");

  return response.data;
}

export async function getCaseById(
  caseId: string
): Promise<Case> {
  const response = await api.get(
    `/cases/${caseId}`
  );

  return response.data;
}

export async function updateCase(
  caseId: string,
  payload: {
    status: string;
    assigned_to?: string;
    comments?: string;
  }
): Promise<Case> {
  const response = await api.patch(
    `/cases/${caseId}`,
    payload
  );

  return response.data;
}