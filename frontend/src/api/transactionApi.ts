import { api } from "./client";
import type { Transaction } from "../types/transaction";

interface TransactionsResponse {
  total: number;
  skip: number;
  limit: number;
  transactions: Transaction[];
}

export async function getTransactions(): Promise<Transaction[]> {
  const response = await api.get<TransactionsResponse>("/transactions/");

  return Array.isArray(response.data.transactions)
    ? response.data.transactions
    : [];
}

export async function getTransactionById(
  transactionId: string
): Promise<Transaction> {
  const response = await api.get<Transaction>(
    `/transactions/${transactionId}`
  );

  return response.data;
}

export async function searchTransactions(
  query: string
): Promise<Transaction[]> {
  const response = await api.get<TransactionsResponse>(
    `/transactions/search?q=${query}`
  );

  if (Array.isArray(response.data)) {
    return response.data as unknown as Transaction[];
  }

  return Array.isArray(response.data.transactions)
    ? response.data.transactions
    : [];
}