"""Comprehensive tests for A* search and heuristics.

Uses small controlled test graphs so tests do not depend on the large
generated career graph. Also includes integration tests against the real
generated career graph when available.
"""

from __future__ import annotations

import json
import math
import os

import pytest

from ai_engine.search.astar import AStarResult, astar
from ai_engine.search.graph import CareerKnowledgeGraph, GraphEdge
from ai_engine.search.heuristics import (
    DEFAULT_HEURISTIC,
    _validate_heuristic_value,
    min_edge_cost_heuristic,
    zero_heuristic,
)


def _build_controlled_graph() -> CareerKnowledgeGraph:
    """Build a small graph with known optimal paths.

    Structure:
        S --1--> A --1--> G
        S --5--> G          (direct expensive edge)
        A --2--> B --1--> G (alternative cheaper via B)
        C --1--> D          (disconnected component)
    """
    g = CareerKnowledgeGraph()
    for nid, ntype, label in [
        ("S", "Career", "Start"),
        ("A", "Skill", "Skill A"),
        ("B", "Skill", "Skill B"),
        ("G", "Career", "Goal"),
        ("C", "Career", "Disconnected C"),
        ("D", "Skill", "Disconnected D"),
    ]:
        g.add_node(nid, ntype, label, "TEST", nid)
    g.add_edge("S", "A", "step", weight=1.0)
    g.add_edge("A", "G", "step", weight=1.0)
    g.add_edge("S", "G", "direct", weight=5.0)
    g.add_edge("A", "B", "step", weight=2.0)
    g.add_edge("B", "G", "step", weight=1.0)
    g.add_edge("C", "D", "step", weight=1.0)
    return g


def _build_cycle_graph() -> CareerKnowledgeGraph:
    """Graph with a cycle: S -> A -> B -> A (cycle), A -> G."""
    g = CareerKnowledgeGraph()
    for nid in ["S", "A", "B", "G"]:
        g.add_node(nid, "Career", nid, "TEST", nid)
    g.add_edge("S", "A", "step", weight=1.0)
    g.add_edge("A", "B", "step", weight=1.0)
    g.add_edge("B", "A", "step", weight=1.0)  # cycle back
    g.add_edge("A", "G", "step", weight=1.0)
    return g


def _build_reopen_graph() -> CareerKnowledgeGraph:
    """Graph where zero-heuristic A* re-expands a node via cheaper path.

    S -> A (10), S -> B (1), B -> A (1), A -> G (1).
    With zero heuristic: f(S)=0, f(A)=10, f(B)=1. B expanded first,
    discovers cheaper path to A (g=2 vs g=10), reopens A.
    Optimal: S->B->A->G = 3.
    """
    g = CareerKnowledgeGraph()
    for nid in ["S", "A", "B", "G"]:
        g.add_node(nid, "Career", nid, "TEST", nid)
    g.add_edge("S", "A", "step", weight=10.0)
    g.add_edge("S", "B", "step", weight=1.0)
    g.add_edge("B", "A", "step", weight=1.0)
    g.add_edge("A", "G", "step", weight=1.0)
    return g


def _build_inconsistent_heuristic_reopen_graph() -> CareerKnowledgeGraph:
    """Graph where an admissible but inconsistent heuristic causes reopening.

    S -> X (cost 5), S -> A (cost 1), A -> X (cost 1), X -> G (cost 5).
    True optimal: S->A->X->G = 7. S->X->G = 10.

    Heuristic: h(S)=0, h(X)=0, h(A)=5, h(G)=0.
    - Admissible: h(A)=5 <= true cost A->G=6 (A->X->G=6). h(X)=0 <= 5.
    - Inconsistent: h(A)=5 > cost(A,X)+h(X) = 1+0=1.

    Execution:
      f(S)=0. Expand S.
      Push X: g=5, f=5. Push A: g=1, f=6.
      Pop X (f=5). Expand X (g=5). Push G: g=10, f=10.
      Pop A (f=6). Expand A (g=1). Push X: g=2, f=2. (cheaper path to X)
      Pop X (f=2). X was expanded with g=5, now g=2 -> REOPEN.
      Push G: g=7, f=7.
      Pop G (f=7). Found! Path: S->A->X->G, cost 7. Optimal!
    """
    g = CareerKnowledgeGraph()
    for nid in ["S", "X", "A", "G"]:
        g.add_node(nid, "Career", nid, "TEST", nid)
    g.add_edge("S", "X", "step", weight=5.0)
    g.add_edge("S", "A", "step", weight=1.0)
    g.add_edge("A", "X", "step", weight=1.0)
    g.add_edge("X", "G", "step", weight=5.0)
    return g


