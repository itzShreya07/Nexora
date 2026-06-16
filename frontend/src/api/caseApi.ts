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