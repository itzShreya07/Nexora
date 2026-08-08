import { api } from "./client";

export interface FeedbackData {
  transaction_id: string;
  investigator: string;
  label: string;
  notes?: string;
}

export interface FeedbackResponse {
  feedback_id: string;
  transaction_id: string;
  investigator: string;
  label: string;
  notes?: string;
  created_at: string;
}

export async function submitFeedback(data: FeedbackData): Promise<FeedbackResponse> {
  const response = await api.post("/feedback/", data);
  return response.data;
}

export async function getFeedbackList(label?: string): Promise<FeedbackResponse[]> {
  const params = label ? { label } : {};
  const response = await api.get("/feedback/", { params });
  return response.data;
}

export async function getFeedbackStats() {
  const response = await api.get("/feedback/stats");
  return response.data;
}