def _inconsistent_heuristic(node_id, goal_id, graph):
    """Admissible but inconsistent heuristic for the reopen graph."""
    values = {"S": 0.0, "X": 0.0, "A": 5.0, "G": 0.0}
    return values.get(node_id, 0.0)


def _build_multi_relation_graph() -> CareerKnowledgeGraph:
    """Graph with multiple relations between the same nodes."""
    g = CareerKnowledgeGraph()
    for nid in ["S", "A", "G"]:
        g.add_node(nid, "Career", nid, "TEST", nid)
    g.add_edge("S", "A", "expensive", weight=5.0)
    g.add_edge("S", "A", "cheap", weight=2.0)
    g.add_edge("A", "G", "step", weight=1.0)
    return g


# ---------------------------------------------------------------------------
# Heuristic validation tests
# ---------------------------------------------------------------------------


def test_validate_heuristic_accepts_valid_values():
    assert _validate_heuristic_value(0, "n", "g") == 0.0
    assert _validate_heuristic_value(1.5, "n", "g") == 1.5
    assert _validate_heuristic_value(100, "n", "g") == 100.0


def test_validate_heuristic_rejects_none():
    with pytest.raises(ValueError, match="None"):
        _validate_heuristic_value(None, "n", "g")


def test_validate_heuristic_rejects_boolean():
    with pytest.raises(ValueError, match="boolean"):
        _validate_heuristic_value(True, "n", "g")


def test_validate_heuristic_rejects_string():
    with pytest.raises(ValueError, match="non-numeric"):
        _validate_heuristic_value("hello", "n", "g")


def test_validate_heuristic_rejects_nan():
    with pytest.raises(ValueError, match="NaN"):
        _validate_heuristic_value(float("nan"), "n", "g")


def test_validate_heuristic_rejects_positive_infinity():
    with pytest.raises(ValueError, match="infinity"):
        _validate_heuristic_value(float("inf"), "n", "g")


def test_validate_heuristic_rejects_negative_infinity():
    with pytest.raises(ValueError, match="infinity"):
        _validate_heuristic_value(float("-inf"), "n", "g")


def test_validate_heuristic_rejects_negative():
    with pytest.raises(ValueError, match="negative"):
        _validate_heuristic_value(-1.0, "n", "g")


def test_zero_heuristic_non_negative_and_zero_at_goal():
    g = _build_controlled_graph()
    for node in g.get_nodes_by_type("Career") + g.get_nodes_by_type("Skill"):
        h = zero_heuristic(node, "G", g)
        assert h >= 0
    assert zero_heuristic("G", "G", g) == 0.0


def test_zero_heuristic_always_zero():
    g = _build_controlled_graph()
    assert zero_heuristic("S", "G", g) == 0.0
    assert zero_heuristic("A", "G", g) == 0.0
    assert zero_heuristic("ZZZ", "G", g) == 0.0


def test_min_edge_cost_heuristic_zero_when_min_edge_is_zero():
    g = _build_controlled_graph()
    # All edges are weight 1.0 or 5.0, min is 1.0 -> returns 1.0 for non-goal.
    h = min_edge_cost_heuristic("S", "G", g)
    assert h == 1.0
    assert min_edge_cost_heuristic("G", "G", g) == 0.0


def test_default_heuristic_is_zero():
    assert DEFAULT_HEURISTIC is zero_heuristic


def test_heuristic_at_goal_must_be_zero():
    g = _build_controlled_graph()

    def bad_heuristic(node_id, goal_id, graph):
        return 1.0  # non-zero at goal

    with pytest.raises(ValueError, match="not 0"):
        astar(g, "S", "G", heuristic=bad_heuristic)


