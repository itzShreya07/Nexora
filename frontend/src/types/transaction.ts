export interface RelatedRiskScore {
  rule_score: number;
  ml_score: number;
  unified_risk_score: number;
  risk_level: string;
  is_flagged: boolean;
}

export interface RelatedCase {
  case_id: string;
  status: string;
  priority: string;
}

export interface RelatedAlert {
  alert_id: string;
  risk_level: string;
  status: string;
}

export interface Transaction {
  transaction_id: string;
  customer_id: string;
  account_id: string;
  amount: number;
  transaction_type: string;
  status: string;

  risk_score?: RelatedRiskScore | null;
  related_case?: RelatedCase | null;
  related_alert?: RelatedAlert | null;
}