import json
import math
import os

import pandas as pd
import pytest

from ai_engine.search.graph import CareerKnowledgeGraph
from ai_engine.search.bfs import bfs
from ai_engine.search.build_graph import _clean, _is_valid_confidence, _process_mappings


def make_graph():
    g = CareerKnowledgeGraph()
    g.add_node("a", "Interest", "Interest A", "TEST", "a")
    g.add_node("b", "Skill", "Skill B", "TEST", "b")
    g.add_node("c", "Career", "Career C", "TEST", "c")
    g.add_node("d", "Career", "Career D", "TEST", "d")
    g.add_edge("a", "b", "interests")
    g.add_edge("b", "c", "supports_career")
    g.add_edge("b", "d", "supports_career")
    g.add_edge("c", "d", "related")
    return g


def load_generated_graph():
    path = os.path.join("datasets", "processed", "career_graph.json")
    if not os.path.exists(path):
        pytest.skip("Generated graph not available")
    g = CareerKnowledgeGraph()
    d = json.load(open(path, encoding="utf-8"))
    for n in d["nodes"]:
        g.add_node(n["id"], n["type"], n["label"], n["source"], n["source_id"], n.get("provenance", ""))
    for e in d["edges"]:
        g.add_edge(e["source"], e["target"], e["relation"], e.get("weight", 1), e.get("provenance", ""), e.get("metadata", {}))
    return g


def is_esco_career(g, node_id):
    node = g.get_node(node_id)
    return node is not None and node.type == "Career" and node.source == "ESCO"


def test_clean_rejects_nan_none_empty():
    assert _clean(None) is None
    assert _clean(math.nan) is None
    assert _clean("") is None
    assert _clean("   ") is None
    assert _clean("  Hello World  ") == "Hello World"
    assert _clean("abc") == "abc"


def test_clean_rejects_nan_string():
    assert _clean("nan") == "nan"
    assert _clean(float("nan")) is None


def test_graph_add_and_get():
    g = CareerKnowledgeGraph()
    assert g.add_node("n1", "Career", "Job", "TEST", "1")
    assert g.get_node("n1").label == "Job"
    assert not g.add_node("n1", "Career", "Duplicate", "TEST", "2")
    assert g.has_node("n1")


def test_graph_duplicate_edge_and_validation():
    g = CareerKnowledgeGraph()
    g.add_node("a", "Interest", "A", "TEST", "a")
    g.add_node("b", "Career", "B", "TEST", "b")
    assert g.add_edge("a", "b", "interests")
    assert not g.add_edge("a", "b", "interests")
    assert g.validate()
    assert not g.add_edge("missing", "b", "x")


def test_graph_get_neighbors_and_type_filter():
    g = make_graph()
    assert g.get_neighbors("a") == ["b"]
    assert g.get_nodes_by_type("Career") == ["c", "d"]


def test_bfs_basic_path():
    r = bfs(make_graph(), "a", "c")
    assert r.found
    assert r.path == ["a", "b", "c"]
    assert r.path_length == 2
    assert r.visited_count == 3


def test_bfs_shortest_path_unweighted():
    g = CareerKnowledgeGraph()
    for n in ["s", "a", "b", "t"]:
        g.add_node(n, "Career", n, "TEST", n)
    g.add_edge("s", "a", "x")
    g.add_edge("s", "b", "x")
    g.add_edge("a", "t", "x")
    g.add_edge("b", "t", "x")
    r = bfs(g, "s", "t")
    assert r.path_length == 2


def test_bfs_target_not_found():
    g = make_graph()
    g.add_node("z", "Career", "Z", "TEST", "z")
    r = bfs(g, "a", "z")
    assert r.found is False


def test_bfs_cycles_do_not_loop():
    g = CareerKnowledgeGraph()
    for n in ["a", "b", "c"]:
        g.add_node(n, "Career", n, "TEST", n)
    g.add_edge("a", "b", "x")
    g.add_edge("b", "c", "x")
    g.add_edge("c", "a", "x")
    r = bfs(g, "a", "c")
    assert r.path == ["a", "b", "c"]


def test_bfs_disconnected():
    g = make_graph()
    r = bfs(g, "d", "a")
    assert r.found is False


def test_bfs_max_depth():
    r = bfs(make_graph(), "a", "c", max_depth=1)
    assert r.found is False