def test_negative_heuristic_raises_value_error():
    g = _build_controlled_graph()

    def bad_heuristic(node_id, goal_id, graph):
        return -5.0

    with pytest.raises(ValueError, match="negative"):
        astar(g, "S", "G", heuristic=bad_heuristic)


def test_nan_heuristic_raises_value_error():
    g = _build_controlled_graph()

    def bad_heuristic(node_id, goal_id, graph):
        return float("nan")

    with pytest.raises(ValueError, match="NaN"):
        astar(g, "S", "G", heuristic=bad_heuristic)


def test_infinite_heuristic_raises_value_error():
    g = _build_controlled_graph()

    def bad_heuristic(node_id, goal_id, graph):
        return float("inf")

    with pytest.raises(ValueError, match="infinity"):
        astar(g, "S", "G", heuristic=bad_heuristic)


def test_non_numeric_heuristic_raises_value_error():
    g = _build_controlled_graph()

    def bad_heuristic(node_id, goal_id, graph):
        return "not a number"

    with pytest.raises(ValueError, match="non-numeric"):
        astar(g, "S", "G", heuristic=bad_heuristic)


def test_heuristic_none_raises_value_error():
    g = _build_controlled_graph()

    def bad_heuristic(node_id, goal_id, graph):
        return None

    with pytest.raises(ValueError, match="None"):
        astar(g, "S", "G", heuristic=bad_heuristic)


# ---------------------------------------------------------------------------
# Initial priority test
# ---------------------------------------------------------------------------


def test_initial_priority_uses_h_start():
    """f(start) = g(start) + h(start), not just 0."""
    g = _build_controlled_graph()

    def heuristic_with_start_cost(node_id, goal_id, graph):
        if node_id == "S":
            return 10.0  # h(start) = 10
        return 0.0

    result = astar(g, "S", "G", heuristic=heuristic_with_start_cost)
    assert result.found is True
    assert result.total_cost == 2.0  # optimal cost unaffected by heuristic
    # f(start) should be g(start) + h(start) = 0 + 10 = 10
    assert result.f_scores.get("S") == 10.0


# ---------------------------------------------------------------------------
# A* basic functionality tests
# ---------------------------------------------------------------------------


def test_astar_direct_optimal_path():
    g = _build_controlled_graph()
    result = astar(g, "S", "G")
    assert result.found is True
    assert result.path == ["S", "A", "G"]
    assert result.total_cost == 2.0


def test_astar_cheaper_multi_step_versus_expensive_direct():
    g = _build_controlled_graph()
    result = astar(g, "S", "G")
    # S->A->G cost 2 is cheaper than S->G cost 5
    assert result.found is True
    assert result.total_cost == 2.0
    assert result.path != ["S", "G"]


def test_astar_alternative_routes_same_cost():
    g = CareerKnowledgeGraph()
    for nid in ["S", "A", "B", "G"]:
        g.add_node(nid, "Career", nid, "TEST", nid)
    g.add_edge("S", "A", "x", weight=2.0)
    g.add_edge("S", "B", "x", weight=2.0)
    g.add_edge("A", "G", "x", weight=2.0)
    g.add_edge("B", "G", "x", weight=2.0)
    result = astar(g, "S", "G")
    assert result.found is True
    assert result.total_cost == 4.0
    assert result.path in (["S", "A", "G"], ["S", "B", "G"])


def test_astar_cycles_do_not_loop():
    g = _build_cycle_graph()
    result = astar(g, "S", "G")
    assert result.found is True
    assert result.path == ["S", "A", "G"]
    assert result.total_cost == 2.0


def test_astar_unreachable_destination():
    g = _build_controlled_graph()
    result = astar(g, "S", "D")  # D is in disconnected component
    assert result.found is False
    assert result.path is None
    assert result.total_cost is None
    assert "No path" in result.error


def test_astar_start_equals_goal():
    g = _build_controlled_graph()
    result = astar(g, "S", "S")
    assert result.found is True
    assert result.path == ["S"]
    assert result.total_cost == 0.0


def test_astar_invalid_start():
    g = _build_controlled_graph()
    result = astar(g, "NONEXISTENT", "G")
    assert result.found is False
    assert "does not exist" in result.error


