import { api } from "./client";
import type { Case } from "../types/case";

interface CasesResponse {
  total?: number;
  skip?: number;
  limit?: number;
  cases: Case[];
}

export async function getCases(): Promise<Case[]> {
  const response = await api.get<CasesResponse>("/cases/");

  if (Array.isArray(response.data)) {
    return response.data as unknown as Case[];
  }

  return Array.isArray(response.data.cases)
    ? response.data.cases
    : [];
}

export async function getCaseById(
  caseId: string
): Promise<Case> {
  const response = await api.get<Case>(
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
    notes?: string;
  }
): Promise<Case> {
  const response = await api.patch<Case>(
    `/cases/${caseId}`,
    payload
  );

  return response.data;
}