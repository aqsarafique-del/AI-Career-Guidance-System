# Backend API — AI Career Guidance System

Endpoints:
- GET /api/health
- POST /api/auth/register, /api/auth/login, GET /api/auth/me
- GET/PUT /api/profile
- GET /api/questionnaire, POST /api/questionnaire/submit
- GET /api/careers, GET /api/careers/search, GET /api/careers/{id}
- POST /api/recommendations, GET /api/recommendations/history
- GET /api/pathways/bfs, GET /api/pathways/astar

Auth: Bearer JWT. Run: uvicorn backend.main:app --reload. Tests: pytest tests -q. Swagger: /docs.
PYEOF_PLACEHOLDER = None