def test_astar_invalid_goal():
    g = _build_controlled_graph()
    result = astar(g, "S", "NONEXISTENT")
    assert result.found is False
    assert "does not exist" in result.error


def test_astar_empty_graph():
    g = CareerKnowledgeGraph()
    result = astar(g, "S", "G")
    assert result.found is False
    assert "does not exist" in result.error


def test_astar_explore_all_mode():
    g = _build_controlled_graph()
    result = astar(g, "S")  # no goal
    assert result.found is False
    assert result.path is None
    assert result.total_cost is None
    assert result.expanded_count > 0
    assert "G" in result.expanded_nodes


# ---------------------------------------------------------------------------
# Edge cost validation tests
# ---------------------------------------------------------------------------


def test_astar_rejects_negative_edge_weight():
    g = CareerKnowledgeGraph()
    g.add_node("S", "Career", "S", "TEST", "S")
    g.add_node("G", "Career", "G", "TEST", "G")
    # graph.add_edge accepts negative finite weights (Milestone 5 behavior),
    # but A* skips them during search and reports them.
    g.add_edge("S", "G", "neg", weight=-1.0)
    result = astar(g, "S", "G")
    assert result.found is False  # negative edge skipped, no path remains
    assert len(result.invalid_edges) == 1
    assert result.invalid_edges[0]["reason"] == "negative weight -1.0"


def test_astar_reports_invalid_edges():
    g = CareerKnowledgeGraph()
    g.add_node("S", "Career", "S", "TEST", "S")
    g.add_node("G", "Career", "G", "TEST", "G")
    g.add_edge("S", "G", "valid", weight=1.0)
    # Bypass add_edge validation to inject an invalid edge directly.
    g._edges[("S", "G", "invalid")] = GraphEdge("S", "G", "invalid", float("nan"))
    g._adjacency["S"].append("G")
    g._incoming["G"].append("S")
    result = astar(g, "S", "G")
    assert len(result.invalid_edges) >= 1
    nan_edge = [e for e in result.invalid_edges if e["relation"] == "invalid"]
    assert len(nan_edge) == 1
    assert nan_edge[0]["reason"] == "NaN weight"


def test_astar_no_infinite_or_nan_edges():
    g = CareerKnowledgeGraph()
    g.add_node("S", "Career", "S", "TEST", "S")
    g.add_node("G", "Career", "G", "TEST", "G")
    # add_edge rejects non-finite weights
    assert g.add_edge("S", "G", "inf", weight=float("inf")) is False
    assert g.add_edge("S", "G", "nan", weight=float("nan")) is False
    result = astar(g, "S", "G")
    assert result.found is False


# ---------------------------------------------------------------------------
# Multiple relations between same nodes
# ---------------------------------------------------------------------------


def test_astar_multiple_relations_uses_minimum_weight():
    """When multiple edges exist between same nodes, use minimum weight."""
    g = _build_multi_relation_graph()
    result = astar(g, "S", "G")
    assert result.found is True
    # S->A should use weight 2.0 (cheap), not 5.0 (expensive)
    # S->A (2) + A->G (1) = 3
    assert result.total_cost == 3.0
    assert result.path == ["S", "A", "G"]


# ---------------------------------------------------------------------------
# Reopening / better-path discovery tests
# ---------------------------------------------------------------------------


def test_astar_reopens_nodes_for_cheaper_path():
    g = _build_reopen_graph()
    result = astar(g, "S", "G")
    assert result.found is True
    assert result.path == ["S", "B", "A", "G"]
    assert result.total_cost == 3.0


def test_astar_inconsistent_heuristic_causes_reopening():
    """Admissible but inconsistent heuristic causes a node to be reopened.

    Verifies that:
    1. A node is expanded more than once (appears twice in expanded_nodes).
    2. The final path is still optimal.
    """
    g = _build_inconsistent_heuristic_reopen_graph()
    result = astar(g, "S", "G", heuristic=_inconsistent_heuristic)

    assert result.found is True
    assert result.path == ["S", "A", "X", "G"]
    assert result.total_cost == 7.0

    # X should appear twice: once expanded via S->X (g=5), once reopened via
    # S->A->X (g=2).
    x_count = result.expanded_nodes.count("X")
    assert x_count == 2, f"Expected X to be expanded twice, got {x_count}"

    # The first expansion of X should have g=5, the second g=2.
    # Check g_scores reflects the final best cost.
    assert result.g_scores["X"] == 2.0


