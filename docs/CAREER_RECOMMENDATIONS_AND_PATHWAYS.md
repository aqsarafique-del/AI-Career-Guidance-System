# Career Recommendations and Pathways

Recommendations page (POST /api/recommendations) shows ranked careers with scores, explanations, matched/missing skills. Careers page (GET /api/careers, /api/careers/search, /api/careers/:id) shows exploration/detail. Pathways page calls /api/pathways/bfs and /api/pathways/astar (real implementations; A* uses zero heuristic = Dijkstra-equivalent). Uses existing AI engine; no duplicated logic. Awaiting integration tests.
