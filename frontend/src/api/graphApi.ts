import { api } from "./client";
import type {
  GraphHealth,
  SubnetworkResponse,
  MuleRingsResponse,
  CyclesResponse,
  CommunityResponse,
  GraphFeaturesResponse,
} from "../types/graph";

export async function getGraphHealth(): Promise<GraphHealth> {
  const response = await api.get<GraphHealth>("/graph/health");
  return response.data;
}

export async function getSubnetwork(
  accountId: string,
  depth: number = 2
): Promise<SubnetworkResponse> {
  const response = await api.get<SubnetworkResponse>(
    `/graph/subnetwork/${encodeURIComponent(accountId)}?depth=${depth}`
  );
  return response.data;
}

export async function getMuleRings(): Promise<MuleRingsResponse> {
  const response = await api.get<MuleRingsResponse>("/graph/mule-rings");
  return response.data;
}

export async function getCycles(): Promise<CyclesResponse> {
  const response = await api.get<CyclesResponse>("/graph/cycles");
  return response.data;
}

export async function getCommunity(
  customerId: string
): Promise<CommunityResponse> {
  const response = await api.get<CommunityResponse>(
    `/graph/community/${encodeURIComponent(customerId)}`
  );
  return response.data;
}

export async function getGraphFeatures(
  transactionId: string
): Promise<GraphFeaturesResponse> {
  const response = await api.get<GraphFeaturesResponse>(
    `/graph/features/${encodeURIComponent(transactionId)}`
  );
  return response.data;
}
