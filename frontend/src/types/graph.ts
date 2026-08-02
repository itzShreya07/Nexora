export interface GraphHealth {
  status: string;
  connected: boolean;
  node_counts: Record<string, number>;
  relationship_counts: Record<string, number>;
  message: string;
}

export interface GraphNode {
  id: string;
  label: string;
  properties: Record<string, any>;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  type: string;
  properties: Record<string, any>;
}

export interface SubnetworkResponse {
  account_id: string;
  depth: number;
  nodes: GraphNode[];
  edges: GraphEdge[];
  connected: boolean;
  message?: string;
}

export interface MuleCandidate {
  account_id: string;
  mule_score: number;
  is_mule_candidate: boolean;
  incoming_degree: number;
  outgoing_degree: number;
  total_degree: number;
  passthrough_count: number;
  passthrough_volume: number;
  reasons: string[];
}

export interface MuleRingsResponse {
  total_mules: number;
  mules: MuleCandidate[];
  connected: boolean;
  message?: string;
}

export interface CycleItem {
  account_id: string;
  cycle_length: number;
  detected: boolean;
}

export interface CyclesResponse {
  total_cycles: number;
  cycles: CycleItem[];
  connected: boolean;
  message?: string;
}

export interface CommunityResponse {
  customer_id: string;
  shared_device_count: number;
  shared_ip_count: number;
  connected_customers_count: number;
  community_id: string | null;
  community_size: number;
  connected_customer_ids: string[];
}

export interface GraphFeatures {
  shared_device_count: number;
  shared_ip_count: number;
  community_id: string | null;
  community_size: number;
  degree_centrality: number;
  incoming_degree: number;
  outgoing_degree: number;
  cycle_detected: number;
  cycle_length: number;
  mule_score: number;
  graph_score: number;
}

export interface GraphFeaturesResponse {
  transaction_id: string;
  graph_features: GraphFeatures;
}
