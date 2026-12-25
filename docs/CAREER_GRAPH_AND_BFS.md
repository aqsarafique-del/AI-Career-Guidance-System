# Career Knowledge Graph and BFS

## Graph structure
`ai_engine/search/graph.py` implements a directed typed graph with node provenance. Nodes include Career, Skill, Knowledge, Ability, WorkStyle, Interest, Qualification, and CareerDomain. Edges carry a relation, optional weight, provenance, and metadata.

Example relationships: Interest -> Career, Skill -> Career, Qualification -> Career, Career -> CareerDomain (ESCO broader relations).

## Dataset integration
`ai_engine/search/build_graph.py` builds the graph from raw O*NET v31.1 and ESCO v1.2.1 files (read-only). It creates career nodes from both datasets, skill/knowledge/ability/work-style/interest/qualification nodes from O*NET element data, ESCO skills and ISCO career domains, and verified cross-dataset `same_as_verified` edges for mappings with confidence >=85. Uncertain mappings remain in the review CSV and are not merged.

### Required vs optional files
Required O*NET files: occupation_data, essential_skills, transferable_skills, knowledge, abilities, work_styles, career_interest_types, specific_interest_areas, education, training_and_experience.
Optional O*NET file: software_skills.csv (graph construction continues if absent).
Required ESCO files: occupations_en, skills_en, occupationSkillRelations_en, ISCOGroups_en, broaderRelationsOccPillar_en.
Optional ESCO file: broaderRelationsSkillPillar_en.

All ESCO node IDs use the `ESCO:` prefix consistently (occupations, skills, ISCO career domains) so broader-domain relations resolve correctly.

## Validation and statistics
`CareerKnowledgeGraph.validate()` is O(V + E): it checks edge endpoints, adjacency/incoming key sets match node IDs, every adjacency/incoming entry references a valid node, every adjacency/incoming entry corresponds to an actual edge, and edge weights are finite numeric values. `stats()` classifies nodes in one pass: isolated, source (outgoing only), sink (incoming only), connected (both). `disconnected_nodes` remains as an alias for isolated nodes.

The full graph is written to `datasets/processed/career_graph.json` (generated, git-ignored) and `graph_stats.json`. Regenerate with:
```
python -m ai_engine.search.build_graph
```

## Missing value handling
`_clean()` rejects pandas NaN, None, empty strings, and whitespace-only strings. It strips surrounding whitespace. Applied consistently to all CSV cell values used for node IDs, titles, labels, categories, and mapping fields.

## ESCO relationship preservation
ESCO `occupationSkillRelations_en.csv` relation types are preserved in edge metadata as `esco_relationType`. Current build reports 67,600 essential and 58,451 optional relations. Broader-domain relations use `ESCO:`-prefixed IDs for both source and target.

## Mapping confidence validation
Automatic cross-dataset mappings create `same_as_verified` edges only when `status == "auto"` AND confidence is numeric, finite, and >= 85. Below-threshold or invalid confidence values are excluded.

## BFS
`ai_engine/search/bfs.py` implements FIFO BFS with visited set, parents, depths, optional max depth, and structured `BFSResult` (path, traversal order, visited count, path length, depth, error). It is optimal for unweighted shortest paths by edge count. `max_depth` must be a non-negative integer.

Pseudocode:
```
BFS(graph, start, target=None, max_depth=None):
  queue <- [start]; visited <- {start}; parents <- {start: None}
  while queue not empty:
    current <- dequeue(queue)
    if current == target: return reconstruct(path)
    if max_depth is not None and depth[current] >= max_depth: continue
    for neighbor in graph.neighbors(current):
      if neighbor not in visited:
        visited.add(neighbor); parents[neighbor] = current
        enqueue(queue, neighbor)
```

Complexity: O(V + E) time and O(V) space for the traversal structures.

## Actual statistics
Generated from the full graph build:
- Nodes: 18,950
- Edges: 326,112
- Careers: 4,055 (ONET + ESCO)
- Skills: 14,108
- CareerDomains: 619
- Interests: 50
- Knowledge: 33
- Ability: 52
- WorkStyle: 21
- Qualification: 12
- 168 verified cross-dataset sameAs edges
- 0 excluded mappings (all auto mappings pass confidence >= 85)
- ESCO skill relations: 67,600 essential, 58,451 optional
- ESCO broader-domain edges: 3,648
- Node roles: 556 isolated, 13,823 source, 766 sink, 3,805 connected
- BFS multi-step example: `Realistic (ONET:1.B.1.a)` → `Marketing Managers (ONET:11-2021.00)` → `ESCO marketing manager`, path length 2, 925 visited nodes.

## Tests
`tests/test_graph_bfs.py` covers graph operations, validation inconsistencies, BFS shortest path, cycles, disconnected nodes, max depth, invalid start, invalid max depth, start==target, directed edges, multiple path lengths, node-role statistics, ESCO relation metadata, ESCO broader domain edges, actual multi-step interest-to-career path, missing value handling, mapping confidence validation, and integration with the generated graph. Current suite: 36 passed.

## Backend
No FastAPI backend exists yet; this milestone intentionally does not add one. API endpoints for graph statistics/pathways will be added in the backend milestone.

## Limitations
- O*NET/ESCO do not supply explicit subject-to-career or qualification-to-career progressions; those remain curated/missing.
- ESCO skill relations and O*NET element data are at different granularities; graph uses direct source links and does not invent cross-domain equivalences.
- Full graph JSON is large and excluded from Git; regenerate after dataset changes.