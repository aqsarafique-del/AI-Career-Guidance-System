# Recommendation Engine — AI Career Guidance System

## Overview
Explainable career recommendation built on the existing CareerKnowledgeGraph
(Milestone 5). No separate career database; reuses graph nodes/edges.

## Inputs (RecommendationProfile)
interests, skills, knowledge, abilities, work_styles, education_level,
preferred_source — all optional.

## Scoring formula
Baseline weights: skills 0.30, interests 0.25, knowledge 0.15, abilities 0.10,
work_styles 0.10, education 0.10.

Only dimensions actually provided by the student are included. Active weights
are renormalized to sum to 1.0:

score = sum(w_i * match_i) / sum(w_i) over active dimensions

where match_i = |matched| / |profile dimension| (0.0 if career has none).
Empty profile -> 0.0. Score clamped to [0,1].

Skill matching: matched = profile ∩ career skills; missing essential = career
skills \ profile skills, excluding optional (ESCO relationType == optional).

## Output (RecommendationResult)
career_id, career_title, source, source_id, provenance, score, matched_interests,
matched_skills, missing_essential_skills, optional_skills, matched_knowledge,
matched_abilities, matched_work_styles, education_compatible, explanation,
optional pathway.

## BFS/A* integration
- BFS: shortest path by edge count from a start node to a recommended career.
- A*: minimum graph-cost path. Edge weights are graph costs, not real money/time.
Pathways optional; None if unreachable. Suitability score != path cost.

## Limitations
- Heuristic quality depends on graph data; mostly unweighted graph.
- No invented costs or career records.
- Fuzzy matching not used; only exact normalized label/id matching.

## Tests
pytest tests -q  (98 passed)
PYEOF