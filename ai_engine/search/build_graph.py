"""Build the career knowledge graph from processed/raw source data."""

from __future__ import annotations

import json
import math
import os
from typing import Optional

import pandas as pd

from .graph import CareerKnowledgeGraph

BASE = os.path.join("datasets", "raw")
ONET_DIR = os.path.join(BASE, "onet", "db_31_1_csv")
ESCO_DIR = os.path.join(BASE, "esco")
PROCESSED = os.path.join("datasets", "processed")

# O*NET files required for graph construction
REQUIRED_ONET_FILES = [
    "occupation_data.csv",
    "essential_skills.csv",
    "transferable_skills.csv",
    "knowledge.csv",
    "abilities.csv",
    "work_styles.csv",
    "career_interest_types.csv",
    "specific_interest_areas.csv",
    "education.csv",
    "training_and_experience.csv",
]

# O*NET file that is optional: graph construction continues without it
OPTIONAL_ONET_FILES = ["software_skills.csv"]

# ESCO files required for graph construction
REQUIRED_ESCO_FILES = [
    "occupations_en.csv",
    "skills_en.csv",
    "occupationSkillRelations_en.csv",
    "ISCOGroups_en.csv",
    "broaderRelationsOccPillar_en.csv",
]

# ESCO file that is optional
OPTIONAL_ESCO_FILES = ["broaderRelationsSkillPillar_en.csv"]


def _clean(value) -> Optional[str]:
    """Clean and validate a raw CSV cell value.

    Returns None for pandas NA, None, NaN, empty strings, and whitespace-only
    strings. Never converts missing values into strings such as "<NA>".
    Otherwise returns the stripped string.
    """
    if pd.isna(value):
        return None
    if isinstance(value, str):
        stripped = value.strip()
        if stripped == "":
            return None
        return stripped
    return str(value).strip()


def _read(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path, dtype=str, keep_default_na=True)


def _require_file(path: str) -> str:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required dataset file not found: {path}")
    return path


def _require_columns(df: pd.DataFrame, required: list[str], filename: str) -> None:
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"{filename} is missing required columns: {missing}")


def _read_required(path: str, required: list[str], filename: str) -> pd.DataFrame:
    _require_file(path)
    df = pd.read_csv(path, dtype=str, keep_default_na=True)
    _require_columns(df, required, filename)
    return df


def _add_job(
    graph: CareerKnowledgeGraph,
    code: str,
    title: str,
    source: str,
    version: str,
) -> Optional[str]:
    code = _clean(code)
    title = _clean(title)
    if code is None or title is None:
        return None
    node_id = f"{source}:{code}"
    graph.add_node(node_id, "Career", title, source, code, f"source:v{version}")
    return node_id


def _is_valid_confidence(confidence_raw) -> Optional[float]:
    """Validate a confidence value.

    Returns the numeric confidence if it is finite and >= 85, otherwise None.
    """
    if confidence_raw is None:
        return None
    try:
        confidence = float(confidence_raw)
    except (ValueError, TypeError):
        return None
    if not math.isfinite(confidence) or confidence < 85:
        return None
    return confidence


def _process_mappings(
    graph: CareerKnowledgeGraph, mappings_path: str
) -> tuple[int, int]:
    """Process cross-dataset occupation mappings.

    Returns (verified_count, excluded_count). A mapping is verified only when
    its valid edge is successfully created. Non-auto mappings, missing IDs,
    invalid/non-finite/below-threshold confidence, and mappings referencing
    nonexistent graph nodes are all counted as excluded.
    """
    verified = 0
    excluded = 0
    if not os.path.exists(mappings_path):
        return verified, excluded

    mappings = pd.read_csv(mappings_path, dtype=str)
    for _, row in mappings.iterrows():
        if str(row.get("status")) != "auto":
            excluded += 1
            continue
        onet_id_raw = _clean(row.get("onet_id"))
        esco_id_raw = _clean(row.get("esco_id"))
        confidence_raw = _clean(row.get("confidence"))
        if onet_id_raw is None or esco_id_raw is None or confidence_raw is None:
            excluded += 1
            continue
        confidence = _is_valid_confidence(confidence_raw)
        if confidence is None:
            excluded += 1
            continue
        onet_id = f"ONET:{onet_id_raw}"
        esco_id = f"ESCO:{esco_id_raw}"
        if not graph.has_node(onet_id) or not graph.has_node(esco_id):
            excluded += 1
            continue
        graph.add_edge(
            onet_id,
            esco_id,
            "same_as_verified",
            weight=0.0,
            provenance=f"mapping:confidence={confidence}",
            metadata={
                "mappingStatus": "auto",
                "confidence": str(confidence),
                "onet_id": onet_id_raw,
                "esco_id": esco_id_raw,
            },
        )
        verified += 1
    return verified, excluded


