# Integration and Testing

## Architecture
React frontend -> FastAPI (JWT) -> SQLite/SQLAlchemy -> O*NET/ESCO graph + recommendation/BFS/A*.

## Automated tests
137 passed (including full student journey integration test). Use isolated temp DBs.

## Commands
Backend: python -m pytest tests -q
Frontend: cd frontend && npm install && npm run build && npm run dev
API health: GET /api/health

## Limitations
No automated browser E2E (Playwright not installed). Frontend has no unit tests.
