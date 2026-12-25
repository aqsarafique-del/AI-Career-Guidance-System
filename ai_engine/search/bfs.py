"""Breadth-first search over a directed graph.

BFS explores nodes in FIFO order and is optimal for unweighted shortest paths
by edge count.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Set

from .graph import CareerKnowledgeGraph


@dataclass
class BFSResult:
    """Structured result from a BFS query."""

    start: str
    target: Optional[str]
    found: bool
    path: Optional[List[str]]
    traversal_order: List[str]
    visited_count: int
    path_length: Optional[int]
    search_depth: Optional[int]
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "start": self.start,
            "target": self.target,
            "found": self.found,
            "path": self.path,
            "traversal_order": self.traversal_order,
            "visited_count": self.visited_count,
            "path_length": self.path_length,
            "search_depth": self.search_depth,
            "error": self.error,
        }


def _reconstruct_path(
    start: str, target: str, parents: Dict[str, Optional[str]], depths: Dict[str, int]
) -> tuple[List[str], int, int]:
    path = [target]
    current: Optional[str] = target
    while current is not None and current != start:
        current = parents.get(current)
        if current is None:
            break
        path.append(current)
    path.reverse()
    return path, len(path) - 1, depths.get(target, 0)


def bfs(
    graph: CareerKnowledgeGraph,
    start: str,
    target: Optional[str] = None,
    max_depth: Optional[int] = None,
) -> BFSResult:
    """Run breadth-first search from start.

    If target is provided, stop when it is found. Otherwise explore the reachable
    component and return all nodes in traversal order. max_depth limits the
    number of edges traversed.
    """
    if max_depth is not None and (isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0):
        return BFSResult(start, target, False, None, [], 0, None, None, "Maximum depth must be a non-negative integer.")
    if not graph.has_node(start):
        return BFSResult(start, target, False, None, [], 0, None, None, "Start node does not exist.")
    if target is not None and not graph.has_node(target):
        return BFSResult(start, target, False, None, [], 0, None, None, "Target node does not exist.")

    queue: deque[str] = deque([start])
    visited: Set[str] = {start}
    parents: Dict[str, Optional[str]] = {start: None}
    depths: Dict[str, int] = {start: 0}
    order: List[str] = []
    found = False

    while queue:
        current = queue.popleft()
        order.append(current)
        depth = depths[current]
        if target is not None and current == target:
            found = True
            break
        if max_depth is not None and depth >= max_depth:
            continue
        for neighbor in graph.get_neighbors(current):
            if neighbor in visited:
                continue
            visited.add(neighbor)
            parents[neighbor] = current
            depths[neighbor] = depth + 1
            queue.append(neighbor)

    if target is None:
        return BFSResult(start, None, False, None, order, len(order), None, max(depths.values()) if depths else 0)

    if not found:
        return BFSResult(start, target, False, None, order, len(order), None, max(depths.values()) if depths else 0)

    path, path_length, search_depth = _reconstruct_path(start, target, parents, depths)
    return BFSResult(start, target, True, path, order, len(order), path_length, search_depth)
