export interface ChartItem {
  count: number;
}

export interface StatusChartItem extends ChartItem {
  status: string;
}

export interface PriorityChartItem extends ChartItem {
  priority: string;
}

export interface InvestigatorChartItem {
  investigator: string;
  count: number;
}

export interface ChartData {
  status_distribution: StatusChartItem[];
  priority_distribution: PriorityChartItem[];
  investigator_workload: InvestigatorChartItem[];
  resolution_distribution: StatusChartItem[];
}