export interface Case {
  case_id: string;
  transaction_id: string;
  risk_score_id: string;
  priority: string;
  status: string;
  assigned_to: string | null;
  created_at: string;
}