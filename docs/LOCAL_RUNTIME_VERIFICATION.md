# Local Runtime Verification

## Problems discovered
1. **Registration 422 reported by user.** Reproduced locally: registration returns **201** for new accounts and **400** for duplicate email. No contract mismatch found between frontend `Register.jsx`/`AuthContext.jsx`/`api.js` and backend `UserRegister` schema / `/api/auth/register`. The 422 is environment-specific (likely stale local build, stale backend, or local `.env` pointing `VITE_API_BASE_URL` at a wrong URL). Frontend sends `{ name, email, password }`; backend accepts with `role` defaulting to `"student"`.
2. **`None is not defined` in `AdminDashboard.jsx:51`.** Root cause: a stray `PYEOF_PLACEHOLDER = None` line (Python-style placeholder) was left in the JSX. Fixed by removing it. Treated as undefined JS identifier `None`.
3. **BFS/ASTR pathway endpoints return 404 for invalid/unreachable start/goal nodes** — this is correct, intended behavior (backend returns 404 "Start/Target node not found"), not a bug.

## API contract verification (live HTTP against running backend)
All verified returning expected status codes:
- POST /api/auth/register → 201 new / 400 duplicate
- POST /api/auth/login → 200
- GET /api/auth/me → 200
- GET/PUT /api/profile → 200
- GET /api/questionnaire → 200; POST /api/questionnaire/submit → 200
- POST /api/recommendations → 200 (ranked results)
- GET /api/recommendations/history → 200
- GET /api/careers, /api/careers/search → 200 (paginated, 4055 careers)
- GET /api/careers/{id} → 200 detail; invalid id → 404
- GET /api/pathways/bfs, /api/pathways/astar → 200 with real nodes; invalid → 404
- GET /api/admin/* → 403 for student, 401 unauthenticated, 200 for admin

## Files modified
- `frontend/src/pages/admin/AdminDashboard.jsx` — removed stray `PYEOF_PLACEHOLDER = None`.

## Test results
- Backend: `python -m pytest tests -q` → **166 passed**.
- Frontend: `cd frontend && npm run build` → **built successfully**.
- `git diff --check` → clean.

## Browser E2E testing
Not performed — no browser automation tooling available in this environment. Verification was done via live HTTP against the running backend and automated backend API tests. Do not claim browser testing was completed.

## Commands to run locally
Backend:
```
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
Frontend (separate terminal):
```
cd frontend
npm install
npm run dev      # http://localhost:5173
npm run build    # production build
```
Tests:
```
.\venv\Scripts\python.exe -m pytest tests -q
```
Admin bootstrap (optional):
```
ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD=changeme .\venv\Scripts\python.exe -m backend.bootstrap_admin
```
Environment: copy `.env.example` to `.env` and set `VITE_API_BASE_URL=http://localhost:8000/api`, plus `ADMIN_EMAIL`/`ADMIN_PASSWORD` for admin bootstrap. Never commit `.env`.
