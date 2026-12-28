# Student Experience Redesign

This document documents the complete student-facing redesign of the AI Career Guidance System.

## Overview

The application was redesigned from a technical demonstration of backend APIs into a simple, polished career discovery application for ordinary students. All backend functionality, APIs, data contracts, database models, authentication, recommendation logic, BFS and A* implementations are preserved.

## Design System

### Colors

| Token | Value | Usage |
|-------|-------|-------|
| Teal Primary | `#0F766E` | Primary buttons, active states, headings |
| Teal Accent | `#14B8A6` | Hover states, links, accents |
| Teal Light | `#CCFBF1` | Backgrounds for selected items, info areas |
| Teal BG | `#F5FAF9` | Page background |
| Text Main | `#1E293B` | Primary text |
| Text Secondary | `#64748B` | Secondary text, captions |
| Border | `#E2E8F0` | Card borders, input borders |

### Reusable Components (`frontend/src/components/ui/`)

- **Button** — primary (solid teal), secondary (outline), ghost variants
- **Input** — form input with label, helper text, error state, focus ring
- **Card** — white card with rounded corners and restrained shadow
- **Chip** — removable tag for selected items (skills, interests, subjects)
- **Section** — page section wrapper with optional heading and description
- **Badge** — match score badge with color based on score value
- **StepProgress** — multi-step progress indicator for questionnaire
- **ErrorState** — friendly error display with optional retry action
- **EmptyState** — friendly empty state with optional action
- **LoadingState** — loading spinner with message
- **SearchableMultiSelect** — searchable multi-select with chips, comma/Enter support
- **CardSelect** — card-based multi-select for interests, abilities, etc.

## Pages Redesigned

### Login (`frontend/src/pages/auth/Login.jsx`)
- Centered card layout with teal header
- Email + password with show/hide toggle
- Client-side validation (email format, required password)
- Friendly inline error messages
- Loading state on submit

### Register (`frontend/src/pages/auth/Register.jsx`)
- Centered card layout with teal header
- Name, email, password with show/hide toggle
- Client-side validation (name length, email format, password min 6 chars)
- Backend error mapping (e.g. "Email already registered")
- Loading state on submit

### Dashboard (`frontend/src/pages/dashboard/Dashboard.jsx`)
- Welcome message with app purpose explanation
- Progress cards: Questionnaire, Recommendations, Career Pathway
- "Start Career Discovery" prominent button
- "View My Career Recommendations" when results exist
- "Explore Careers" section
- Plain language, no technical jargon

### Questionnaire (`frontend/src/pages/questionnaire/Questionnaire.jsx`)
**Removed:** `preferred_source` question (students never choose O*NET/ESCO)

**New flow:**
1. **Intro screen** — explains why questions are asked, no right/wrong answers, what to expect
2. **Education** — dropdown with understandable choices (High School, Associate, Bachelor, Master, Doctorate)
3. **Subjects** — searchable multi-select with chips, comma/Enter support, multi-word subjects preserved (e.g. "Computer Science")
4. **Interests** — selectable cards with 10 categories (Technology, Science, Business, Art, Healthcare, Teaching, Engineering, Communication, Environment, Law)
5. **Skills** — chips + custom entry, examples provided, "Skills are things you can do or have learned to do"
6. **Knowledge** — separate section from skills, "Knowledge means subjects or areas you understand"
7. **Abilities** — cards + custom entry, "Abilities are things you are naturally good at"
8. **Work preferences** — simple questions (people/info/technology/practical, independent/team, creative/analytical/practical, structured/flexible)
9. **Review** — readable summary with chips, Edit buttons per section, no raw JSON
10. **Success** — friendly confirmation with action to view recommendations

### Recommendations (`frontend/src/pages/recommendations/Recommendations.jsx`)
- Career cards with title, match score percentage, explanation
- Matched skills/knowledge/abilities/work styles as chips
- Missing essential skills highlighted
- "Explore Career" action per card
- Refresh button
- Empty state explaining to complete questionnaire first
- No invented percentages — scores come from the real recommendation engine

### Careers (`frontend/src/pages/careers/Careers.jsx`)
- Searchable career directory
- Career cards linking to detail pages
- Empty state with helpful message

### Career Detail (`frontend/src/pages/careers/CareerDetail.jsx`)
- Career title, source, provenance
- Organized sections: Skills, Knowledge, Abilities, Interests, Qualifications, Work styles, Career domains
- Each section as chips with icons
- "Explore career pathway" action
- No raw JSON or technical identifiers exposed

### Pathways (`frontend/src/pages/pathways/Pathways.jsx`)
**Completely redesigned** — no BFS/A* technical terms exposed to students

