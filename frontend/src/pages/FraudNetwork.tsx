import { useEffect, useState } from "react";
import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import GraphCanvas from "../components/GraphCanvas";
import {
  getGraphHealth,
  getMuleRings,
  getCycles,
  getSubnetwork,
  getCommunity,
} from "../api/graphApi";
import type {
  GraphHealth,
  MuleCandidate,
  CycleItem,
  SubnetworkResponse,
  CommunityResponse,
  GraphNode,
} from "../types/graph";

export default function FraudNetwork() {
  const [health, setHealth] = useState<GraphHealth | null>(null);
  const [mules, setMules] = useState<MuleCandidate[]>([]);
  const [cycles, setCycles] = useState<CycleItem[]>([]);
  
  const [searchAccountId, setSearchAccountId] = useState("");
  const [selectedDepth, setSelectedDepth] = useState<number>(2);
  const [subnetwork, setSubnetwork] = useState<SubnetworkResponse | null>(null);
  const [community, setCommunity] = useState<CommunityResponse | null>(null);
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);

  const [loading, setLoading] = useState(true);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function fetchGraphOverview() {
    setLoading(true);
    setError(null);
    try {
      const [healthData, muleData, cycleData] = await Promise.all([
        getGraphHealth(),
        getMuleRings(),
        getCycles(),
      ]);

      setHealth(healthData);
      setMules(muleData.mules || []);
      setCycles(cycleData.cycles || []);
    } catch (err: any) {
      console.error("Failed to fetch graph data:", err);
      setError("Failed to connect to Graph Intelligence services. Please check Neo4j status.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchGraphOverview();
  }, []);

  async function handleLoadNetwork() {
    if (!searchAccountId.trim()) return;

    setSearching(true);
    try {
      const subData = await getSubnetwork(searchAccountId.trim(), selectedDepth);
      
      // Console log added for debugging backend node/edge response
      console.log("SUBNETWORK RESPONSE:", subData);

      setSubnetwork(subData);

      // Attempt to load community if customer ID format
      try {
        const commData = await getCommunity(searchAccountId.trim());
        setCommunity(commData);
      } catch {
        setCommunity(null);
      }
    } catch (err: any) {
      console.error("Error loading account subnetwork:", err);
    } finally {
      setSearching(false);
    }
  }

  const totalNodeCount = health?.node_counts
    ? Object.values(health.node_counts).reduce((a, b) => a + b, 0)
    : 0;

  return (
    <Layout>
      <div style={{ padding: "40px" }}>
        {/* Header Title */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "30px",
            flexWrap: "wrap",
            gap: "16px",
          }}
        >
          <div>
            <h1
              style={{
                color: "#111827",
                fontSize: "36px",
                fontWeight: "700",
                margin: 0,
                marginBottom: "8px",
              }}
            >
              Fraud Network Intelligence
            </h1>
            <p style={{ margin: 0, color: "#6B7280", fontSize: "15px" }}>
              Layer 3 Graph analytics, money mule detection, and transaction loop analysis.
            </p>
          </div>

          <button
            onClick={fetchGraphOverview}
            style={{
              padding: "10px 18px",
              background: "#2563EB",
              color: "#FFFFFF",
              border: "none",
              borderRadius: "10px",
              fontWeight: "600",
              cursor: "pointer",
              boxShadow: "0px 4px 12px rgba(37,99,235,0.2)",
            }}
          >
            Refresh Graph Data
          </button>
        </div>

        {/* Error Alert with Retry */}
        {error && (
          <div
            style={{
              background: "#FEF2F2",
              border: "1px solid #FCA5A5",
              borderRadius: "14px",
              padding: "18px 24px",
              marginBottom: "24px",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <div style={{ color: "#991B1B", fontWeight: "600" }}>
              ⚠️ {error}
            </div>
            <button
              onClick={fetchGraphOverview}
              style={{
                padding: "8px 14px",
                background: "#DC2626",
                color: "#FFFFFF",
                border: "none",
                borderRadius: "8px",
                fontWeight: "600",
                cursor: "pointer",
              }}
            >
              Retry Connection
            </button>
          </div>
        )}

        {/* Top Summary Cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
            gap: "20px",
            marginBottom: "32px",
          }}
        >
          <SummaryCard
            title="Neo4j Status"
            value={health?.connected ? "Connected" : "Offline"}
            subtitle={health?.connected ? `${totalNodeCount.toLocaleString()} Graph Nodes` : "Service Offline"}
            badgeColor={health?.connected ? "#16A34A" : "#DC2626"}
          />

          <SummaryCard
            title="Mule Rings"
            value={mules.length.toString()}
            subtitle="Flagged Mule Candidates"
            badgeColor={mules.length > 0 ? "#DC2626" : "#6B7280"}
          />

          <SummaryCard
            title="Detected Cycles"
            value={cycles.length.toString()}
            subtitle="Circular Transfer Loops"
            badgeColor={cycles.length > 0 ? "#EA580C" : "#6B7280"}
          />

          <SummaryCard
            title="Communities"
            value={health?.node_counts?.Customer ? health.node_counts.Customer.toString() : "0"}
            subtitle="Indexed Profiles"
            badgeColor="#2563EB"
          />
        </div>

        {/* Search Section */}
        <div
          style={{
            background: "#FFFFFF",
            borderRadius: "18px",
            padding: "24px",
            boxShadow: "0px 4px 14px rgba(0,0,0,0.06)",
            border: "1px solid #E5E7EB",
            marginBottom: "32px",
          }}
        >
          <h2 style={{ margin: 0, marginBottom: "16px", color: "#111827", fontSize: "20px", fontWeight: "700" }}>
            Network Topology Inspection
          </h2>

          <div style={{ display: "flex", gap: "16px", flexWrap: "wrap", alignItems: "center" }}>
            <input
              type="text"
              placeholder="Enter Account ID (e.g. ACC0001)..."
              value={searchAccountId}
              onChange={(e) => setSearchAccountId(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleLoadNetwork()}
              style={{
                flex: 1,
                minWidth: "260px",
                height: "48px",
                padding: "0 16px",
                borderRadius: "10px",
                border: "1px solid #D1D5DB",
                fontSize: "15px",
                outline: "none",
              }}
            />

            <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <label style={{ fontSize: "14px", fontWeight: "600", color: "#374151" }}>Depth:</label>
              <select
                value={selectedDepth}
                onChange={(e) => setSelectedDepth(Number(e.target.value))}
                style={{
                  height: "48px",
                  padding: "0 14px",
                  borderRadius: "10px",
                  border: "1px solid #D1D5DB",
                  background: "#FFFFFF",
                  fontSize: "14px",
                  fontWeight: "600",
                }}
              >
                <option value={1}>1 Hop</option>
                <option value={2}>2 Hops</option>
                <option value={3}>3 Hops</option>
              </select>
            </div>

            <button
              onClick={handleLoadNetwork}
              disabled={searching || !searchAccountId.trim()}
              style={{
                height: "48px",
                padding: "0 24px",
                background: searching ? "#9CA3AF" : "#2563EB",
                color: "#FFFFFF",
                border: "none",
                borderRadius: "10px",
                fontWeight: "600",
                fontSize: "15px",
                cursor: searching ? "not-allowed" : "pointer",
              }}
            >
              {searching ? "Loading Network..." : "Load Network"}
            </button>
          </div>
        </div>

        {/* Interactive Graph Canvas Section */}
        <div
          style={{
            background: "#FFFFFF",
            borderRadius: "20px",
            padding: "24px",
            boxShadow: "0px 6px 18px rgba(0,0,0,0.06)",
            border: "1px solid #E5E7EB",
            marginBottom: "32px",
          }}
        >
          <h2
            style={{
              marginTop: 0,
              marginBottom: "20px",
              color: "#111827",
              fontSize: "22px",
              fontWeight: "700",
            }}
          >
            Fraud Network Graph
          </h2>

          <div style={{ width: "100%", overflowX: "hidden" }}>
            <GraphCanvas
              nodes={subnetwork?.nodes ?? []}
              edges={subnetwork?.edges ?? []}
              loading={searching}
              onNodeSelect={setSelectedNode}
            />
          </div>

          {selectedNode && (
            <div
              style={{
                marginTop: "20px",
                padding: "20px",
                background: "#F8FAFC",
                borderRadius: "12px",
                border: "1px solid #E5E7EB",
              }}
            >
              <h3 style={{ margin: 0, marginBottom: "8px", color: "#0F172A", fontSize: "16px" }}>Selected Node</h3>

              <p style={{ margin: "4px 0", fontSize: "14px", color: "#334155" }}>
                <strong>ID:</strong> {selectedNode.id}
              </p>

              <p style={{ margin: "4px 0 12px 0", fontSize: "14px", color: "#334155" }}>
                <strong>Label:</strong> {selectedNode.label}
              </p>

              <pre
                style={{
                  margin: 0,
                  background: "#fff",
                  padding: "12px",
                  borderRadius: "8px",
                  border: "1px solid #E2E8F0",
                  overflowX: "auto",
                  fontSize: "12px",
                  color: "#0F172A",
                }}
              >
                {JSON.stringify(selectedNode.properties, null, 2)}
              </pre>
            </div>
          )}
        </div>

        {/* Data Panels Grid */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(400px, 1fr))", gap: "24px" }}>
          {/* Mule Rings Table Panel */}
          <div
            style={{
              background: "#FFFFFF",
              borderRadius: "18px",
              padding: "24px",
              boxShadow: "0px 4px 14px rgba(0,0,0,0.06)",
              border: "1px solid #E5E7EB",
            }}
          >
            <h2 style={{ margin: 0, marginBottom: "18px", color: "#111827", fontSize: "20px", fontWeight: "700" }}>
              Detected Money Mule Candidates
            </h2>

            {loading ? (
              <div style={{ padding: "20px", color: "#6B7280" }}>Loading mule data...</div>
            ) : mules.length === 0 ? (
              <div style={{ padding: "20px", color: "#6B7280", fontStyle: "italic" }}>
                No high-risk money mule candidates detected across active graph sessions.
              </div>
            ) : (
              <div style={{ overflowX: "auto" }}>
                <table style={{ width: "100%", borderCollapse: "collapse", textAlign: "left" }}>
                  <thead>
                    <tr style={{ borderBottom: "2px solid #E5E7EB" }}>
                      <th style={{ padding: "10px", color: "#6B7280", fontSize: "13px" }}>Account ID</th>
                      <th style={{ padding: "10px", color: "#6B7280", fontSize: "13px" }}>Mule Score</th>
                      <th style={{ padding: "10px", color: "#6B7280", fontSize: "13px" }}>In / Out Degree</th>
                      <th style={{ padding: "10px", color: "#6B7280", fontSize: "13px" }}>Pass-Through</th>
                    </tr>
                  </thead>
                  <tbody>
                    {mules.map((m) => (
                      <tr key={m.account_id} style={{ borderBottom: "1px solid #F3F4F6" }}>
                        <td style={{ padding: "12px 10px", fontWeight: "600", color: "#111827" }}>{m.account_id}</td>
                        <td style={{ padding: "12px 10px" }}>
                          <StatusBadge value={m.mule_score >= 60 ? "CRITICAL" : "HIGH"} />
                        </td>
                        <td style={{ padding: "12px 10px", color: "#374151" }}>
                          {m.incoming_degree} in / {m.outgoing_degree} out
                        </td>
                        <td style={{ padding: "12px 10px", color: "#374151" }}>
                          {m.passthrough_count} txns (₹{m.passthrough_volume.toLocaleString()})
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Cycles & Community Detection Panel */}
          <div style={{ display: "flex", flexDirection: "column", gap: "24px" }}>
            {/* Cycles Panel */}
            <div
              style={{
                background: "#FFFFFF",
                borderRadius: "18px",
                padding: "24px",
                boxShadow: "0px 4px 14px rgba(0,0,0,0.06)",
                border: "1px solid #E5E7EB",
              }}
            >
              <h2 style={{ margin: 0, marginBottom: "16px", color: "#111827", fontSize: "20px", fontWeight: "700" }}>
                Circular Transaction Loops
              </h2>

              {cycles.length === 0 ? (
                <div style={{ color: "#6B7280", fontStyle: "italic" }}>
                  No circular fund routing loops detected.
                </div>
              ) : (
                <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
                  {cycles.map((c, idx) => (
                    <div
                      key={idx}
                      style={{
                        padding: "12px 16px",
                        borderRadius: "12px",
                        background: "#FFF7ED",
                        border: "1px solid #FFEDD5",
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                      }}
                    >
                      <div>
                        <strong style={{ color: "#C2410C" }}>Account: {c.account_id}</strong>
                        <div style={{ fontSize: "13px", color: "#9A3412" }}>
                          Closed loop length: {c.cycle_length} hops
                        </div>
                      </div>
                      <StatusBadge value="HIGH" />
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Community Inspection Panel */}
            {community && (
              <div
                style={{
                  background: "#FFFFFF",
                  borderRadius: "18px",
                  padding: "24px",
                  boxShadow: "0px 4px 14px rgba(0,0,0,0.06)",
                  border: "1px solid #E5E7EB",
                }}
              >
                <h2 style={{ margin: 0, marginBottom: "14px", color: "#111827", fontSize: "20px", fontWeight: "700" }}>
                  Community & Shared Entity Profile
                </h2>

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "14px" }}>
                  <DetailBox label="Community ID" value={community.community_id || "Isolated"} />
                  <DetailBox label="Cluster Size" value={`${community.community_size} Members`} />
                  <DetailBox label="Shared Devices" value={community.shared_device_count.toString()} />
                  <DetailBox label="Shared IPs" value={community.shared_ip_count.toString()} />
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </Layout>
  );
}

function SummaryCard({
  title,
  value,
  subtitle,
  badgeColor,
}: {
  title: string;
  value: string;
  subtitle: string;
  badgeColor: string;
}) {
  return (
    <div
      style={{
        background: "#FFFFFF",
        borderRadius: "16px",
        padding: "20px 24px",
        boxShadow: "0px 4px 12px rgba(0,0,0,0.06)",
        border: "1px solid #E5E7EB",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "10px" }}>
        <span style={{ color: "#6B7280", fontSize: "13px", fontWeight: "600", textTransform: "uppercase" }}>
          {title}
        </span>
        <span
          style={{
            width: "10px",
            height: "10px",
            borderRadius: "999px",
            background: badgeColor,
          }}
        />
      </div>

      <div style={{ color: "#111827", fontSize: "28px", fontWeight: "700", marginBottom: "4px" }}>
        {value}
      </div>

      <div style={{ color: "#6B7280", fontSize: "13px" }}>{subtitle}</div>
    </div>
  );
}

function DetailBox({ label, value }: { label: string; value: string }) {
  return (
    <div style={{ background: "#F8FAFC", padding: "12px", borderRadius: "10px", border: "1px solid #E2E8F0" }}>
      <div style={{ color: "#64748B", fontSize: "12px", textTransform: "uppercase", fontWeight: "600" }}>{label}</div>
      <div style={{ color: "#0F172A", fontSize: "16px", fontWeight: "700", marginTop: "4px" }}>{value}</div>
    </div>
  );
}