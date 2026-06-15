export interface Transaction {
  transaction_id: string;
  customer_id: string;
  account_id: string;
  amount: number;
  transaction_type: string;
  status: string;
}