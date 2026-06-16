export interface RiskScore {
  transaction_id: string;
  risk_score: number;
  risk_level: string;
  is_flagged: boolean;
}