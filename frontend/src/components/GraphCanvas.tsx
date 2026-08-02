import { useEffect, useRef } from 'react';
import cytoscape from 'cytoscape';
// @ts-expect-error - the package does not ship type declarations
import coseBilkent from 'cytoscape-cose-bilkent';
import type { GraphEdge, GraphNode } from '../types/graph';

coseBilkent(cytoscape);

export interface GraphCanvasProps {
  nodes: GraphNode[];
  edges: GraphEdge[];
  loading?: boolean;
  onNodeSelect?: (node: GraphNode | null) => void;
}

const getNodeType = (node: GraphNode): string => {
  const rawType =
    node.properties?.type ??
    node.properties?.node_type ??
    node.properties?.entity_type ??
    node.properties?.kind ??
    node.label;

  return typeof rawType === 'string' ? rawType.toLowerCase() : 'unknown';
};

const getNodeColor = (node: GraphNode): string => {
  const type = getNodeType(node);

  switch (type) {
    case 'customer':
      return '#2563eb';
    case 'account':
      return '#16a34a';
    case 'transaction':
      return '#eab308';
    case 'device':
      return '#9333ea';
    case 'merchant':
      return '#6b7280';
    case 'ipaddress':
    case 'ip address':
      return '#f59e0b';
    default:
      return '#64748b';
  }
};

const getNodeShape = (node: GraphNode): string => {
  const type = getNodeType(node);

  switch (type) {
    case 'customer':
      return 'ellipse';
    case 'account':
      return 'round-rectangle';
    case 'transaction':
      return 'diamond';
    case 'device':
      return 'hexagon';
    case 'merchant':
      return 'rectangle';
    case 'ipaddress':
    case 'ip address':
      return 'triangle';
    default:
      return 'ellipse';
  }
};

const buildElements = (nodes: GraphNode[], edges: GraphEdge[]) => {
  const cytoscapeNodes = nodes.map((node) => ({
    data: {
      id: node.id,
      label: node.label || node.id,
      type: getNodeType(node),
      color: getNodeColor(node),
      shape: getNodeShape(node),
      nodeData: node,
      ...node.properties,
    },
  }));

  const cytoscapeEdges = edges.map((edge) => ({
    data: {
      id: edge.id,
      source: edge.source,
      target: edge.target,
      label: edge.properties?.relationship || edge.type || 'related',
      edgeData: edge,
      ...edge.properties,
    },
  }));

  return {
    nodes: cytoscapeNodes,
    edges: cytoscapeEdges,
  };
};

const GraphCanvas = ({ nodes = [], edges = [], loading = false, onNodeSelect }: GraphCanvasProps) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);
  
  const onNodeSelectRef = useRef(onNodeSelect);
  useEffect(() => {
    onNodeSelectRef.current = onNodeSelect;
  }, [onNodeSelect]);

  useEffect(() => {
    if (!containerRef.current) return;

    if (cyRef.current) {
      cyRef.current.destroy();
      cyRef.current = null;
    }

    if (loading || nodes.length === 0) return;

    const { nodes: cytoscapeNodes, edges: cytoscapeEdges } = buildElements(nodes, edges);
    
    const layoutOptions = {
      name: 'cose-bilkent',
      fit: true,
      padding: 40,
      nodeRepulsion: 4500,
      idealEdgeLength: 120,
    } as any;

    cyRef.current = cytoscape({
      container: containerRef.current,
      elements: {
        nodes: cytoscapeNodes,
        edges: cytoscapeEdges,
      },
      pixelRatio: 1,
      style: [
        {
          selector: 'node',
          style: {
            'background-color': 'data(color)',
            label: 'data(label)',
            'text-valign': 'center',
            'text-halign': 'center',
            width: 40,
            height: 40,
            'font-size': 10,
            color: '#ffffff',
            'border-width': 2,
            'border-color': '#1e293b',
            shape: 'data(shape)' as any,
            'text-wrap': 'wrap',
            'text-max-width': '80px',
          },
        },
        {
          selector: 'node:selected',
          style: {
            'border-width': 4,
            'border-color': '#ef4444',
            'background-color': '#f97316',
          },
        },
        {
          selector: 'edge',
          style: {
            width: 2,
            'line-color': '#a1a1aa',
            'target-arrow-color': '#a1a1aa',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            label: 'data(label)',
            'font-size': 9,
            'text-rotation': 'autorotate',
            'text-background-color': '#ffffff',
            'text-background-opacity': 1,
            'text-background-padding': '4px',
          },
        },
      ],
      zoom: 1,
      pan: { x: 0, y: 0 },
      minZoom: 0.2,
      maxZoom: 3,
      zoomingEnabled: true,
      userZoomingEnabled: true,
      panningEnabled: true,
      userPanningEnabled: true,
      boxSelectionEnabled: false,
      autoungrabify: false,
      wheelSensitivity: 0.2,
    });

    const layout = cyRef.current.layout(layoutOptions);
    layout.on("layoutstop", () => {
      cyRef.current?.fit(undefined, 40);
      cyRef.current?.center();
    });
    layout.run();

    cyRef.current.on('tap', 'node', (event) => {
      const nodeData = event.target.data('nodeData') ?? null;
      if (onNodeSelectRef.current) {
        onNodeSelectRef.current(nodeData);
      }
    });

    cyRef.current.on('tap', (event) => {
      if (event.target === cyRef.current) {
        if (onNodeSelectRef.current) {
          onNodeSelectRef.current(null);
        }
      }
    });

    return () => {
      if (cyRef.current) {
        cyRef.current.destroy();
        cyRef.current = null;
      }
    };
  }, [edges, loading, nodes]);

  const showEmptyState = !loading && nodes.length === 0;
  const showLoadingState = loading && nodes.length === 0;

  return (
    <div
      style={{
        width: '100%',
        height: '500px',
        border: '1px solid #e5e7eb',
        borderRadius: 8,
        background: '#f9fafb',
        position: 'relative',
        overflow: 'hidden',
        maxWidth: '100%',
      }}
    >
      <div
        ref={containerRef}
        style={{
          width: '100%',
          height: '100%',
        }}
      />
      {(showEmptyState || showLoadingState) && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'rgba(249, 250, 251, 0.9)',
            color: '#374151',
            fontSize: 14,
            fontWeight: 500,
          }}
        >
          {loading ? 'Loading graph...' : 'No graph data available.'}
        </div>
      )}
    </div>
  );
};

export default GraphCanvas;