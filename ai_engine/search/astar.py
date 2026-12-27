"""A* search over the career knowledge graph.

A* uses the evaluation function f(n) = g(n) + h(n):

* g(n) — actual accumulated cost from the start node to node n.
* h(n) — estimated remaining cost from node n to the goal (heuristic).
* f(n) — estimated total cost of the cheapest path from start to goal
  passing through n.

The implementation uses Python's ``heapq`` priority queue ordered by f(n),
supports reopening nodes when a cheaper path is discovered, validates all
heuristic values and edge costs, and reconstructs the final path via parent
tracking.

The default heuristic is h(n) = 0 (zero_heuristic), which is admissible and
consistent. With this heuristic A* behaves exactly like Dijkstra's algorithm
and is guaranteed to find the minimum-cost path when one exists. No
non-zero admissible heuristic is available from the O*NET/ESCO graph data
without inventing career-transition costs, so the zero heuristic is the
safe and documented default.

Custom heuristics must be admissible (never overestimate the true remaining
cost) to guarantee minimum-cost path optimality. If a custom heuristic is
inconsistent, A* may reopen nodes but still finds the optimal path as long
as the heuristic is admissible.
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Set, Tuple

from .graph import CareerKnowledgeGraph
from .heuristics import DEFAULT_HEURISTIC, _validate_heuristic_value, zero_heuristic


@dataclass
class AStarResult:
    """Structured result from an A* query."""

    start: str
    goal: Optional[str]
    found: bool
    path: Optional[List[str]]
    total_cost: Optional[float]
    expanded_nodes: List[str]
    expanded_count: int
    g_scores: Dict[str, float]
    f_scores: Dict[str, float]
    error: Optional[str] = None
    invalid_edges: List[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "start": self.start,
            "goal": self.goal,
            "found": self.found,
            "path": self.path,
            "total_cost": self.total_cost,
            "expanded_nodes": self.expanded_nodes,
            "expanded_count": self.expanded_count,
            "g_scores": {k: v for k, v in self.g_scores.items()},
            "f_scores": {k: v for k, v in self.f_scores.items()},
            "error": self.error,
            "invalid_edges": self.invalid_edges,
        }


def _build_edge_lookup(
    graph: CareerKnowledgeGraph,
) -> tuple[Dict[str, Dict[str, float]], List[dict]]:
    """Build a fast edge-weight lookup and collect invalid edges.

    Returns:
        (edge_lookup, invalid_edges) where edge_lookup maps
        source_id -> {target_id: min_weight} and invalid_edges is a list of
        dicts describing any edge with an invalid weight.
    """
    edge_lookup: Dict[str, Dict[str, float]] = {}
    invalid_edges: List[dict] = []

    for edge in graph.all_edges():
        w = edge.weight
        invalid = False
        reason: Optional[str] = None

        if not isinstance(w, (int, float)) or isinstance(w, bool):
            invalid = True
            reason = f"non-numeric weight {w!r}"
        elif math.isnan(w):
            invalid = True
            reason = "NaN weight"
        elif math.isinf(w):
            invalid = True
            reason = "infinite weight"
        elif w < 0:
            invalid = True
            reason = f"negative weight {w}"

        if invalid:
            invalid_edges.append(
                {
                    "source": edge.source,
                    "target": edge.target,
                    "relation": edge.relation,
                    "weight": w,
                    "reason": reason,
                }
            )
            continue

        w = float(w)
        src_map = edge_lookup.get(edge.source)
        if src_map is None:
            edge_lookup[edge.source] = {edge.target: w}
        elif edge.target not in src_map or w < src_map[edge.target]:
            src_map[edge.target] = w

    return edge_lookup, invalid_edges


def _reconstruct_path(
    start: str, goal: str, parents: Dict[str, Optional[str]]
) -> List[str]:
    """Reconstruct the path from start to goal using parent pointers."""
    path: List[str] = [goal]
    current: Optional[str] = goal
    while current is not None and current != start:
        current = parents.get(current)
        if current is None:
            break
        path.append(current)
    path.reverse()
    return path


def astar(
    graph: CareerKnowledgeGraph,
    start: str,
    goal: Optional[str] = None,
    heuristic: Optional[Callable[[str, str, CareerKnowledgeGraph], float]] = None,
) -> AStarResult:
    """Run A* search from start to goal.

    Uses f(n) = g(n) + h(n) with a heapq priority queue ordered by
    (f_score, tie_breaker, node_id, g_score). Supports reopening nodes when a
    cheaper path is discovered.

    Args:
        graph: The career knowledge graph to search.
        start: The starting node identifier.
        goal: The target node identifier. If None, explores the reachable
            component like Dijkstra and returns all expanded nodes without a
            target path.
        heuristic: Callable(node_id, goal_id, graph) -> float. Defaults to
            zero_heuristic (h(n) = 0), making A* equivalent to Dijkstra's
            algorithm. Custom heuristics must be admissible to guarantee
            minimum-cost path optimality.

    Returns:
        AStarResult with found status, path, total cost, expanded nodes,
        g-scores, f-scores, and any error message.

    Raises:
        ValueError: If the heuristic returns an invalid value (None,
            non-numeric, NaN, infinite, or negative), or if h(goal) != 0
            for a goal-directed search.
    """
    if heuristic is None:
        heuristic = zero_heuristic

    # Validate start and goal nodes.
    if not graph.has_node(start):
        return AStarResult(
            start=start,
            goal=goal,
            found=False,
            path=None,
            total_cost=None,
            expanded_nodes=[],
            expanded_count=0,
            g_scores={},
            f_scores={},
            error="Start node does not exist.",
        )
    if goal is not None and not graph.has_node(goal):
        return AStarResult(
            start=start,
            goal=goal,
            found=False,
            path=None,
            total_cost=None,
            expanded_nodes=[],
            expanded_count=0,
            g_scores={},
            f_scores={},
            error="Goal node does not exist.",
        )

    # Build efficient edge-weight lookup and detect invalid edges.
    edge_lookup, invalid_edges = _build_edge_lookup(graph)

    # Validate the heuristic at the start node.
    goal_for_h = goal if goal is not None else start
    h_start_raw = heuristic(start, goal_for_h, graph)
    h_start = _validate_heuristic_value(h_start_raw, start, goal_for_h)

    # For goal-directed searches, validate h(goal) = 0.
    if goal is not None:
        h_goal_raw = heuristic(goal, goal, graph)
        h_goal = _validate_heuristic_value(h_goal_raw, goal, goal)
        if h_goal != 0.0:
            raise ValueError(
                f"Heuristic at goal node '{goal}' returned {h_goal}, not 0. "
                "h(goal) must be 0 for admissible heuristics."
            )

    # Start == goal case.
    if goal is not None and start == goal:
        return AStarResult(
            start=start,
            goal=goal,
            found=True,
            path=[start],
            total_cost=0.0,
            expanded_nodes=[start],
            expanded_count=1,
            g_scores={start: 0.0},
            f_scores={start: h_start},
            invalid_edges=invalid_edges,
        )

    # If there are invalid edges, report them clearly but still attempt search
    # using only valid edges. The invalid edges are included in the result.
    # (In normal usage, graph.add_edge prevents invalid weights from being
    # added, so this is a defensive check for directly manipulated graphs.)

    # Priority queue entries: (f_score, tie_breaker, node_id, g_score)
    tie_breaker = 0
    open_heap: List[Tuple[float, int, str, float]] = []
    heapq.heappush(open_heap, (h_start, tie_breaker, start, 0.0))

    g_scores: Dict[str, float] = {start: 0.0}
    f_scores: Dict[str, float] = {start: h_start}
    parents: Dict[str, Optional[str]] = {start: None}
    expanded_nodes: List[str] = []
    # Track best g-score at which each node was expanded (for reopening).
    expanded_g: Dict[str, float] = {}

    found = False
    goal_g: Optional[float] = None

    while open_heap:
        f_current, _, current, g_current = heapq.heappop(open_heap)

        # Skip stale heap entries where a better g-score has already been found.
        if current in g_scores and g_current > g_scores[current] + 1e-12:
            continue

        # If this node was already expanded with an equal or better g-score,
        # skip it. If a cheaper g-score has been discovered since expansion,
        # allow re-expansion.
        if current in expanded_g and g_current >= expanded_g[current] - 1e-12:
            continue

        expanded_g[current] = g_current
        expanded_nodes.append(current)

        if goal is not None and current == goal:
            found = True
            goal_g = g_current
            break

        # Get outgoing neighbors.
        neighbors = graph.get_neighbors(current)
        for neighbor in neighbors:
            # Look up the minimum valid edge weight for current -> neighbor.
            src_map = edge_lookup.get(current)
            if src_map is None or neighbor not in src_map:
                continue
            edge_weight = src_map[neighbor]

            # Edge weights were validated during lookup construction, but
            # double-check defensively.
            if (
                not isinstance(edge_weight, (int, float))
                or isinstance(edge_weight, bool)
                or not math.isfinite(edge_weight)
                or edge_weight < 0
            ):
                continue

            tentative_g = g_current + edge_weight

            # If we found a better path to neighbor, update and re-push.
            if neighbor not in g_scores or tentative_g < g_scores[neighbor] - 1e-12:
                g_scores[neighbor] = tentative_g
                h_val_raw = heuristic(
                    neighbor, goal if goal is not None else neighbor, graph
                )
                h_val = _validate_heuristic_value(
                    h_val_raw, neighbor, goal if goal is not None else neighbor
                )
                f_scores[neighbor] = tentative_g + h_val
                parents[neighbor] = current
                tie_breaker += 1
                heapq.heappush(
                    open_heap,
                    (f_scores[neighbor], tie_breaker, neighbor, tentative_g),
                )

    if goal is None:
        # Explore-all mode (like Dijkstra): return all expanded nodes.
        return AStarResult(
            start=start,
            goal=None,
            found=False,
            path=None,
            total_cost=None,
            expanded_nodes=expanded_nodes,
            expanded_count=len(expanded_nodes),
            g_scores=g_scores,
            f_scores=f_scores,
            invalid_edges=invalid_edges,
        )

    if not found:
        return AStarResult(
            start=start,
            goal=goal,
            found=False,
            path=None,
            total_cost=None,
            expanded_nodes=expanded_nodes,
            expanded_count=len(expanded_nodes),
            g_scores=g_scores,
            f_scores=f_scores,
            error=f"No path from {start} to {goal}.",
            invalid_edges=invalid_edges,
        )

    path = _reconstruct_path(start, goal, parents)
    return AStarResult(
        start=start,
        goal=goal,
        found=True,
        path=path,
        total_cost=goal_g,
        expanded_nodes=expanded_nodes,
        expanded_count=len(expanded_nodes),
        g_scores=g_scores,
        f_scores=f_scores,
        invalid_edges=invalid_edges,
    )


__all__ = ["AStarResult", "astar"]