def build_graph() -> tuple[CareerKnowledgeGraph, dict]:
    graph = CareerKnowledgeGraph()
    skipped_missing_career = 0

    # O*NET occupations
    onet_jobs = _read_required(
        os.path.join(ONET_DIR, "occupation_data.csv"),
        ["O*NET-SOC Code", "Title"],
        "occupation_data.csv",
    )
    for _, row in onet_jobs.iterrows():
        _add_job(graph, row["O*NET-SOC Code"], row["Title"], "ONET", "31.1")

    # O*NET skill/interest/knowledge/ability/work-style elements
    onet_inputs = [
        ("essential_skills.csv", "Skill"),
        ("transferable_skills.csv", "Skill"),
        ("software_skills.csv", "Skill"),
        ("knowledge.csv", "Knowledge"),
        ("abilities.csv", "Ability"),
        ("work_styles.csv", "WorkStyle"),
        ("career_interest_types.csv", "Interest"),
        ("specific_interest_areas.csv", "Interest"),
    ]
    for filename, node_type in onet_inputs:
        path = os.path.join(ONET_DIR, filename)
        if not os.path.exists(path):
            continue
        df = _read(path)
        required = ["O*NET-SOC Code", "Element ID", "Element Name"]
        _require_columns(df, required, filename)
        relation_map = {
            "Skill": "supports_career",
            "Knowledge": "supports_knowledge",
            "Ability": "supports_ability",
            "WorkStyle": "work_style",
            "Interest": "interests",
        }
        for _, row in df.iterrows():
            code = _clean(row.get("O*NET-SOC Code"))
            element_id = _clean(row.get("Element ID"))
            if code is None or element_id is None:
                skipped_missing_career += 1
                continue
            career_id = f"ONET:{code}"
            if not graph.has_node(career_id):
                skipped_missing_career += 1
                continue
            element_label = _clean(row.get("Element Name")) or element_id
            eid = f"ONET:{element_id}"
            graph.add_node(eid, node_type, element_label, "ONET", element_id, "source:v31.1")
            graph.add_edge(eid, career_id, relation_map[node_type], provenance="source:v31.1")

    # O*NET education/training categories as qualification nodes
    for filename in ["education.csv", "training_and_experience.csv"]:
        df = _read_required(
            os.path.join(ONET_DIR, filename),
            ["O*NET-SOC Code", "Category"],
            filename,
        )
        for _, row in df.iterrows():
            code = _clean(row.get("O*NET-SOC Code"))
            category = _clean(row.get("Category"))
            if code is None or category is None:
                skipped_missing_career += 1
                continue
            career_id = f"ONET:{code}"
            if not graph.has_node(career_id):
                skipped_missing_career += 1
                continue
            qid = f"ONET:edu:{category}"
            graph.add_node(qid, "Qualification", f"Education/Experience Level {category}", "ONET", category, "source:v31.1")
            graph.add_edge(qid, career_id, "supports_career", provenance="source:v31.1")

    # ESCO occupations and skills
    esco_occ = _read_required(
        os.path.join(ESCO_DIR, "occupations_en.csv"),
        ["conceptUri", "preferredLabel"],
        "occupations_en.csv",
    )
    esco_skills = _read_required(
        os.path.join(ESCO_DIR, "skills_en.csv"),
        ["conceptUri", "preferredLabel"],
        "skills_en.csv",
    )
    esco_relations = _read_required(
        os.path.join(ESCO_DIR, "occupationSkillRelations_en.csv"),
        ["occupationUri", "skillUri", "relationType"],
        "occupationSkillRelations_en.csv",
    )
    esco_isco = _read_required(
        os.path.join(ESCO_DIR, "ISCOGroups_en.csv"),
        ["conceptUri", "preferredLabel"],
        "ISCOGroups_en.csv",
    )
    esco_broader_path = os.path.join(ESCO_DIR, "broaderRelationsOccPillar_en.csv")
    esco_broader = _read_required(
        esco_broader_path,
        ["conceptUri", "broaderUri"],
        "broaderRelationsOccPillar_en.csv",
    )

    # Build a consistent URI -> node ID mapping for ALL ESCO entities.
    # All ESCO nodes use the ESCO: prefix so broader-domain relations resolve correctly.
    esco_uri_to_node: dict[str, str] = {}

    for _, row in esco_occ.iterrows():
        uri = _clean(row["conceptUri"])
        if uri:
            node_id = f"ESCO:{uri}"
            esco_uri_to_node[uri] = node_id
            _add_job(graph, uri, row["preferredLabel"], "ESCO", "1.2.1")

    for _, row in esco_skills.iterrows():
        uri = _clean(row["conceptUri"])
        label = _clean(row["preferredLabel"])
        if uri:
            node_id = f"ESCO:{uri}"
            esco_uri_to_node[uri] = node_id
            graph.add_node(node_id, "Skill", label or uri, "ESCO", uri, "source:v1.2.1")

    for _, row in esco_isco.iterrows():
        uri = _clean(row["conceptUri"])
        label = _clean(row["preferredLabel"])
        if uri:
            node_id = f"ESCO:{uri}"
            esco_uri_to_node[uri] = node_id
            graph.add_node(node_id, "CareerDomain", label or uri, "ESCO", uri, "source:v1.2.1")

    for _, row in esco_relations.iterrows():
        occ_uri = _clean(row["occupationUri"])
        skill_uri = _clean(row["skillUri"])
        relation_type = _clean(row["relationType"])
        if occ_uri is None or skill_uri is None or relation_type is None:
            skipped_missing_career += 1
            continue
        occ_id = esco_uri_to_node.get(occ_uri)
        skill_id = esco_uri_to_node.get(skill_uri)
        if occ_id is None or skill_id is None:
            skipped_missing_career += 1
            continue
        if not graph.has_node(occ_id) or not graph.has_node(skill_id):
            skipped_missing_career += 1
            continue
        graph.add_edge(
            skill_id,
            occ_id,
            "supports_career",
            provenance="source:v1.2.1",
            metadata={"esco_relationType": relation_type},
        )

    # ESCO broader-domain relations: resolve unprefixed URIs to ESCO: prefixed node IDs.
    for _, row in esco_broader.iterrows():
        source_uri = _clean(row["conceptUri"])
        target_uri = _clean(row["broaderUri"])
        if source_uri is None or target_uri is None:
            continue
        source_id = esco_uri_to_node.get(source_uri)
        target_id = esco_uri_to_node.get(target_uri)
        if source_id is None or target_id is None:
            continue
        graph.add_edge(source_id, target_id, "broader_domain", provenance="source:v1.2.1")

    # Cross-dataset verified mappings (>=85 confidence) create a sameAs edge.
    mappings_path = os.path.join(PROCESSED, "occupation_mappings.csv")
    verified_mappings, excluded_mappings = _process_mappings(graph, mappings_path)

    return graph, {
        "verified_mappings": verified_mappings,
        "excluded_mappings": excluded_mappings,
    }


def main() -> None:
    os.makedirs(PROCESSED, exist_ok=True)
    graph, mapping_stats = build_graph()
    if not graph.validate():
        raise RuntimeError("Graph validation failed.")
    stats = graph.stats()
    esco_relation_types = {}
    broader_edges_created = 0
    for edge in graph.all_edges():
        if edge.provenance == "source:v1.2.1" and "esco_relationType" in edge.metadata:
            value = edge.metadata["esco_relationType"]
            esco_relation_types[value] = esco_relation_types.get(value, 0) + 1
        if edge.relation == "broader_domain":
            broader_edges_created += 1
    stats["esco_skill_relation_types"] = esco_relation_types
    stats["esco_broader_domain_edges"] = broader_edges_created
    stats["verified_mappings"] = mapping_stats["verified_mappings"]
    stats["excluded_mappings"] = mapping_stats["excluded_mappings"]
    stats["validation"] = "ok"
    with open(os.path.join(PROCESSED, "career_graph.json"), "w", encoding="utf-8") as f:
        json.dump(graph.to_dict(), f, ensure_ascii=False, indent=2)
    with open(os.path.join(PROCESSED, "graph_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
