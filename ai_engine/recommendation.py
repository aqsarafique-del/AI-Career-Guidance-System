"""Explainable career recommendation engine.

Reuses the existing CareerKnowledgeGraph (Milestone 5) and search modules
(Milestones 5-6). Does not introduce a separate career database.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

from .search.graph import CareerKnowledgeGraph, GraphNode

BASE_WEIGHTS: Dict[str, float] = {
    "skills": 0.30,
    "interests": 0.25,
    "knowledge": 0.15,
    "abilities": 0.10,
    "work_styles": 0.10,
    "education": 0.10,
}

DIMENSION_TO_NODE_TYPE: Dict[str, str] = {
    "interests": "Interest",
    "skills": "Skill",
    "knowledge": "Knowledge",
    "abilities": "Ability",
    "work_styles": "WorkStyle",
}

DIMENSION_TO_EDGE_RELATION: Dict[str, str] = {
    "interests": "interests",
    "skills": "supports_career",
    "knowledge": "supports_knowledge",
    "abilities": "supports_ability",
    "work_styles": "work_style",
}


def _norm(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).strip().lower().split())


def _norm_list(values: Optional[List[Any]]) -> List[str]:
    if not values:
        return []
    seen: Set[str] = set()
    out: List[str] = []
    for v in values:
        n = _norm(v)
        if n and n not in seen:
            seen.add(n)
            out.append(n)
    return out


@dataclass
class RecommendationProfile:
    interests: List[str] = field(default_factory=list)
    skills: List[str] = field(default_factory=list)
    knowledge: List[str] = field(default_factory=list)
    abilities: List[str] = field(default_factory=list)
    work_styles: List[str] = field(default_factory=list)
    education_level: Optional[str] = None
    preferred_source: Optional[str] = None

    def __post_init__(self) -> None:
        self.interests = _norm_list(self.interests)
        self.skills = _norm_list(self.skills)
        self.knowledge = _norm_list(self.knowledge)
        self.abilities = _norm_list(self.abilities)
        self.work_styles = _norm_list(self.work_styles)
        if self.education_level is not None:
            n = _norm(self.education_level)
            self.education_level = n if n else None
        if self.preferred_source is not None:
            n = _norm(self.preferred_source).upper()
            self.preferred_source = n if n else None

    def is_empty(self) -> bool:
        return not (self.interests or self.skills or self.knowledge
                    or self.abilities or self.work_styles or self.education_level)

    def active_dimensions(self) -> List[str]:
        dims = []
        if self.skills:
            dims.append("skills")
        if self.interests:
            dims.append("interests")
        if self.knowledge:
            dims.append("knowledge")
        if self.abilities:
            dims.append("abilities")
        if self.work_styles:
            dims.append("work_styles")
        if self.education_level:
            dims.append("education")
        return dims


@dataclass
class MatchedItem:
    id: str
    label: str
    source: str
    provenance: str = "source"


@dataclass
class RecommendationResult:
    career_id: str
    career_title: str
    source: str
    source_id: str
    provenance: str
    score: float
    matched_interests: List[MatchedItem] = field(default_factory=list)
    matched_skills: List[MatchedItem] = field(default_factory=list)
    missing_essential_skills: List[MatchedItem] = field(default_factory=list)
    optional_skills: List[MatchedItem] = field(default_factory=list)
    matched_knowledge: List[MatchedItem] = field(default_factory=list)
    matched_abilities: List[MatchedItem] = field(default_factory=list)
    matched_work_styles: List[MatchedItem] = field(default_factory=list)
    education_compatible: Optional[bool] = None
    explanation: str = ""
    pathway: Optional[Dict[str, List[str]]] = None

    def to_dict(self) -> dict:
        def conv(items):
            return [{"id": i.id, "label": i.label, "source": i.source,
                     "provenance": i.provenance} for i in items]
        return {
            "career_id": self.career_id,
            "career_title": self.career_title,
            "source": self.source,
            "source_id": self.source_id,
            "provenance": self.provenance,
            "score": self.score,
            "matched_interests": conv(self.matched_interests),
            "matched_skills": conv(self.matched_skills),
            "missing_essential_skills": conv(self.missing_essential_skills),
            "optional_skills": conv(self.optional_skills),
            "matched_knowledge": conv(self.matched_knowledge),
            "matched_abilities": conv(self.matched_abilities),
            "matched_work_styles": conv(self.matched_work_styles),
            "education_compatible": self.education_compatible,
            "explanation": self.explanation,
            "pathway": self.pathway,
        }


@dataclass
class RecommendationReport:
    profile: RecommendationProfile
    results: List[RecommendationResult] = field(default_factory=list)
    unknown_inputs: Dict[str, List[str]] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "profile": {
                "interests": self.profile.interests,
                "skills": self.profile.skills,
                "knowledge": self.profile.knowledge,
                "abilities": self.profile.abilities,
                "work_styles": self.profile.work_styles,
                "education_level": self.profile.education_level,
                "preferred_source": self.profile.preferred_source,
            },
            "unknown_inputs": self.unknown_inputs,
            "results": [r.to_dict() for r in self.results],
        }


class RecommendationEngine:
    def __init__(self, graph: CareerKnowledgeGraph) -> None:
        self.graph = graph
        self._career_nodes: List[GraphNode] = [
            n for n in graph.all_nodes() if n.type == "Career"
        ]
        self._node_by_norm: Dict[str, GraphNode] = {}
        self._node_by_id: Dict[str, GraphNode] = {}
        for n in graph.all_nodes():
            self._node_by_id[n.id] = n
            self._node_by_norm.setdefault(_norm(n.label), n)
            self._node_by_norm.setdefault(_norm(n.id), n)
            self._node_by_norm.setdefault(_norm(n.source_id), n)

        self._edge_meta: Dict[Tuple[str, str], dict] = {}
        for e in graph.all_edges():
            self._edge_meta[(e.source, e.target)] = e.metadata or {}

        # Precompute edge relation index: (source, target) -> relation (one pass)
        self._edge_relation: Dict[Tuple[str, str], str] = {}
        for e in graph.all_edges():
            self._edge_relation[(e.source, e.target)] = e.relation

        self._career_dims: Dict[str, Dict[str, List[str]]] = {}
        for career in self._career_nodes:
            dims: Dict[str, List[str]] = {d: [] for d in DIMENSION_TO_NODE_TYPE}
            dims["education"] = []
            for src in graph.get_incoming(career.id):
                node = graph.get_node(src)
                if node is None:
                    continue
                rel = self._edge_relation.get((src, career.id))
                for dim, ntype in DIMENSION_TO_NODE_TYPE.items():
                    if node.type == ntype and rel == DIMENSION_TO_EDGE_RELATION[dim]:
                        dims[dim].append(src)
            for src in graph.get_incoming(career.id):
                node = graph.get_node(src)
                if node is not None and node.type == "Qualification":
                    rel = self._edge_relation.get((src, career.id))
                    if rel == "supports_career":
                        dims["education"].append(src)
            self._career_dims[career.id] = dims

    def _resolve_inputs(self, profile: RecommendationProfile) -> Tuple[Dict[str, Set[str]], Dict[str, List[str]]]:
        resolved: Dict[str, Set[str]] = {d: set() for d in DIMENSION_TO_NODE_TYPE}
        resolved["education"] = set()
        unknown: Dict[str, List[str]] = {d: [] for d in ["interests", "skills", "knowledge", "abilities", "work_styles", "education"]}

        def resolve_one(val: str, expected_type: Optional[str]) -> Optional[str]:
            n = self._node_by_norm.get(val)
            if n is None:
                n = self._node_by_id.get(val)
            if n is None:
                return None
            if expected_type is not None and n.type != expected_type:
                return None
            return n.id

        for dim in ["interests", "skills", "knowledge", "abilities", "work_styles"]:
            ntype = DIMENSION_TO_NODE_TYPE[dim]
            for val in getattr(profile, dim):
                nid = resolve_one(val, ntype)
                if nid is None:
                    unknown[dim].append(val)
                else:
                    resolved[dim].add(nid)

        if profile.education_level:
            found = False
            for qid, node in self._node_by_id.items():
                if node.type == "Qualification" and _norm(node.label) == profile.education_level:
                    resolved["education"].add(qid)
                    found = True
            if not found:
                for qid, node in self._node_by_id.items():
                    if node.type == "Qualification" and _norm(node.source_id) == profile.education_level:
                        resolved["education"].add(qid)
                        found = True
            if not found:
                unknown["education"].append(profile.education_level)

        unknown = {k: v for k, v in unknown.items() if v}
        return resolved, unknown

    def _skill_category(self, node_id: str, career_id: str) -> str:
        meta = self._edge_meta.get((node_id, career_id), {})
        if meta.get("esco_relationType") == "optional":
            return "optional"
        if meta.get("transferable") is True or meta.get("skill_type") == "transferable":
            return "transferable"
        return "essential"

    def recommend(self, profile: RecommendationProfile,
                 include_pathways: bool = False,
                 bfs_start: Optional[str] = None,
                 astar_start: Optional[str] = None) -> RecommendationReport:
        if isinstance(profile, dict):
            profile = RecommendationProfile(**profile)

        resolved, unknown = self._resolve_inputs(profile)

        results: List[RecommendationResult] = []
        for career in self._career_nodes:
            if profile.preferred_source and career.source.upper() != profile.preferred_source:
                continue
            dims = self._career_dims[career.id]
            career_skill_set = set(dims["skills"])
            matched_skills = resolved["skills"] & career_skill_set
            missing_skill_ids = career_skill_set - resolved["skills"]

            matched_interests = resolved["interests"] & set(dims["interests"])
            matched_knowledge = resolved["knowledge"] & set(dims["knowledge"])
            matched_abilities = resolved["abilities"] & set(dims["abilities"])
            matched_work = resolved["work_styles"] & set(dims["work_styles"])
            edu_compat = None
            if profile.education_level:
                edu_compat = bool(resolved["education"] & set(dims["education"]))
                if not resolved["education"]:
                    edu_compat = False

            missing_essential = []
            optional_skills = []
            for sid in missing_skill_ids:
                cat = self._skill_category(sid, career.id)
                node = self.graph.get_node(sid)
                item = MatchedItem(id=sid, label=node.label if node else sid,
                                   source=node.source if node else "", provenance=node.provenance if node else "source")
                if cat == "optional":
                    optional_skills.append(item)
                else:
                    missing_essential.append(item)

            def to_items(ids: Set[str]) -> List[MatchedItem]:
                out = []
                for nid in sorted(ids):
                    node = self.graph.get_node(nid)
                    out.append(MatchedItem(id=nid, label=node.label if node else nid,
                                          source=node.source if node else "", provenance=node.provenance if node else "source"))
                return out

            # dimension match ratios
            skill_match = (len(matched_skills) / len(profile.skills)) if profile.skills else None
            interest_match = (len(matched_interests) / len(profile.interests)) if profile.interests else None
            knowledge_match = (len(matched_knowledge) / len(profile.knowledge)) if profile.knowledge else None
            ability_match = (len(matched_abilities) / len(profile.abilities)) if profile.abilities else None
            work_match = (len(matched_work) / len(profile.work_styles)) if profile.work_styles else None
            edu_match = None
            if profile.education_level:
                edu_match = 1.0 if edu_compat else 0.0

            # active weights renormalization
            values: List[Tuple[float, float]] = []
            if profile.skills:
                values.append((BASE_WEIGHTS["skills"], skill_match if skill_match is not None else 0.0))
            if profile.interests:
                values.append((BASE_WEIGHTS["interests"], interest_match if interest_match is not None else 0.0))
            if profile.knowledge:
                values.append((BASE_WEIGHTS["knowledge"], knowledge_match if knowledge_match is not None else 0.0))
            if profile.abilities:
                values.append((BASE_WEIGHTS["abilities"], ability_match if ability_match is not None else 0.0))
            if profile.work_styles:
                values.append((BASE_WEIGHTS["work_styles"], work_match if work_match is not None else 0.0))
            if profile.education_level:
                values.append((BASE_WEIGHTS["education"], edu_match if edu_match is not None else 0.0))

            if not values or profile.is_empty():
                score = 0.0
            else:
                total_w = sum(w for w, _ in values)
                if total_w <= 0:
                    score = 0.0
                else:
                    score = sum(w * v for w, v in values) / total_w

            if not math.isfinite(score):
                score = 0.0
            score = max(0.0, min(1.0, score))

            pathway = None
            if include_pathways:
                pathway = self._pathway(career.id, bfs_start, astar_start)

            explanation = self._explain(career.label, matched_skills, missing_essential,
                                      matched_interests, matched_knowledge, matched_abilities,
                                      matched_work, edu_compat, profile)

            results.append(RecommendationResult(
                career_id=career.id,
                career_title=career.label,
                source=career.source,
                source_id=career.source_id,
                provenance=career.provenance,
                score=score,
                matched_interests=to_items(matched_interests),
                matched_skills=to_items(matched_skills),
                missing_essential_skills=sorted(missing_essential, key=lambda x: (x.source, x.id, x.label)),
                optional_skills=sorted(optional_skills, key=lambda x: (x.source, x.id, x.label)),
                matched_knowledge=to_items(matched_knowledge),
                matched_abilities=to_items(matched_abilities),
                matched_work_styles=to_items(matched_work),
                education_compatible=edu_compat,
                explanation=explanation,
                pathway=pathway,
            ))

        results.sort(key=lambda r: (-r.score, r.source, r.source_id, r.career_title))

        return RecommendationReport(profile=profile, results=results, unknown_inputs=unknown)

    def _explain(self, title, matched_skills, missing_essential, matched_interests,
                 matched_knowledge, matched_abilities, matched_work, edu_compat, profile) -> str:
        parts = []
        if profile.skills:
            parts.append(f"Matched {len(matched_skills)}/{len(profile.skills)} skills")
        if profile.interests:
            parts.append(f"{len(matched_interests)}/{len(profile.interests)} interests")
        if profile.knowledge:
            parts.append(f"{len(matched_knowledge)}/{len(profile.knowledge)} knowledge")
        if profile.abilities:
            parts.append(f"{len(matched_abilities)}/{len(profile.abilities)} abilities")
        if profile.work_styles:
            parts.append(f"{len(matched_work)}/{len(profile.work_styles)} work styles")
        if profile.education_level:
            parts.append("education compatible" if edu_compat else "education not compatible")
        if missing_essential:
            parts.append(f"{len(missing_essential)} missing essential skill(s)")
        if not parts:
            return f"{title}: no profile dimensions provided; score 0.0."
        return f"{title}: " + "; ".join(parts) + "."

    def _pathway(self, career_id, bfs_start, astar_start):
        from .search.bfs import bfs
        from .search.astar import astar
        from .search.heuristics import zero_heuristic
        out = None
        if bfs_start and self.graph.has_node(bfs_start):
            r = bfs(self.graph, bfs_start, career_id)
            if r.found:
                out = {"bfs": r.path}
        if astar_start and self.graph.has_node(astar_start):
            r = astar(self.graph, astar_start, career_id, heuristic=zero_heuristic)
            if r.found:
                if out is None:
                    out = {}
                out["astar"] = r.path
        return out


def recommend(graph, profile, **kwargs) -> RecommendationReport:
    engine = RecommendationEngine(graph)
    if isinstance(profile, dict):
        profile = RecommendationProfile(**profile)
    return engine.recommend(profile, **kwargs)