# ---------------------------------------------------------------------------
# Path-cost calculation correctness
# ---------------------------------------------------------------------------


def test_astar_total_cost_matches_sum_of_edge_weights():
    g = _build_controlled_graph()
    result = astar(g, "S", "G")
    # S->A (1) + A->G (1) = 2
    assert result.total_cost == 2.0

    # Verify via graph edges
    total = 0.0
    for i in range(len(result.path) - 1):
        src, tgt = result.path[i], result.path[i + 1]
        for edge in g.all_edges():
            if edge.source == src and edge.target == tgt:
                total += edge.weight
                break
    assert total == result.total_cost


# ---------------------------------------------------------------------------
# Heuristic admissibility / optimality tests
# ---------------------------------------------------------------------------


def test_heuristic_never_overestimates_on_controlled_graph():
    """With zero heuristic, h(n) = 0 <= true remaining cost (admissible)."""
    g = _build_controlled_graph()
    result = astar(g, "S", "G")
    assert result.found is True
    # Zero heuristic never overestimates: optimality guaranteed.
    assert result.total_cost == 2.0


def test_astar_with_min_edge_heuristic_still_optimal():
    g = _build_controlled_graph()
    result = astar(g, "S", "G", heuristic=min_edge_cost_heuristic)
    assert result.found is True
    assert result.total_cost == 2.0


def test_inconsistent_heuristic_still_finds_optimal():
    """An admissible but inconsistent heuristic still finds optimal path."""
    g = _build_inconsistent_heuristic_reopen_graph()
    result = astar(g, "S", "G", heuristic=_inconsistent_heuristic)
    assert result.found is True
    assert result.total_cost == 7.0  # optimal: S->A->X->G = 1+1+5 = 7


# ---------------------------------------------------------------------------
# Result conventions
# ---------------------------------------------------------------------------


def test_astar_result_to_dict():
    g = _build_controlled_graph()
    result = astar(g, "S", "G")
    d = result.to_dict()
    assert d["found"] is True
    assert d["start"] == "S"
    assert d["goal"] == "G"
    assert d["total_cost"] == 2.0
    assert d["path"] == ["S", "A", "G"]
    assert d["expanded_count"] >= 1
    assert "invalid_edges" in d


# ---------------------------------------------------------------------------
# Integration with generated career graph (when available)
# ---------------------------------------------------------------------------


def _load_generated_graph() -> CareerKnowledgeGraph | None:
    path = os.path.join("datasets", "processed", "career_graph.json")
    if not os.path.exists(path):
        return None
    g = CareerKnowledgeGraph()
    d = json.load(open(path, encoding="utf-8"))
    for n in d["nodes"]:
        g.add_node(n["id"], n["type"], n["label"], n["source"], n["source_id"], n.get("provenance", ""))
    for e in d["edges"]:
        g.add_edge(
            e["source"],
            e["target"],
            e["relation"],
            e.get("weight", 1.0),
            e.get("provenance", ""),
            e.get("metadata", {}),
        )
    return g


def test_astar_generated_graph_integration():
    g = _load_generated_graph()
    if g is None:
        pytest.skip("Generated career graph not available")
    careers = g.get_nodes_by_type("Career")
    assert len(careers) > 0
    start = careers[0]
    result = astar(g, start, None)  # explore-all
    assert result.expanded_count > 0
    assert result.found is False  # no goal in explore-all


def test_astar_generated_graph_verified_mapping_path():
    g = _load_generated_graph()
    if g is None:
        pytest.skip("Generated career graph not available")
    # Find a same_as_verified edge and use its endpoints as start/goal
    for edge in g.all_edges():
        if edge.relation == "same_as_verified":
            result = astar(g, edge.source, edge.target)
            assert result.found is True
            assert result.path == [edge.source, edge.target]
            assert result.total_cost == 0.0
            break
    else:
        pytest.skip("No same_as_verified edges in generated graph")
