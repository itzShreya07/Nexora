export interface TopFactor {
  feature: string;
  label: string;
  impact: number;
}

export interface Explanation {
  transaction_id: string;
  top_factors: TopFactor[];
}