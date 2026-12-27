# A* Search Algorithm — AI Career Guidance System

## What A* search is

A* (A-star) is a best-first graph search algorithm that finds the lowest-cost
path from a start node to a goal node. It combines:

* **g(n)** — the actual accumulated cost from the start node to node n.
* **h(n)** — an estimated remaining cost from node n to the goal (heuristic).
* **f(n) = g(n) + h(n)** — the estimated total cost of the cheapest path from
  start to goal passing through n.

A* uses a priority queue (min-heap) ordered by f(n), expanding the node with
the lowest estimated total cost first. It tracks parent pointers to reconstruct
the final path and supports reopening nodes when a cheaper path is discovered.

## Why A* is used in this project

The project requires a genuine Artificial Intelligence search algorithm that
finds the **lowest-cost educational and skill-development pathway** from a
student's current profile to a selected career destination. A* is appropriate
because:

* It uses actual edge costs (g(n)), distinguishing cost from BFS's edge-count
  approach.
* It uses a heuristic (h(n)) to guide search toward promising nodes.
* With an admissible heuristic, it is guaranteed to find the minimum-cost path.
* It demonstrates an informed search algorithm, contrasting with BFS (uninformed).

## Difference between BFS and A*

| Aspect | BFS | A* |
|---|---|---|
| Search type | Uninformed (blind) | Informed (heuristic-guided) |
| Optimality | Shortest path by **edge count** in unweighted graphs | Shortest path by **total cost** in weighted graphs |
| Data structure | FIFO queue | Priority queue ordered by f(n) |
| Edge costs | Ignored (all edges equal) | Used as g(n) |
| Heuristic | None | h(n) guides exploration |
| Guarantee | Fewest edges | Minimum cost (with admissible h) |

BFS explores level by level and finds the path with the fewest edges. A*
explores by lowest estimated total cost and finds the minimum-cost path.

## Meaning of g(n), h(n), and f(n)

* **g(n)** — Actual cost accumulated from the start node to node n, computed by
  summing edge weights along the discovered path.
* **h(n)** — Estimated cost from node n to the goal. Must be non-negative and
  admissible (never overestimate the true remaining cost) for optimality.
* **f(n)** — Estimated total path cost through node n: f(n) = g(n) + h(n).

## How the priority queue works

The implementation uses Python's `heapq` module. Each queue entry is a tuple:

`(f_score, tie_breaker, node_id, g_score)`

The heap orders by f_score first, so the node with the lowest estimated total
cost is expanded next. The tie_breaker ensures stable ordering when f-scores
are equal. Stale heap entries (where a better g-score was found after the entry
was pushed) are skipped by comparing against the stored g-score.

### Initial priority

The initial heap entry uses `f(start) = g(start) + h(start) = 0 + h(start)`.
The heuristic value at the start is validated before insertion. This ensures
the priority queue is correctly ordered from the beginning.

## How A* finds a lowest-cost path

1. Initialize g(start) = 0, h(start) = heuristic(start), f(start) = g + h.
   Push start onto the heap with f(start).
2. Pop the node with the lowest f-score.
3. If it is the goal, reconstruct and return the path.
4. For each neighbor, look up the minimum edge weight via an O(1) adjacency
   lookup (precomputed at search start). Compute tentative_g = g(current) + weight.
5. If tentative_g improves the neighbor's g-score, update g, f, parent, and
   push the neighbor onto the heap (reopening if already expanded).
6. Repeat until the goal is found or the heap is empty (unreachable).

With an admissible heuristic, the first time the goal is popped from the heap,
its g-score is the minimum possible cost.

## Node reopening mechanism

A* tracks the best g-score at which each node was **expanded** (removed from the
heap, not just discovered). When a new path to an already-expanded node is found
with a strictly lower g-score, that node is **reopened** — it is added back to
the heap and expanded again, propagating the cheaper cost to its neighbors.

This handles inconsistent heuristics where a node is first expanded via a
suboptimal path, then a cheaper path is discovered later. The final path and
cost remain optimal as long as the heuristic is admissible.

Reopening is detected by comparing the current g-score against the g-score
recorded at the node's previous expansion. If `g_current < expanded_g[node]`,
the node is re-expanded.

## Heuristic design and assumptions

### Available graph data

The career knowledge graph (Milestone 5) is built from O*NET v31.1 and ESCO
v1.2.1. Nearly every edge has weight **1.0**; `same_as_verified` cross-dataset
mapping edges have weight **0.0**. There is no domain-specific cost model for
career transitions, educational progression, or skill acquisition in the source
data.

### Chosen heuristic: h(n) = 0 (zero heuristic)

Because no meaningful, data-backed cost model exists, the only safely admissible
heuristic is:

**h(n) = 0 for every node, including the goal.**

This is admissible because:
* All edge costs are non-negative, so 0 never overestimates the remaining cost.
* h(goal) = 0, as required.
* It is consistent (triangle inequality holds trivially).

With h(n) = 0, A* is equivalent to **Dijkstra's algorithm** (uniform-cost
search). It is guaranteed to find the minimum-cost path when one exists.

A `min_edge_cost_heuristic` is also provided for completeness. For the current
dataset (minimum edge weight = 0.0 because of same_as_verified edges), it
returns 0.0 for all non-goal nodes, degenerating to the zero heuristic.

### Heuristic validation

Every heuristic value is validated before use. The following are rejected:

