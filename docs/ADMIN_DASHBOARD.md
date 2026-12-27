# Admin Dashboard

## Setup
- Registration always creates student accounts (role ignored).
- Create first admin via env: ADMIN_EMAIL / ADMIN_PASSWORD, then `python -m backend.bootstrap_admin`.
- Never commit secrets; never expose hashed passwords.
- Admin creation is idempotent (no overwrite/demotion).

## Endpoints (admin only)
- GET /api/admin/dashboard
- GET /api/admin/students?skip=&limit=
- GET /api/admin/students/{id}/profile
- GET /api/admin/recommendations?skip=&limit=
- GET /api/admin/reports/top-careers
- GET /api/admin/reports/activity
- GET /api/admin/reports/participation
- GET /api/admin/reports/distribution

Students get 403. All use require_role("admin").

## Reports
Top careers, activity, participation, score distribution from persisted RecommendationHistory.

## Tests
`pytest tests -q` (142 passing).

## Limitations
Career count from loaded graph; reports empty until recommendations exist.