def test_bfs_invalid_start():
    r = bfs(make_graph(), "missing", "c")
    assert r.found is False
    assert "does not exist" in r.error


def test_bfs_empty_graph():
    r = bfs(CareerKnowledgeGraph(), "x", "y")
    assert r.found is False


def test_bfs_explore_all():
    r = bfs(make_graph(), "a", None)
    assert r.found is False
    assert "c" in r.traversal_order
    assert "d" in r.traversal_order


def test_bfs_start_equals_target():
    r = bfs(make_graph(), "a", "a")
    assert r.found
    assert r.path == ["a"]
    assert r.path_length == 0
    assert r.search_depth == 0


def test_bfs_max_depth_zero():
    g = make_graph()
    assert bfs(g, "a", "a", max_depth=0).found
    assert not bfs(g, "a", "b", max_depth=0).found


def test_bfs_invalid_max_depth():
    g = make_graph()
    for bad in [-1, 1.5, True]:
        r = bfs(g, "a", "c", max_depth=bad)
        assert not r.found
        assert "non-negative integer" in r.error


def test_bfs_multiple_paths_different_lengths():
    g = CareerKnowledgeGraph()
    for n in ["s", "a", "b", "c", "t"]:
        g.add_node(n, "Career", n, "TEST", n)
    g.add_edge("s", "a", "x")
    g.add_edge("a", "t", "x")
    g.add_edge("s", "b", "x")
    g.add_edge("b", "c", "x")
    g.add_edge("c", "t", "x")
    r = bfs(g, "s", "t")
    assert r.found
    assert r.path_length == 2


def test_bfs_directed_edge_behavior():
    g = CareerKnowledgeGraph()
    g.add_node("a", "Interest", "A", "TEST", "a")
    g.add_node("b", "Career", "B", "TEST", "b")
    g.add_edge("a", "b", "interests")
    assert bfs(g, "a", "b").found
    assert not bfs(g, "b", "a").found


def test_graph_validation_detects_inconsistency():
    g = make_graph()
    del g._nodes["b"]
    assert not g.validate()


def test_graph_validation_detects_extra_adjacency_keys():
    g = CareerKnowledgeGraph()
    g.add_node("a", "Career", "A", "TEST", "a")
    g._adjacency["ghost"] = ["a"]
    assert not g.validate()


def test_graph_validation_detects_extra_incoming_keys():
    g = CareerKnowledgeGraph()
    g.add_node("a", "Career", "A", "TEST", "a")
    g._incoming["ghost"] = ["a"]
    assert not g.validate()


def test_graph_validation_detects_adjacency_without_edge():
    g = CareerKnowledgeGraph()
    g.add_node("a", "Career", "A", "TEST", "a")
    g.add_node("b", "Career", "B", "TEST", "b")
    g._adjacency["a"].append("b")
    assert not g.validate()


def test_node_role_statistics():
    g = CareerKnowledgeGraph()
    for n in ["iso", "s1", "s2", "t1", "t2", "c1", "c2", "c3"]:
        g.add_node(n, "Career", n, "TEST", n)
    g.add_edge("s1", "s2", "x")
    g.add_edge("t1", "t2", "x")
    g.add_edge("c1", "c2", "x")
    g.add_edge("c2", "c3", "x")
    stats = g.stats()
    assert stats["isolated_nodes"] == 1
    assert stats["source_nodes"] == 3
    assert stats["sink_nodes"] == 3
    assert stats["connected_nodes"] == 1
    assert stats["disconnected_nodes"] == 1


def test_esco_relationship_types_preserved():
    g = load_generated_graph()
    types = set()
    for e in g.all_edges():
        if "esco_relationType" in e.metadata:
            types.add(e.metadata["esco_relationType"])
    assert {"essential", "optional"}.issubset(types)


def test_esco_broader_domain_edges_created():
    g = load_generated_graph()
    count = 0
    for e in g.all_edges():
        if e.relation == "broader_domain":
            count += 1
    assert count > 0


def test_esco_broader_domain_edges_use_prefixed_ids():
    g = load_generated_graph()
    for e in g.all_edges():
        if e.relation == "broader_domain":
            assert e.source.startswith("ESCO:"), f"Bad source: {e.source}"
            assert e.target.startswith("ESCO:"), f"Bad target: {e.target}"


