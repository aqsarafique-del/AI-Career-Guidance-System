import json
import os
from typing import Optional

from ai_engine.search.graph import CareerKnowledgeGraph

_GRAPH: Optional[CareerKnowledgeGraph] = None
_GRAPH_LOADED = False


def get_graph() -> Optional[CareerKnowledgeGraph]:
    global _GRAPH, _GRAPH_LOADED
    if _GRAPH_LOADED:
        return _GRAPH
    _GRAPH_LOADED = True
    path = os.path.join("datasets", "processed", "career_graph.json")
    if not os.path.exists(path):
        return None
    try:
        g = CareerKnowledgeGraph()
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        for n in d.get("nodes", []):
            g.add_node(n["id"], n["type"], n["label"], n["source"], n["source_id"], n.get("provenance", "source"))
        for e in d.get("edges", []):
            g.add_edge(e["source"], e["target"], e["relation"], e.get("weight", 1.0), e.get("provenance", "source"), e.get("metadata", {}))
        _GRAPH = g
    except Exception:
        _GRAPH = None
    return _GRAPH
PYEOF_PLACEHOLDER = None