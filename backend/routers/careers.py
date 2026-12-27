from fastapi import APIRouter, HTTPException, Query

from backend.services.graph_service import get_graph

router = APIRouter(prefix="/api/careers", tags=["careers"])


def _career_detail(g, cid):
    node = g.get_node(cid)
    if node is None or node.type != "Career":
        return None
    dims = {"skills": [], "knowledge": [], "abilities": [], "interests": [], "work_styles": [], "qualifications": [], "domains": []}
    for src in g.get_incoming(cid):
        n = g.get_node(src)
        if n is None:
            continue
        rel = None
        for e in g.all_edges():
            if e.source == src and e.target == cid:
                rel = e.relation
                break
        if rel == "supports_career" and n.type == "Skill":
            dims["skills"].append({"id": n.id, "label": n.label, "source": n.source})
        elif rel == "supports_knowledge":
            dims["knowledge"].append({"id": n.id, "label": n.label, "source": n.source})
        elif rel == "supports_ability":
            dims["abilities"].append({"id": n.id, "label": n.label, "source": n.source})
        elif rel == "interests":
            dims["interests"].append({"id": n.id, "label": n.label, "source": n.source})
        elif rel == "work_style":
            dims["work_styles"].append({"id": n.id, "label": n.label, "source": n.source})
        elif n.type == "Qualification":
            dims["qualifications"].append({"id": n.id, "label": n.label, "source": n.source})
        elif n.type == "CareerDomain":
            dims["domains"].append({"id": n.id, "label": n.label, "source": n.source})
    return {
        "id": node.id,
        "title": node.label,
        "source": node.source,
        "source_id": node.source_id,
        "provenance": node.provenance,
        **dims,
    }


@router.get("")
def list_careers(q: str = "", source: str = "", skip: int = 0, limit: int = 20):
    g = get_graph()
    if g is None:
        return {"items": [], "total": 0}
    items = []
    for n in g.all_nodes():
        if n.type != "Career":
            continue
        if source and n.source.upper() != source.upper():
            continue
        if q and q.lower() not in n.label.lower():
            continue
        items.append({"id": n.id, "title": n.label, "source": n.source, "source_id": n.source_id})
    total = len(items)
    return {"items": items[skip:skip+limit], "total": total, "skip": skip, "limit": limit}


@router.get("/search")
def search_careers(q: str = "", source: str = "", skip: int = 0, limit: int = 20):
    return list_careers(q=q, source=source, skip=skip, limit=limit)


@router.get("/{career_id}")
def get_career(career_id: str):
    g = get_graph()
    if g is None:
        raise HTTPException(status_code=503, detail="Graph not available")
    detail = _career_detail(g, career_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Career not found")
    return detail
PYEOF_PLACEHOLDER = None