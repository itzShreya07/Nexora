import axios from "axios";

const API_BASE_URL =
  "http://localhost:8000";

export async function getExplanation(
  transactionId: string
) {
  const response = await axios.get(
    `${API_BASE_URL}/transactions/${transactionId}/explanation`
  );

  return response.data;
}