- Select target career from recommendations
- Visual roadmap with numbered steps: Education → Subjects → Skills → Target Career
- Path summary with node chips
- Optional "How our AI works" section explaining BFS and A* in plain language
- Real BFS/A* algorithms executed in the backend
- No raw JSON responses shown to students

### Profile (`frontend/src/pages/profile/Profile.jsx`)
- Clean card-based display of saved profile data
- Sections: Education, Subjects, Interests, Skills, Knowledge, Abilities, Work Preferences
- Edit link to questionnaire
- Empty state when no profile exists

### Layout (`frontend/src/components/layout/Layout.jsx`)
- Teal header with navigation
- Student-facing nav items (Dashboard, Career Discovery, Profile, Careers, Recommendations, Pathways)
- Admin link only for admin users
- Logout button
- Footer with app purpose

## Backend Compatibility

- All existing API contracts preserved
- `preferred_source` field remains in `StudentProfileCreate` schema and backend
- Frontend simply does not collect it from students
- Questionnaire submits to `/api/questionnaire/submit` with same schema
- All authentication, protected routes, and admin routes unchanged

## Testing Results

### Backend Tests
```
166 passed, 135 warnings in 75.81s
```
All existing backend tests pass. No backend changes were made.

### Frontend Build
```
✓ built in 3.04s
130 modules transformed
```
Production build succeeds with no errors.

### Frontend Lint
Only pre-existing warnings (setState in effect, immutability patterns). No new errors.

## Manual Testing Steps

1. **Registration**: Go to `/register`, fill in name/email/password, submit, verify redirect to dashboard
2. **Login**: Go to `/login`, enter credentials, verify redirect to dashboard
3. **Questionnaire**: Go to `/questionnaire`, complete all steps, verify review screen shows readable summary (not JSON), submit, verify success screen
4. **Multi-word subjects**: Type "Computer Science" in subjects field, verify it stays as one subject
5. **Recommendations**: After questionnaire, go to `/recommendations`, verify career cards with match scores
6. **Career detail**: Click "Explore Career" on a recommendation, verify detail page shows skills/knowledge/abilities
7. **Pathways**: Go to `/pathways`, select a target career, verify visual roadmap displays
8. **Profile**: Go to `/profile`, verify saved data displays correctly
9. **Empty states**: Visit recommendations before questionnaire, verify empty state with helpful message
10. **Error states**: Disconnect backend, verify friendly error messages (no raw JSON)

## Remaining Limitations

- The questionnaire subjects field has no predefined suggestions list (the `/api/questionnaire` endpoint's `education_levels` and `preferred_sources` are not used for subjects). Students can type any subject.
- Pathway start node mapping from education level to qualification node ID is approximate (Hardcoded: High School→edu:4, Associate→edu:6, Bachelor→edu:8, Master→edu:10, Doctorate→edu:12).
- BFS/A* algorithms run in backend but pathway display shows a simplified roadmap, not the raw algorithm output.
- No browser automation tests were run; manual testing steps provided above.

## Files Created

### New components (`frontend/src/components/ui/`)
- `Button.jsx`, `Input.jsx`, `Card.jsx`, `Chip.jsx`, `Section.jsx`, `Badge.jsx`
- `StepProgress.jsx`, `ErrorState.jsx`, `EmptyState.jsx`, `LoadingState.jsx`
- `SearchableMultiSelect.jsx`, `CardSelect.jsx`

### New documentation
- `docs/STUDENT_EXPERIENCE_REDESIGN.md` (this file)

### Files Modified
- `frontend/src/index.css` — teal design tokens
- `frontend/src/App.jsx` — unchanged structure
- `frontend/src/components/layout/Layout.jsx` — teal navigation shell
- `frontend/src/pages/auth/Login.jsx` — teal themed login
- `frontend/src/pages/auth/Register.jsx` — teal themed registration
- `frontend/src/pages/dashboard/Dashboard.jsx` — student dashboard with progress
- `frontend/src/pages/questionnaire/Questionnaire.jsx` — complete redesign
- `frontend/src/pages/profile/Profile.jsx` — card-based profile
- `frontend/src/pages/recommendations/Recommendations.jsx` — career cards
- `frontend/src/pages/careers/Careers.jsx` — searchable career directory
- `frontend/src/pages/careers/CareerDetail.jsx` — organized career detail
- `frontend/src/pages/pathways/Pathways.jsx` — visual roadmap
- `frontend/src/services/api.js` — unchanged

## Files Not Modified (Backend Preserved)

All backend files remain unchanged:
- `backend/routers/auth.py`, `questionnaire.py`, `recommendations.py`, `careers.py`, `pathways.py`, `profile.py`, `admin.py`
- `backend/schemas/profile.py`
- `backend/models/`
- `ai_engine/recommendation.py`
- `ai_engine/search/bfs.py`, `astar.py`
- `backend/services/graph_service.py`
- `backend/main.py`
