# Backend Foundation — AI Career Guidance System

## Architecture
FastAPI app in backend/main.py. Config via pydantic-settings (.env). SQLite + SQLAlchemy. JWT auth with passlib bcrypt.

## Database
- URL configurable via DATABASE_URL env var.
- Models: User, StudentProfile, RecommendationHistory.
- List fields stored as JSON text in SQLite.

## Auth
- hash_password / verify_password (bcrypt)
- create_access_token / decode_access_token (HS256 JWT)
- get_current_user dependency, require_role for RBAC.

## Env vars
See .env.example.

## Run
uvicorn backend.main:app --reload

## Health
GET /api/health -> {"status":"ok"}

## Tests
pytest tests -q
PYEOF_PLACEHOLDER = None