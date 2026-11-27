# HireFlow frontend

Next.js App Router, TypeScript, Tailwind v4, TanStack Query, React Hook Form and Zod. Uses local system fonts; builds do not download fonts.

## Run

```sh
npm ci
cp .env.example .env.local
npm run dev
```

Preserve existing local environment values you need. Node 22.18+ is required for the native TypeScript tests. Run FastAPI separately on port 8000 or set `API_BACKEND_URL`. Behind a reverse proxy, set `APP_ORIGIN` to the exact public frontend origin (no trailing slash). Production requires HTTPS; the session cookie is Secure in production (localhost loopback is supported for local testing).

## Phase 2: authentication and onboarding

- `/register` creates the account via the existing FastAPI JSON contract, then sends the user to `/login` with a success notice. Registration does not issue a token in this API.
- `/login` obtains a JWT on the Next.js server and stores it in an HTTP-only, SameSite=Lax, host-only session cookie. The JWT is never returned to browser JavaScript or persisted in localStorage. The backend controls token expiry; no refresh endpoint exists.
- `/api/session` validates the JWT through `/api/v1/auth/me` and fetches `/api/v1/workspace`. Responses are validated, uncached, and contain only user/workspace data.
- `(app)` layout and the dashboard page independently require a validated session. Incomplete profiles go to `/onboarding`; completed profiles go to `/dashboard`. Next.js may stream redirects as HTTP 200 plus a redirect marker, without private page content.
- `/onboarding` sends the exact PATCH fields to `/api/v1/workspace/onboarding`; completion is based on `onboarding_completed_at`. All fields except dream companies are required. Company names are limited to 100 characters to match database storage.
- Mutations enforce same-origin requests and validate their inputs again on the server. Every private operation validates or forwards the JWT to FastAPI, whose authorization remains authoritative.
- The session query checks on focus and every 60 seconds while active. A 401 clears the cookie and cached data and returns to sign-in. Account changes in another tab reload the workspace. Temporary API failures show retry messages without pretending the session expired.
- Logout deletes the cookie and clears the query cache using a full navigation. It does not revoke a previously copied JWT; the backend has no token-revocation endpoint.

`src/features/auth` owns forms, schemas, session queries and auth controls. `src/lib/auth` owns server-only cookie/API helpers. Feature-specific UI stays under `src/features` and reusable primitives under `components/ui`.

## API foundation

Auth routes use server-only `API_BACKEND_URL`, independent of the browser's `NEXT_PUBLIC_API_BASE_URL`. The original generic `apiFetch<T>` remains available for subsequent feature work; do not pass the HTTP-only JWT to client JavaScript. Add authenticated server adapters for future protected APIs.

The Phase 1 `/backend` rewrite remains available for non-session API calls. Default `/backend` targets `API_BACKEND_URL`; an absolute browser API base requires backend CORS. No CORS changes were needed.

Inspected backend contracts: auth router/schemas/service/dependencies, JWT helper, and workspace router/schemas/service/models. One required backend repair moved the existing `analyses` relationship inside `Workspace`; its previous module-level placement caused mapper initialization to fail and all registration/login queries to return 500. No routes, services or database schema were changed.

## Checks

```sh
npm run lint
npm run typecheck
npm test
npm run build
npm run start -- --hostname 127.0.0.1 --port 3101
HIREFLOW_TEST_URL=http://127.0.0.1:3101 node tests/auth-flow.integration.mjs
```

The opt-in integration script uses the real local backend and creates one uniquely named synthetic QA account per run. It covers registration, duplicates, invalid credentials, cookie security, current user, onboarding persistence, redirects, logout, invalid JWTs, and cross-origin rejection. It does not run against remote hosts. Unit tests cover the API client and schema boundaries.

