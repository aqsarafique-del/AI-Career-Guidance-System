"""Career knowledge graph implementation.

The graph stores typed nodes and directed edges. Node and edge provenance is
preserved so downstream algorithms and reports can identify O*NET, ESCO,
cross-dataset, or curated relationships.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class GraphNode:
    """A node in the career knowledge graph."""

    id: str
    type: str
    label: str
    source: str
    source_id: str
    provenance: str = "source"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type,
            "label": self.label,
            "source": self.source,
            "source_id": self.source_id,
            "provenance": self.provenance,
        }


@dataclass
class GraphEdge:
    """A directed typed edge in the career knowledge graph."""

    source: str
    target: str
    relation: str
    weight: float = 1.0
    provenance: str = "source"
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "target": self.target,
            "relation": self.relation,
            "weight": self.weight,
            "provenance": self.provenance,
            "metadata": self.metadata,
        }


class CareerKnowledgeGraph:
    """A directed, typed career knowledge graph with efficient adjacency lookup."""

    def __init__(self) -> None:
        self._nodes: Dict[str, GraphNode] = {}
        self._edges: Dict[Tuple[str, str, str], GraphEdge] = {}
        self._adjacency: Dict[str, List[str]] = {}
        self._incoming: Dict[str, List[str]] = {}

    def add_node(
        self,
        node_id: str,
        node_type: str,
        label: str,
        source: str,
        source_id: str,
        provenance: str = "source",
    ) -> bool:
        """Add a node if it does not already exist. Return True on success."""
        if not node_id or not node_type or not label:
            return False
        if node_id in self._nodes:
            return False
        node = GraphNode(node_id, node_type, label, source, source_id, provenance)
        self._nodes[node_id] = node
        self._adjacency[node_id] = []
        self._incoming[node_id] = []
        return True

    def add_edge(
        self,
        source_id: str,
        target_id: str,
        relation: str,
        weight: float = 1.0,
        provenance: str = "source",
        metadata: Optional[dict] = None,
    ) -> bool:
        """Add a directed edge if both nodes exist, the relation is valid, and the edge is new."""
        if source_id not in self._nodes or target_id not in self._nodes:
            return False
        if not relation:
            return False
        if not isinstance(weight, (int, float)) or isinstance(weight, bool):
            return False
        if not math.isfinite(float(weight)):
            return False
        key = (source_id, target_id, relation)
        if key in self._edges:
            return False
        self._edges[key] = GraphEdge(
            source_id, target_id, relation, float(weight), provenance, metadata or {}
        )
        self._adjacency[source_id].append(target_id)
        self._incoming[target_id].append(source_id)
        return True

    def get_node(self, node_id: str) -> Optional[GraphNode]:
        """Return a node by id or None."""
        return self._nodes.get(node_id)

    def get_neighbors(self, node_id: str) -> List[str]:
        """Return outgoing neighbor ids for a node."""
        return list(self._adjacency.get(node_id, []))

    def get_incoming(self, node_id: str) -> List[str]:
        """Return incoming neighbor ids for a node."""
        return list(self._incoming.get(node_id, []))

    def get_nodes_by_type(self, node_type: str) -> List[str]:
        """Return node ids of a specific type."""
        return [nid for nid, n in self._nodes.items() if n.type == node_type]

    def has_node(self, node_id: str) -> bool:
        return node_id in self._nodes

    def has_edge(self, source_id: str, target_id: str, relation: Optional[str] = None) -> bool:
        """Check for an edge, optionally matching relation type."""
        for (s, t, relation_type) in self._edges:
            if s == source_id and t == target_id and (relation is None or relation == relation_type):
                return True
        return False

    def all_nodes(self) -> List[GraphNode]:
        return list(self._nodes.values())

    def all_edges(self) -> List[GraphEdge]:
        return list(self._edges.values())

    def validate(self) -> bool:
        """Validate node/edge consistency in O(V + E) time.

        Checks:
        - every edge references existing nodes;
        - every node has an adjacency and incoming list;
        - every adjacency/incoming entry references an existing node;
        - every adjacency/incoming entry corresponds to an actual edge;
        - edge weights are finite numbers.
        """
        expected_outgoing: Dict[str, set] = {node_id: set() for node_id in self._nodes}
        expected_incoming: Dict[str, set] = {node_id: set() for node_id in self._nodes}

        for edge in self._edges.values():
            if edge.source not in self._nodes or edge.target not in self._nodes:
                return False
            if not isinstance(edge.weight, (int, float)) or isinstance(edge.weight, bool):
                return False
            if not math.isfinite(float(edge.weight)):
                return False
            expected_outgoing[edge.source].add(edge.target)
            expected_incoming[edge.target].add(edge.source)

        for node_id in self._nodes:
            if node_id not in self._adjacency or node_id not in self._incoming:
                return False
            if len(self._adjacency[node_id]) != len(expected_outgoing[node_id]):
                return False
            if len(self._incoming[node_id]) != len(expected_incoming[node_id]):
                return False
            if set(self._adjacency[node_id]) != expected_outgoing[node_id]:
                return False
            if set(self._incoming[node_id]) != expected_incoming[node_id]:
                return False

        # Adjacency and incoming dictionaries must contain exactly the node IDs
        if set(self._adjacency.keys()) != set(self._nodes.keys()):
            return False
        if set(self._incoming.keys()) != set(self._nodes.keys()):
            return False

        return True

    def stats(self) -> dict:
        """Return node/edge counts and efficient node-role statistics."""
        node_types: Dict[str, int] = {}
        relation_types: Dict[str, int] = {}
        for node in self._nodes.values():
            node_types[node.type] = node_types.get(node.type, 0) + 1
        for edge in self._edges.values():
            relation_types[edge.relation] = relation_types.get(edge.relation, 0) + 1

        isolated = source = sink = connected = 0
        for node_id in self._nodes:
            out_count = len(self._adjacency.get(node_id, []))
            in_count = len(self._incoming.get(node_id, []))
            if out_count == 0 and in_count == 0:
                isolated += 1
            elif out_count > 0 and in_count == 0:
                source += 1
            elif in_count > 0 and out_count == 0:
                sink += 1
            else:
                connected += 1

        return {
            "nodes": len(self._nodes),
            "edges": len(self._edges),
            "nodes_by_type": node_types,
            "edges_by_relation": relation_types,
            "isolated_nodes": isolated,
            "source_nodes": source,
            "sink_nodes": sink,
            "connected_nodes": connected,
            "disconnected_nodes": isolated,
        }

    def to_dict(self) -> dict:
        return {
            "nodes": [n.to_dict() for n in self._nodes.values()],
            "edges": [e.to_dict() for e in self._edges.values()],
        }
