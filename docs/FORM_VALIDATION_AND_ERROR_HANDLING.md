# Form Validation, Error Handling and User Feedback

This document describes the application-wide form validation, API error handling,
and user feedback strategy for the AI Career Guidance System frontend.

## Overview

All frontend forms share a consistent UX pattern:

- Client-side validation before any API call
- Field-specific error messages shown inline below each input
- Friendly, human-readable API error messages (no raw JSON, no `alert()`)
- Loading states on all mutating actions (buttons disabled while in flight)
- No duplicate submissions (submit button disabled while loading)
- A top-level React `ErrorBoundary` catches unhandled rendering errors and offers a reload button

## Error normalization layer

### `src/utils/errorFormatter.js`

`formatApiError(err)` converts an Axios error into a consistent shape:

```ts
{ message: string, fieldErrors: Record<string,string>, status: number|null, networkError: boolean }
```

Status codes handled:

| Status | Behavior |
|--------|----------|
| `0` / no response | Network error — suggests checking the backend is running |
| `400` | Invalid request — shows `detail` or generic message |
| `401` | Session expired — token cleared, redirects to `/login` |
| `403` | Forbidden — no permission |
| `404` | Not found |
| `409` | Conflict |
| `422` | Validation error — maps Pydantic `detail` array to per-field messages |
| `429` | Rate limited — wait and retry |
| `500` | Server error |

`formatValidationError(detail)` turns FastAPI's 422 `detail` array
(`[{loc, msg, type}]`) into friendly text, mapping common Pydantic messages
(e.g. "field required", "value is not a valid email") to user-facing copy.

### `src/services/api.js`

The Axios client has a response interceptor that attaches `err.friendlyError`
(to every rejected response) via `formatApiError`. On `401` it clears
`localStorage.token` and redirects to `/login` (guarded against redirect loops).

## Form-level validation

Each form validates client-side before submitting:

### Registration (`src/pages/auth/Register.jsx`)
- Name: required, min 2 chars, max 255
- Email: required, valid format
- Password: required, min 6 chars
- Show/hide password toggle
- Backend `400` ("Email already registered") mapped to field error
- Backend `422` validation mapped to per-field errors

### Login (`src/pages/auth/Login.jsx`)
- Email: required, valid format
- Password: required
- Show/hide password toggle
- Backend `401` ("Invalid credentials") shown as form error

### Questionnaire (`src/pages/questionnaire/Questionnaire.jsx`)
- Step-level validation before "Next":
  - Step 0: education level + preferred source required
  - Step 1: at least one academic subject
  - Step 2: at least one interest
- Final submit validates all required fields
- Backend `422` mapped to per-field errors

### Pathways (`src/pages/pathways/Pathways.jsx`)
- Start node ID required before running BFS/A*

### Careers search (`src/pages/careers/Careers.jsx`)
- Empty search query is ignored (no API call)

## Shared UI components

- `src/components/common/FieldError.jsx` — renders a single field error below an input
- `src/components/common/ErrorBoundary.jsx` — catches render errors, shows reload button

## Testing

Run the frontend build:

```powershell
cd frontend
npm run build
```

Run the backend test suite:

```powershell
cd backend
.venv\Scripts\pytest tests/
```

## What is intentionally NOT done

- No `window.alert()` anywhere — all errors render inline in the UI
- No form submits while `loading` is true
- No navigation away during an in-flight request
