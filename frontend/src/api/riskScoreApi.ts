import { api } from "./client";

import type { RiskScore } from "../types/riskScore";

export async function getRiskScore(
  transactionId: string
): Promise<RiskScore | null> {
  try {
    const response = await api.get(
      `/risk-scores/${transactionId}`
    );

    const data = response.data;

    if (
      data &&
      typeof data.risk_score === "number"
    ) {
      return data;
    }

    return null;
  } catch (error) {
    console.error(
      "Risk Score Load Error:",
      error
    );

    return null;
  }
}