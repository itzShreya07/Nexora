import { api } from "./client";

import type { Transaction } from "../types/transaction";

export async function getTransactions(): Promise<Transaction[]> {
  const response = await api.get(
    "/transactions/"
  );

  return response.data;
}

export async function getTransactionById(
  transactionId: string
): Promise<Transaction> {
  const response = await api.get(
    `/transactions/${transactionId}`
  );

  return response.data;
}

export async function searchTransactions(
  query: string
): Promise<Transaction[]> {
  const response = await api.get(
    `/transactions/search?q=${query}`
  );

  return response.data;
}