Backend regression check (from `backend`):

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -p 'test_workspace_mapping.py'
```

Browser checks cover registration validation, sign-in, onboarding validation/submission at 390px, reload persistence, sign-out, and protected-route denial. Dashboard data is connected in Phase 3; landing polish remains Phase 8.


## Phase 3: real dashboard

`/dashboard` queries the authenticated `/api/dashboard` adapter with TanStack Query, scoped to the current user. The adapter forwards the HTTP-only bearer token to `/api/v1/dashboard`, validates the complete response with Zod, and returns uncached JSON. Missing or expired tokens return 401 and clear the cookie; malformed upstream data returns 502.

The overview displays profile/onboarding completion, career direction, resume/analysis/roadmap counts, latest match score, up to five recent score entries, skill gaps, active roadmap and its progress, and recent activity. Zero scores remain zero; null scores remain unavailable. Dates use UTC consistently. No future-feature navigation links or fabricated career values are added.

Initial loading uses a skeleton. Initial errors show a retry action. A failed background/manual refresh retains and labels the last successful data. The refresh button and query-on-focus fetch updated data; there is no claim of a live stream.

A necessary backend compatibility repair moved the existing `progress_percentage` property into `Roadmap`, preserving its calculation. Previously it was at module scope and active-roadmap dashboard requests raised AttributeError. The pre-existing dashboard router/schema/service edits were inspected and left untouched.

Run the optional real-backend integration check from `backend` with both services running:

```sh
PYTHONDONTWRITEBYTECODE=1 HIREFLOW_TEST_URL=http://127.0.0.1:3103 .venv/bin/python ../frontend/tests/dashboard-live.py
```

This local-only test creates a synthetic user and seeded resume, analysis, and roadmap records, checks empty/populated responses (including null and zero scores, roadmap progress and activity ordering), and removes the fixture by default. It uses the existing local database and never calls an AI provider or uploads a real resume. `HIREFLOW_QA_FILE` is an optional private temporary-file path to retain the fixture for browser checks; clean up that exact account afterwards.

Validation completed: lint, typecheck, build, 15 frontend unit tests, two backend model regression tests, real API empty/populated checks, desktop/mobile review, manual refresh, and isolated simulated initial failure/retry, refresh failure and delayed/empty responses. Simulation did not interrupt the real backend. The QA fixture is not product/demo data.

## Phase 4: resume workspace

`/resumes` supports PDF/DOCX uploads up to 5 MB, extracted text, version history, active selection, confirmed deletion, saved-job improvement suggestions, generated text versions, and side-by-side text comparison. Authenticated, allowlisted `/api/resumes` adapters validate inputs and backend responses; multipart requests preserve file boundaries. Queries are user-scoped, mutations refresh resume/dashboard data, and expired sessions return to sign-in.

Generation uses the existing deterministic backend rewriting service. Generated versions contain text, not a downloadable formatted document. Job descriptions must already exist; creating them remains Phase 5. Version numbers are workspace-wide; the API does not expose parent-version lineage.

Necessary backend repairs persist and return uploaded records, persist generated records before refresh, avoid unlinking a directory for generated versions, and clean up files when extraction fails. Regression tests cover persistence and generated-version deletion.

Validation: 20 frontend unit tests, five backend regression tests, production build, lint/typecheck, and 27 real API checks including upload/extraction, suggestions, generation, comparisons, deletion/fallback and invalid requests. Browser checks cover suggestions, comparison, deletion confirmation/cancel and responsive layouts at 1280px/390px.

Run the local-only API checks from `backend` with both services running:

```sh
PYTHONDONTWRITEBYTECODE=1 HIREFLOW_TEST_URL=http://127.0.0.1:3105 .venv/bin/python ../frontend/tests/resume-live.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests
```

The integration test creates synthetic data and removes it by default. `HIREFLOW_QA_FILE` retains a private fixture for browser checks; clean up that exact account afterwards.

## Phase 5: job descriptions and analysis

`/job-descriptions` accepts text (50–30,000 characters), PDF, PNG/JPG/WEBP images (up to 5 MB), and public HTTP(S) URLs. Saved history includes source metadata and extracted text for review. Existing backend extraction, OCR, and URL safeguards remain authoritative. Private URLs, unreadable files, and invalid inputs surface actionable errors.

`/analyses` explicitly selects a resume version and saved role, runs the existing scoring pipeline, and links history to `/analyses/[id]`. Results include match/skill/semantic scores, strengths, weaknesses, matched/missing skills, prioritized and full skill gaps, learning steps, and source names. Null scores remain unavailable; zero remains zero. No roadmap generation is included. Mutations are not automatically retried; users are told to check history after uncertain failures.

One necessary backend compatibility repair connects `create_user_analysis` to the already-implemented `run_skill_analysis`. Previously creation returned a pending record with no caller to run scoring. The existing scoring/learning algorithms are unchanged. Failures roll back and mark the saved analysis failed. Analysis executes synchronously; it is not a background job or a stream. Existing old pending records are not automatically rerun.

Authenticated same-origin adapters allow only the inspected job-description and analysis operations. Shared query auth handling preserves resume behavior. Job creation refreshes saved-job pickers; analysis creation refreshes history and dashboard data.

```sh
# From frontend
npm run lint
npm run typecheck
npm test
npm run build
# From backend, with local services running
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests
PYTHONDONTWRITEBYTECODE=1 HIREFLOW_TEST_URL=http://127.0.0.1:3106 .venv/bin/python ../frontend/tests/job-analysis-live.py
```

The local integration script creates synthetic data, performs actual PDF/OCR/public-HTML extraction and local semantic scoring, and deletes fixtures by default. It requires the existing backend, database, OCR, and embedding dependencies. The URL check uses example.com as a public HTML fixture, not a real job posting. `HIREFLOW_QA_FILE` optionally retains a private fixture for browser testing; clean it up afterwards.

Phase 5 validation completed: lint, typecheck, production build, 26 frontend unit tests, eight backend regression tests, 29 real API integration checks, and six additional cross-account isolation checks. Browser verification covered text validation, mobile job creation, preselected role navigation, resume selection, analysis submission/loading/result navigation, reload persistence, source labels, and desktop/mobile results at 1280px/390px. Synthetic QA records were removed after verification.

## Phase 6: personalized roadmap

`/roadmap` creates one learning roadmap from each completed analysis that contains a learning plan. Existing roadmaps are detected before generation and linked instead of duplicated. Saved plans show their skills, lifecycle state, completed-step count, and server-calculated progress. Analysis results link directly to roadmap creation with that analysis preselected.

`/roadmap/[id]` presents ordered learning steps with priority, estimated days, learning goal, first-started date, completion date, and controls for not started, in progress, and completed. Updating a step refreshes the detail, saved-roadmap list, and dashboard. A completed roadmap can be reopened by changing any step, and its progress and lifecycle state are recalculated by the backend.

Two narrow backend compatibility repairs were required. Roadmap duplicate detection now runs under an analysis-row lock before any roadmap or items are written; previously the service checked after committing the new roadmap, so a first generation incorrectly returned a conflict. The roadmap completion date is derived from its persisted item completion dates because the response contract included it while the database migration stores lifecycle timestamps only on roadmap items. No schema migration or roadmap algorithm change was introduced.

```sh
# From frontend
npm run lint
npm run typecheck
npm test
npm run build
# From backend, with local services running
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests
PYTHONDONTWRITEBYTECODE=1 HIREFLOW_TEST_URL=http://127.0.0.1:3107 .venv/bin/python ../frontend/tests/roadmap-live.py
```

Phase 6 validation completed: lint, typecheck, production build, 30 frontend unit tests, ten backend regression tests, and 39 real API checks. The API checks cover simultaneous generation requests, duplicate prevention, partial and complete progress, completion reloads, reopening and resetting steps, invalid requests, dashboard refresh data, and cross-account isolation. Browser checks cover existing-roadmap routing, status updates, full completion, reload persistence, and responsive layouts at 1280px and 390px. The integration test uses a synthetic local workspace and removes it by default; `HIREFLOW_QA_FILE` retains the exact fixture only for browser checks and requires cleanup afterwards.

## Phase 7: AI career coach

`/coach` starts a grounded career-coach conversation and lists the current user's saved sessions. `/coach/[id]` reloads a saved session, preserves user/assistant message order, continues the same session, and offers an explicit confirmation before permanent deletion. New replies show the retrieved workspace excerpts, their source type, and their raw similarity score. Similarity is labeled as retrieval relevance rather than answer confidence.

Messages are sent through the authenticated same-origin adapter to the existing RAG service. The service searches only the signed-in workspace, includes up to ten recent messages, and sends that context to the configured Gemini provider. The UI discloses this before submission. The backend does not stream, so the interface shows a retrieval/drafting state until the complete response arrives. Source details accompany the live reply but are not stored in conversation history by the current backend contract.

Three narrow backend persistence repairs support the existing API contract: whitespace-only prompts are rejected after trimming; user and assistant messages receive explicit timestamps so their order remains deterministic within one PostgreSQL transaction; and a reused session updates its activity timestamp. Provider or retrieval failures now roll back the uncommitted message pair so a failed request does not leave a one-sided conversation.

```sh
# From frontend
npm run lint
npm run typecheck
npm test
./node_modules/.bin/next build --webpack
# From backend, with local services running
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 HIREFLOW_TEST_URL=http://127.0.0.1:3108 .venv/bin/python ../frontend/tests/ai-coach-live.py
```

Phase 7 validation completed: full lint, generated-route type checking, a production build, 35 frontend contract tests, 15 backend regression tests, and 26 real API checks against PostgreSQL, Qdrant, and the configured Gemini provider. The API checks cover first and follow-up replies, retrieved sources, saved history and ordering, list activity, validation, deletion, origin protection, unknown sessions, and cross-account isolation. Browser checks cover navigation, the empty and saved-session views, persisted history, deletion confirmation and cancellation, and responsive rendering at 1280px and 390px with no horizontal overflow. Only synthetic QA content was sent to Gemini, and all retained QA records were removed after verification.

## Phase 8: landing experience

The public home page now presents HireFlow as a complete career-intelligence product rather than an event or placeholder page. Its floating navigation leads through a career-signal hero, connected feature matrix, three-step workflow, dashboard preview, grounded-coach preview, and final account CTA. Sign-in and account-creation links remain visible at the main decision points, and the public header adapts for the authentication routes: registration links to login, while the login page shows its sign-in state at the top right.

Every full landing-page reload starts with a short HireFlow signal-assembly sequence. Resume, role, gap, and plan signals converge into the product wordmark before the landing page is revealed. The sequence includes a keyboard-accessible skip control and reduces to an almost immediate transition when the visitor prefers reduced motion. It does not run inside authenticated workspace routes or interrupt the login and registration forms.

Phase 8 validation completed with full lint, generated-route type checking, the existing 35 frontend tests, and a production webpack build. Browser checks covered repeated intro playback after reload, intro dismissal, every landing section and CTA, the registration-to-login link, the login header state, and desktop/mobile layouts at 1280px and 390px.

## Phase 9: production frontend hardening

Public and authenticated routes now have scoped recovery screens, and unknown URLs open a branded 404 page with a clear route home. A shared accessible skeleton covers workspace navigation while route data is loading; the dashboard keeps its more specific overview skeleton. Same-origin requests preserve cancellation behavior while translating real network failures into a useful retry message. Existing feature-level empty states, stale-data notices, mutation recovery, and 401 redirects remain in place.

The landing intro now uses the product's cream background with green grid motion, signal labels, progress, and HireFlow wordmark. It behaves as a temporary modal, focuses the skip control, returns focus to the main page after automatic or manual dismissal, and still honors reduced-motion preferences.

Phase 9 validation completed with full lint, generated-route type checking, 35 frontend contract tests, a production webpack build, and 22 live authentication checks. The integration checks cover anonymous protection, validation, same-origin enforcement, registration, login, onboarding gates, authenticated redirects, logout, invalid-token expiry, and cookie clearing. Browser verification covered repeated cream-and-green intro playback, automatic and manual dismissal, focus recovery, branded 404 recovery, desktop rendering, 390px mobile rendering without horizontal overflow, and a clean browser console. The synthetic authentication fixture was deleted after validation.

## Theme and launch intro

HireFlow now supports light and dark themes from the public, authentication, onboarding, and workspace headers. A first-time visit follows the device preference, a manual choice is saved locally, and a pre-paint initializer applies that choice before the interface appears so reloads do not flash the wrong palette.

The landing intro follows the active theme and launches a rocket through the Resume → Role → Gaps → Plan trajectory before revealing the HireFlow name. It remains keyboard-skippable and collapses to a near-immediate reveal for reduced-motion visitors.