* **None** — heuristic must return a numeric value.
* **Boolean** — not accepted as numeric.
* **Non-numeric** (strings, objects, etc.) — must be int or float.
* **NaN** — must be finite.
* **Positive or negative infinity** — must be finite.
* **Negative values** — heuristic must be non-negative.
* **h(goal) ≠ 0** — for goal-directed searches, the heuristic at the goal
  must be exactly 0.0.

Invalid heuristic values raise a `ValueError` with a descriptive message.

### Admissibility requirement

Custom heuristics **must be admissible** (never overestimate the true remaining
cost) to guarantee minimum-cost path optimality. Inconsistent heuristics
(where h(n) > cost(n,m) + h(m) for some edge) may cause node reopening but
still produce optimal results as long as admissibility holds.

### No invented costs

No career-transition costs, educational costs, or arbitrary heuristic values are
invented. All edge weights come directly from the source data (default 1.0) or
are explicitly set (same_as_verified = 0.0).

## Edge weight handling

### Efficient lookup

A* precomputes an O(1) edge-weight lookup at search start:

```
edge_lookup[source_id] = {target_id: min_weight}
```

This is built in a single O(E) pass over all edges. Multiple edges between the
same source and target are handled by using the **minimum** weight. This avoids
scanning all 326,112 edges for every neighbor lookup.

### Invalid edge weights

Edge weights are validated during lookup construction. Invalid weights
(negative, NaN, infinity, non-numeric) are collected in `invalid_edges` and
reported in the `AStarResult`. The search continues using only valid edges.

In normal usage, `graph.add_edge` already prevents invalid weights from being
added (Milestone 5 validation), so this is a defensive check for directly
manipulated graphs.

## Optimality guarantee

**Yes — with the zero heuristic, A* is guaranteed to find the minimum-cost
path** when one exists, because:

* All edge costs are non-negative.
* h(n) = 0 is admissible and consistent.
* A* reopens nodes when a cheaper path is discovered.

This is equivalent to Dijkstra's optimality guarantee. It does **not** mean the
path represents the "best real-world career" — it means the minimum total edge
weight in the graph, which is a structural property of the data, not a
scientifically validated career recommendation.

## Limitations of the current career graph

* The graph is essentially unweighted (most edges = 1.0), so cost differences
  are minimal. A* provides little practical advantage over BFS for this
  specific dataset until meaningful edge weights are introduced.
* O*NET and ESCO do not supply explicit subject-to-career or
  qualification-to-career progression costs. Those relationships, where present,
  are structural (weight 1.0) rather than cost-based.
* The zero heuristic makes A* equivalent to Dijkstra; no informed guidance is
  possible without a domain-specific admissible heuristic.
* A* finds the minimum-cost path in the graph, not the "best" career for a
  student. Suitability scoring is handled separately by the recommendation
  engine (future milestone).

## How to run tests and demonstrations

### Prerequisites

Activate the project virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Run the complete test suite

```powershell
python -m pytest tests -q
```

Milestone 5 (graph + BFS) and Milestone 6 (A*) tests must all pass.

### Run A* demonstration

```powershell
python -c "
from ai_engine.search.graph import CareerKnowledgeGraph
from ai_engine.search.astar import astar
from ai_engine.search.heuristics import zero_heuristic

g = CareerKnowledgeGraph()
for nid in ['S','A','G']:
    g.add_node(nid, 'Career', nid, 'TEST', nid)
g.add_edge('S','A','step', weight=1.0)
g.add_edge('A','G','step', weight=1.0)
g.add_edge('S','G','direct', weight=5.0)

result = astar(g, 'S', 'G', heuristic=zero_heuristic)
print('Found:', result.found)
print('Path:', result.path)
print('Total cost:', result.total_cost)
print('Expanded:', result.expanded_count)
"
```

Expected output:

```
Found: True
Path: ['S', 'A', 'G']
Total cost: 2.0
Expanded: 3
```

### Demonstrate with generated career graph

```powershell
python -m ai_engine.search.build_graph
python -c "
import json
from ai_engine.search.graph import CareerKnowledgeGraph
from ai_engine.search.astar import astar
from ai_engine.search.heuristics import zero_heuristic

g = CareerKnowledgeGraph()
d = json.load(open('datasets/processed/career_graph.json', encoding='utf-8'))
for n in d['nodes']:
    g.add_node(n['id'], n['type'], n['label'], n['source'], n['source_id'], n.get('provenance', ''))
for e in d['edges']:
    g.add_edge(e['source'], e['target'], e['relation'], e.get('weight', 1.0), e.get('provenance', ''), e.get('metadata', {}))

# Use a same_as_verified edge (weight 0.0) as a cheap A* path
for e in g.all_edges():
    if e.relation == 'same_as_verified':
        r = astar(g, e.source, e.target, heuristic=zero_heuristic)
        print('Found:', r.found, 'Path:', r.path, 'Cost:', r.total_cost)
        break
"
```

## Files

* `ai_engine/search/heuristics.py` — zero_heuristic, min_edge_cost_heuristic, DEFAULT_HEURISTIC, _validate_heuristic_value
* `ai_engine/search/astar.py` — astar(), AStarResult, _build_edge_lookup
* `tests/test_astar.py` — 42 A* and heuristic tests
* `docs/ASTAR_SEARCH.md` — this document

## Related documents

* `docs/CAREER_GRAPH_AND_BFS.md` — Career Knowledge Graph and BFS (Milestone 5)