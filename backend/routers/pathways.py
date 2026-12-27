from fastapi import APIRouter, HTTPException, Query

from backend.services.graph_service import get_graph
from ai_engine.search.bfs import bfs
from ai_engine.search.astar import astar
from ai_engine.search.heuristics import zero_heuristic

router = APIRouter(prefix="/api/pathways", tags=["pathways"])


@router.get("/bfs")
def bfs_pathway(start: str = Query(...), target: str = None, max_depth: int = None):
    g = get_graph()
    if g is None or not g.has_node(start):
        raise HTTPException(status_code=404, detail="Start node not found")
    if target and not g.has_node(target):
        raise HTTPException(status_code=404, detail="Target node not found")
    r = bfs(g, start, target, max_depth)
    return r.to_dict()


@router.get("/astar")
def astar_pathway(start: str = Query(...), goal: str = Query(...)):
    g = get_graph()
    if g is None or not g.has_node(start):
        raise HTTPException(status_code=404, detail="Start node not found")
    if not g.has_node(goal):
        raise HTTPException(status_code=404, detail="Goal node not found")
    r = astar(g, start, goal, heuristic=zero_heuristic)
    return r.to_dict()
PYEOF_PLACEHOLDER = None