def test_actual_multi_step_interest_to_career():
    g = load_generated_graph()
    pair = None
    for iid in g.get_nodes_by_type("Interest")[:20]:
        for cid in g.get_neighbors(iid):
            for eid in g.get_neighbors(cid):
                if is_esco_career(g, eid):
                    pair = (iid, eid)
                    break
            if pair:
                break
        if pair:
            break
    if not pair:
        pytest.skip("No multi-step interest-to-career path in current data")
    r = bfs(g, pair[0], pair[1], max_depth=4)
    assert r.found
    assert r.path_length >= 2


def test_actual_graph_bfs():
    g = load_generated_graph()
    interests = g.get_nodes_by_type("Interest")
    assert interests
    result = bfs(g, interests[0], None, max_depth=4)
    assert result.visited_count > 0
    assert g.get_nodes_by_type("Career")


def test_mapping_confidence_validation():
    # Direct helper tests for confidence validation
    assert _is_valid_confidence("90") == 90.0
    assert _is_valid_confidence("85") == 85.0
    assert _is_valid_confidence("84") is None
    assert _is_valid_confidence("abc") is None
    assert _is_valid_confidence("") is None
    assert _is_valid_confidence("nan") is None  # literal "nan" string -> not finite
    assert _is_valid_confidence(float("inf")) is None
    assert _is_valid_confidence(float("-inf")) is None
    assert _is_valid_confidence(float("nan")) is None
    assert _is_valid_confidence(None) is None

    # pd.NA / numpy.nan handling in _clean
    assert _clean(None) is None
    assert _clean(float("nan")) is None
    assert _clean(pd.NA) is None
    assert _clean("") is None
    assert _clean("   ") is None
    # literal string "nan" is preserved (not NA)
    assert _clean("nan") == "nan"


def test_process_mappings_creates_verified_and_excluded():
    g = CareerKnowledgeGraph()
    g.add_node("ONET:11-2021.00", "Career", "Marketing Managers", "ONET", "11-2021.00", "source:v31.1")
    g.add_node("ESCO:target-uri", "Career", "Target Job", "ESCO", "target-uri", "source:v1.2.1")

    import tempfile, os as _os
    rows = [
        # valid auto >= 85
        {"status": "auto", "onet_id": "11-2021.00", "esco_id": "target-uri", "confidence": "90"},
        # valid auto exactly 85
        {"status": "auto", "onet_id": "11-2021.00", "esco_id": "target-uri", "confidence": "85"},
        # auto below 85 -> excluded
        {"status": "auto", "onet_id": "11-2021.00", "esco_id": "target-uri", "confidence": "84"},
        # auto invalid confidence text -> excluded
        {"status": "auto", "onet_id": "11-2021.00", "esco_id": "target-uri", "confidence": "abc"},
        # auto missing confidence -> excluded
        {"status": "auto", "onet_id": "11-2021.00", "esco_id": "target-uri", "confidence": ""},
        # non-auto with high confidence -> excluded
        {"status": "review", "onet_id": "11-2021.00", "esco_id": "target-uri", "confidence": "95"},
        # auto with nonexistent nodes -> excluded
        {"status": "auto", "onet_id": "99-9999.00", "esco_id": "target-uri", "confidence": "90"},
    ]
    df = pd.DataFrame(rows)
    tmp = tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w", encoding="utf-8", newline="")
    df.to_csv(tmp.name, index=False)
    tmp.close()

    verified, excluded = _process_mappings(g, tmp.name)
    _os.unlink(tmp.name)

    # 2 valid (90 and 85), 5 excluded (84, abc, "", review, missing node)
    assert verified == 2
    assert excluded == 5
    assert g.has_edge("ONET:11-2021.00", "ESCO:target-uri", "same_as_verified")


def test_clean_handles_pandas_na():
    assert _clean(pd.NA) is None
    assert _clean(float("nan")) is None
    assert _clean(None) is None
    assert _clean("") is None
    assert _clean("   ") is None


def test_actual_graph_bfs():
    g = load_generated_graph()
    interests = g.get_nodes_by_type("Interest")
    assert interests
    result = bfs(g, interests[0], None, max_depth=4)
    assert result.visited_count > 0
    assert g.get_nodes_by_type("Career")
