# Playwright End-to-End Testing

## Overview

This document describes the Playwright E2E test setup for the AI Career Guidance System frontend.

## Prerequisites

- Node.js v22+ and npm
- Backend running on `http://127.0.0.1:8000`
- Frontend dev server running on `http://localhost:5173`

## Installation

```bash
cd frontend
npm install -D @playwright/test
npx playwright install chromium
```

## Running Tests

The Playwright config auto-starts the backend (via `.venv\Scripts\uvicorn.exe`) and the Vite dev server. If they are already running, it reuses them (`reuseExistingServer: true`).

```bash
# Run all E2E tests (headless)
npm run test:e2e

# Run with visible browser
npm run test:e2e:headed

# Run with Playwright UI
npm run test:e2e:ui
```

Test reports and artifacts are written to `frontend/playwright-report/` and `frontend/test-results/`.

## Configuration

See `frontend/playwright.config.js` for full configuration:
- Browser: Chromium (system Chrome channel)
- Desktop viewport: 1280×800
- Mobile viewport: 375×812
- Screenshots on failure
- Traces on first retry
- HTML report in `playwright-report/`

## Test Files

- `frontend/tests/e2e/student-journey.spec.js` — Full student journey E2E tests

## Test Coverage

1. **Registration and login flow** — Register new user, verify redirect to dashboard
2. **Dashboard** — Verify dashboard renders with questionnaire CTA
3. **Questionnaire** — Complete all 10 steps with multiword entries, validation, review, submission
4. **Recommendations** — Verify career recommendations load with scores and explanations
5. **Profile** — Verify saved questionnaire data appears
6. **Protected routes** — Verify unauthenticated users redirect to login
7. **Logout and re-login** — Verify session management
8. **Responsive checks** — Verify no horizontal overflow on mobile

## Test Data

Tests use unique email addresses (`e2e_<timestamp>@test.com`) to avoid conflicts with existing data. No existing records are modified or deleted.

## Reports and Artifacts

- HTML report: `frontend/playwright-report/`
- Screenshots on failure: `frontend/test-results/`
- Traces on retry: `frontend/test-results/`

## Limitations

- Tests use the existing shared SQLite database (`career_guidance.db`).
- No isolated E2E database is configured; unique emails prevent conflicts.
- Tests assume backend and frontend are running (configured with `reuseExistingServer: true`).
- Video recording is disabled (requires ffmpeg).
- Only Chromium is tested (Firefox/WebKit not installed).
