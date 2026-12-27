"""Heuristic functions for A* search over the career knowledge graph.

The career graph built from O*NET and ESCO is essentially unweighted: nearly
every edge has weight 1.0 (same_as_verified edges use 0.0). Because there is no
meaningful, domain-independent cost model for career transitions, no non-zero
admissible heuristic can be justified from the available data.

This module therefore provides:

1. ``zero_heuristic`` — h(n) = 0 for every node. Always admissible and
   consistent. A* with this heuristic behaves exactly like Dijkstra's
   algorithm (uniform-cost search) and is guaranteed to find the minimum-cost
   path when one exists.

2. ``min_edge_cost_heuristic`` — a generic lower-bound heuristic using the
   minimum edge weight in the graph. This is included for completeness but
   returns 0 when all edge weights are 1.0 or 0.0, so it degenerates to the
   zero heuristic for this dataset.

No heuristic values are invented. All functions return non-negative values and
return zero at the goal node.
"""

from __future__ import annotations

import math
from typing import Callable

from .graph import CareerKnowledgeGraph


def _validate_heuristic_value(
    value, node_id: str, goal_id: str
) -> float:
    """Validate a single heuristic value.

    Raises:
        ValueError: If the value is None, non-numeric, NaN, infinite, or
            negative.
    Returns:
        The value as a float.
    """
    if value is None:
        raise ValueError(
            f"Heuristic returned None for node '{node_id}' (goal '{goal_id}'). "
            "Heuristic must return a numeric value."
        )
    if isinstance(value, bool):
        raise ValueError(
            f"Heuristic returned a boolean for node '{node_id}' (goal '{goal_id}'). "
            "Heuristic must return a numeric value, not bool."
        )
    if not isinstance(value, (int, float)):
        raise ValueError(
            f"Heuristic returned a non-numeric value {value!r} for node "
            f"'{node_id}' (goal '{goal_id}'). Heuristic must return int or float."
        )
    if math.isnan(value):
        raise ValueError(
            f"Heuristic returned NaN for node '{node_id}' (goal '{goal_id}'). "
            "Heuristic values must be finite."
        )
    if math.isinf(value):
        raise ValueError(
            f"Heuristic returned infinity for node '{node_id}' (goal '{goal_id}'). "
            "Heuristic values must be finite."
        )
    if value < 0:
        raise ValueError(
            f"Heuristic returned a negative value {value} for node '{node_id}' "
            f"(goal '{goal_id}'). Heuristic values must be non-negative."
        )
    return float(value)


def zero_heuristic(node_id: str, goal_id: str, graph: CareerKnowledgeGraph) -> float:
    """Admissible heuristic that always returns 0.

    h(n) = 0 is admissible because it never overestimates the remaining cost
    (costs are non-negative). It is also consistent (the triangle inequality
    holds trivially). With this heuristic A* is equivalent to Dijkstra's
    algorithm and is guaranteed to find the minimum-cost path.

    Args:
        node_id: The current node identifier.
        goal_id: The target node identifier.
        graph: The career knowledge graph (unused by this heuristic).

    Returns:
        0.0 for every node, including the goal.
    """
    return 0.0


def min_edge_cost_heuristic(
    node_id: str, goal_id: str, graph: CareerKnowledgeGraph
) -> float:
    """Lower-bound heuristic based on the minimum edge weight in the graph.

    h(n) = min_edge_weight if node != goal, else 0.

    This is admissible only when every remaining step costs at least the
    minimum edge weight, which is true for any graph with non-negative edge
    weights. For the career graph (most edges weight 1.0, some 0.0), this
    returns 0.0 for all non-goal nodes because the minimum edge weight is 0.0.
    If the graph contained only strictly positive edge weights, this would
    return that positive value for every non-goal step.

    Args:
        node_id: The current node identifier.
        goal_id: The target node identifier.
        graph: The career knowledge graph used to find the minimum edge weight.

    Returns:
        0.0 at the goal, otherwise the minimum edge weight in the graph
        (0.0 for the current career dataset).
    """
    if node_id == goal_id:
        return 0.0

    min_weight: float | None = None
    for edge in graph.all_edges():
        if min_weight is None or edge.weight < min_weight:
            min_weight = edge.weight

    if min_weight is None:
        return 0.0
    return float(min_weight)


# Default heuristic used by A*. Change here to experiment with alternatives.
DEFAULT_HEURISTIC: Callable[[str, str, CareerKnowledgeGraph], float] = (
    zero_heuristic
)

__all__ = ["zero_heuristic", "min_edge_cost_heuristic", "DEFAULT_HEURISTIC", "_validate_heuristic_value"]
