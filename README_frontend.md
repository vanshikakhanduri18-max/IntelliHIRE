# IntelliHire — Frontend Guide

How the frontend is built, what every screen does, and what to check each time you change it.
Read this before changing anything in `frontend/`. Setup: [README.md](README.md).
Backend rules: [README_backend.md](README_backend.md).

---

## Contents

1. [What is built](#1-what-is-built)
2. [The golden rule: the frontend is a display layer](#2-the-golden-rule-the-frontend-is-a-display-layer)
3. [Run, build and test](#3-run-build-and-test)
4. [Architecture](#4-architecture)
5. [How it works](#5-how-it-works)
6. [Screens](#6-screens)
7. [Error codes](#7-error-codes)
8. [API reference](#8-api-reference)
9. [Styling and the design hand-off](#9-styling-and-the-design-hand-off)
10. [Coding conventions](#10-coding-conventions)
11. [Checklist for every frontend change](#11-checklist-for-every-frontend-change)
12. [Adding a screen, step by step](#12-adding-a-screen-step-by-step)

---

## 1. What is built

`frontend/` is a **working base app**. Every Stage 1 screen is connected to the real backend, and every flow works
from start to end. The structure, routing, API layer, login handling and error handling are final. The styling is
deliberately plain: it exists so the app is usable, and the design team should replace it.

| Area | Status |
|---|---|
| Sign up, log in, log out, staying logged in after a refresh | ✅ |
| Dashboard with the latest interviews | ✅ |
| Candidate profile: view and save | ✅ |
| Interview setup: company, role, round, difficulty, duration, number of questions | ✅ |
| Interview: start, one question at a time, countdown, answer, skip, end early, time up | ✅ |
| Summary and history with paging | ✅ |
| Not-found, server-down and unexpected-error screens | ✅ |
| Works on mobile and desktop widths | ✅ basic responsive layout |
| Final visual design | to do (see [section 9](#9-styling-and-the-design-hand-off)) |

Stack: React 19, React Router 8, TypeScript (strict), Vite 8, Vitest, oxlint. React Router is the only runtime
dependency besides React.

---

## 2. The golden rule: the frontend is a display layer

**All business logic lives in the backend.** The frontend sends what the user typed or clicked, then shows what
the backend returns. It never decides anything on its own.

| The frontend does | The frontend never does |
|---|---|
| Show the data the backend sends | Compute, change or "fix" that data |
| Build dropdowns from `GET /api/interviews/setup-options` | Hard-code companies, roles, rounds, difficulties, durations or question limits |
| Send the user's input as typed | Re-implement validation (password length, phone format, ranges…) |
| Show the backend's error `detail` | Invent its own messages for business errors |
| Count down from the `remaining_seconds` the backend sent | Compute deadlines from `started_at` / `expires_at` or the computer clock |
| Choose the view from the `status` the backend sent | Decide that a session is finished, expired or started |
| Ask the backend for the current question | Guess the next question or track positions itself |
| Delete the token on logout or on `INVALID_TOKEN` | Decode the token to find the user or its expiry |

Allowed, because it only changes how a value looks:

* Formatting: `SYSTEM_DESIGN` → "System Design", dates in local time, `640` seconds → `10:40`.
* Native input types (`type="email"`, `type="number"`…) and disabling a button while a request runs.

If a screen needs something the backend does not send, **ask the backend team to add it**. Do not work it out in
the browser.

---

## 3. Run, build and test

The frontend runs in Docker together with the rest of the project. From the project folder run
`docker compose up -d --build --wait` ([README.md §3](README.md#3-set-it-up-on-your-computer)) and open
http://localhost:5173. Edits in `frontend/src/` show in the browser right away.

Checks, from the project folder (the same on every system):

```bash
docker compose exec frontend npm run lint
docker compose exec frontend npm test
docker compose exec frontend npm run build
```

| Script | What it does |
|---|---|
| `npm run dev` | dev server on port 5173 with live reload (the container runs this) |
| `npm run lint` | oxlint: React hook rules, no `any`, no `dangerouslySetInnerHTML`, accessibility |
| `npm test` | Vitest unit tests (`*.test.ts` next to the code they test) |
| `npm run build` | type-checks everything, then builds the production files into `dist/` |
| `npm run preview` | serves the built `dist/` for a last check |

* Only `frontend/src/` is shared live with the container. After changing `package.json`, `index.html`,
  `vite.config.ts`, `tsconfig*.json`, `.oxlintrc.json` or `.env`, run the start command again: it rebuilds the
  frontend image.
* Adding a package needs Node.js 22+ on your computer, because it updates `package.json` and `package-lock.json`:
  `cd frontend`, `npm install <package>`, then the start command. `package-lock.json` pins every exact version;
  always commit it together with `package.json`.

| Setting | Where | Default |
|---|---|---|
| `VITE_API_BASE_URL` | `frontend/.env` (optional: copy `.env.example` to `.env` and change it) | `http://localhost:8000` |
| Port | `vite.config.ts` | `5173`, fixed. The backend only accepts browser calls from `http://localhost:5173` (`FRONTEND_ORIGIN`). If you need another address, set the backend's `FRONTEND_ORIGIN` variable to it. `localhost` and `127.0.0.1` count as different addresses. |

### 3.1 Without Docker

Optional, for example for editor autocompletion or a faster test watcher. You need Node.js 22 or newer. Free port
5173 first:

```bash
docker compose stop frontend
```

Then, the same on every system:

```bash
cd frontend
npm install
npm run dev
```

`npm run lint`, `npm test` and `npm run build` work directly too. Back to Docker: stop the dev server with `Ctrl+C`
and run the start command.

---

## 4. Architecture

### 4.1 Layers

```
features/      screens: one folder per feature
   │
   ▼
components/    shared UI (no API knowledge)
hooks/         useApiData, useApiAction, useFormFields
auth/          login state and route guards
   │
   ▼
api/           one module per backend area, typed functions
   │
   ▼
api/client.ts  the only place that calls fetch
```

* A layer only uses layers below it. `components/ui` and `components/feedback` never import from `features/`,
  `auth/` or `api/`. `components/layout` may use `auth/` (for "Log out") and `app/paths.ts`.
* Features do not import each other's internals. Two folders are shared on purpose: `features/sessions`
  (session list, labels, descriptions) and `features/errors` (not-found page).
* Only `api/client.ts` calls `fetch`. Screens call `api/*Api.ts` functions through `useApiData` / `useApiAction`.

### 4.2 Folder structure

```
frontend/
├── Dockerfile               Node 24 image with the locked packages; runs the dev server
├── index.html
├── vite.config.ts             dev server port 5173 (fixed)
├── .env.example               VITE_API_BASE_URL
├── .oxlintrc.json             lint rules
└── src/
    ├── main.tsx               mounts <App /> and the global styles
    ├── app/
    │   ├── App.tsx            AuthProvider + router
    │   ├── AppRouter.tsx      every route and its guard
    │   └── paths.ts           every URL of the app; never write a path by hand elsewhere
    ├── api/
    │   ├── client.ts          apiRequest(): base URL, token header, JSON, errors
    │   ├── apiError.ts        ApiError, ErrorCode, turning error bodies into ApiError
    │   ├── tokenStorage.ts    the token in localStorage + "token cleared" listeners
    │   ├── types.ts           request and response types, mirror of the backend Form / Data classes
    │   ├── authApi.ts         register, login, getMe
    │   ├── profileApi.ts      getMine, saveMine
    │   └── interviewApi.ts    setup options, sessions, questions, answers
    ├── auth/
    │   ├── AuthProvider.tsx   login state: checking / signed-out / signed-in / unreachable
    │   ├── authContext.ts     the context and its types
    │   ├── useAuth.ts         useAuth(), useCurrentUser()
    │   ├── RequireAuth.tsx    guard for logged-in pages
    │   ├── GuestOnly.tsx      guard for login and sign-up pages
    │   └── AuthGate.tsx       "checking your login" and "server down" screens
    ├── hooks/
    │   ├── useApiData.ts      load data: data, error, isLoading, reload, replace
    │   ├── useApiAction.ts    send a change: run, isRunning, error
    │   └── useFormFields.ts   text form state: values, setValues, bind(name)
    ├── components/
    │   ├── ui/                Button, ButtonLink, FormField, TextField, SelectField, TextAreaField, DescriptionList
    │   ├── feedback/          Alert, Loading, AsyncContent
    │   └── layout/            AppLayout (header and navigation), AuthLayout (login card)
    ├── features/
    │   ├── auth/              LoginPage, SignupPage
    │   ├── dashboard/         DashboardPage
    │   ├── profile/           ProfilePage, ProfileForm, profileFormValues (+ test)
    │   ├── interview-setup/   InterviewSetupPage, InterviewSetupForm, setupSelection (+ test)
    │   ├── interview/         InterviewPage, ReadyView, QuestionView, AnswerForm, SummaryView, useCountdown, staleSession
    │   ├── history/           HistoryPage
    │   ├── sessions/          SessionList, sessionStatus (labels), sessionDescriptions (shared)
    │   └── errors/            NotFoundPage, UnexpectedErrorPage
    ├── utils/format.ts        display formatting only (+ test)
    └── styles/global.css      design tokens and plain base styles
```

### 4.3 What each layer may do

| Layer | Must | Must not |
|---|---|---|
| `features/*Page.tsx` | load data, run actions, choose what to show | call `fetch`, hold business rules |
| `features/*` parts | show what they receive, report user actions | load data that the page already has |
| `components/ui`, `components/feedback` | look right and be accessible | know about the API or the routes |
| `hooks/` | manage loading, running and error state | know about specific screens |
| `auth/` | hold the login state and guard routes | store the user anywhere except memory |
| `api/*Api.ts` | one typed function per endpoint | transform the data |
| `api/client.ts` | talk HTTP, turn errors into `ApiError` | know about screens |

---

## 5. How it works

### 5.1 Calling the API

Every call goes through `apiRequest(path, { method, body, query })` in `api/client.ts`, wrapped by a function in
`api/*Api.ts`, for example `interviewApi.listSessions(1, 5)`.

* It adds `Authorization: Bearer <token>` when a token exists, and `Content-Type: application/json` when there is a body.
* Success returns the JSON typed with the types in `api/types.ts`.
* Any failure throws an `ApiError` with `status`, `code` (business errors only), `message` (text to show) and
  `fieldErrors` (`{ field: message }` for `422`). If the server cannot be reached, `status` is `0` and the message is
  "Something went wrong. Please try again."
* `INVALID_TOKEN` also deletes the token, which logs the user out everywhere in the app.

The backend sends two kinds of error body:

```json
{ "code": "SESSION_NOT_IN_PROGRESS", "detail": "Interview session 12 is EXPIRED, not IN_PROGRESS" }
```

```json
{ "detail": [ { "loc": ["body", "password"], "msg": "String should have at least 8 characters", "type": "string_too_short" } ] }
```

The first is a business error (`400`, `401`, `404`, `409`). The second is a validation error (`422`): the last
entry of `loc` names the field. `["body"]` alone means a rule about several fields.

### 5.2 Login and the token

| Event | What happens |
|---|---|
| App start, no token | signed out → `/login` |
| App start, token stored | "Checking your login…" → `GET /api/auth/me` → signed in. `INVALID_TOKEN` → signed out. Server down → "Try again" screen. |
| Log in | `POST /api/auth/login` → store `access_token` → `GET /api/auth/me` → signed in → back to the page the user wanted, or `/dashboard` |
| Sign up | `POST /api/auth/register` → log in with the same email and password |
| Log out | delete the token → `/login` (no API call) |
| Any call answers `INVALID_TOKEN` | the client deletes the token → signed out → `/login` |

* The token lives in `localStorage` under `intellihire.access_token`. Never put it in a URL or a log.
* **Branch on `code`, not on `401`.** `INVALID_TOKEN` means "log in again". `INVALID_CREDENTIALS` (also `401`) only
  means the login form was wrong.
* The token expires after 60 minutes by default. Do not track that: the backend answers `INVALID_TOKEN`.
* `RequireAuth` wraps every logged-in page; `GuestOnly` wraps login and sign-up. On a logged-in page,
  `useCurrentUser()` always returns the user.

### 5.3 Loading data and sending changes

Load with `useApiData` and show it with `AsyncContent`, which handles the loading and error states:

```tsx
const sessions = useApiData(loadLatestSessions);
return <AsyncContent state={sessions}>{(list) => <SessionList sessions={list} />}</AsyncContent>;
```

The function passed to `useApiData` must keep the same identity between renders: a module-level function, or
`useCallback` with its inputs (`[sessionId]`). `reload()` loads again; `replace(data)` shows data that an action
returned without another request.

Send a change with `useApiAction`:

```tsx
const action = useApiAction();
const saved = await action.run(() => profileApi.saveMine(form));
```

`run` returns the response, or `undefined` if it failed. Use `action.isRunning` to disable buttons,
`action.error?.message` for the `<Alert>` at the top of the form, and `action.error?.fieldErrors.<field>` under each
input. Pass `recover` for error codes that need a reload instead of a message (see `features/interview/staleSession.ts`).

### 5.4 Routes

| Path | Screen | Access |
|---|---|---|
| `/` | redirects to `/dashboard` | — |
| `/signup` | Sign up | logged out only |
| `/login` | Log in | logged out only |
| `/dashboard` | Dashboard | logged in |
| `/profile` | Profile | logged in |
| `/interviews/new` | Interview setup | logged in |
| `/interviews/:sessionId` | Interview (ready, questions, summary) | logged in |
| `/interviews?page=N` | History | logged in |
| anything else | Not found | logged in |

Every page can be refreshed at any time. Its state is reloaded from the backend and the URL.

---

## 6. Screens

### 6.1 Sign up — `/signup` — `features/auth/SignupPage.tsx`

Inputs email, password, full name → `POST /api/auth/register` → logs in → `/dashboard`.
`EMAIL_ALREADY_REGISTERED` shows under the email field; `422` messages show under their fields.

### 6.2 Log in — `/login` — `features/auth/LoginPage.tsx`

Inputs email, password → `POST /api/auth/login` → `/dashboard` (or the page the user came from).
`INVALID_CREDENTIALS` shows at the top of the form.

### 6.3 Dashboard — `/dashboard` — `features/dashboard/DashboardPage.tsx`

Greeting with `full_name` and `email` (from the login state), buttons "New interview", "Profile", "History", and the
5 latest sessions (`GET /api/interviews?page_number=1&page_size=5`) shown like history rows. "Log out" is in the header.

### 6.4 Profile — `/profile` — `features/profile/`

`GET /api/candidate-profiles/me` fills the form (`404 PROFILE_NOT_FOUND` → empty form). Fields: phone, college,
graduation year, years of experience, target role, skills, resume link, plus "Last updated" from `updated_at`.
"Save profile" sends **all** fields with `PUT /api/candidate-profiles/me` (it replaces the whole profile), then shows
the saved profile. How the fields are sent (`profileFormValues.ts`):

* Text fields: the string as typed. An empty string is fine (the backend stores `null`).
* `graduation_year`: a number, or `null` when empty. Never `""`.
* `experience_years`: a number, or left out when empty (the backend uses `0`). Never `null` or `""`.

### 6.5 Interview setup — `/interviews/new` — `features/interview-setup/`

`GET /api/interviews/setup-options` fills six dropdowns: Company (`companies[].name`) → Role (that company's
`roles[].title`) → Round (`rounds`) → Difficulty (`difficulties`) → Duration (`durations[].minutes`) → Number of
questions (1 to that duration's `max_questions`). Each starts on the first option and the number of questions on the
maximum. Changing the company resets the role; changing the duration resets the number of questions.
"Create interview" → `POST /api/interviews` → `/interviews/{id}`. Errors show at the top, the choices stay.

### 6.6 Interview — `/interviews/:sessionId` — `features/interview/`

The URL holds only the session id. `GET /api/interviews/{id}` decides the view by `status`:

| `status` | View | Actions |
|---|---|---|
| `CREATED` | `ReadyView`: company, role, round, difficulty, duration, number of questions | Start → `POST …/start` |
| `IN_PROGRESS` | `QuestionView` + `AnswerForm` | Submit, Skip, End interview |
| `COMPLETED` | `SummaryView` "Completed" | Back to dashboard |
| `EXPIRED` | `SummaryView` "Time is up" | Back to dashboard |

Question view:

1. `GET …/current-question` → show "Question `position` of `total_questions`", the countdown, `topic`,
   `difficulty` and `question_text`.
2. **Submit** → `POST …/answers` `{ question_id, answer_text }`. **Skip** → the same with `answer_text: null`.
   **End interview** asks for confirmation, then `POST …/end`. Buttons are disabled while a request runs.
3. The response is the updated session. `IN_PROGRESS` → load the next question; otherwise → summary.

Countdown (`useCountdown.ts`):

* Starts from the `remaining_seconds` of the latest question response and counts down by one per second, for
  display only.
* At `0` it reloads the session; the backend answers `EXPIRED` and the summary appears. `remaining_seconds` is
  rounded up by the backend, so `0` means the time is really over.
* Never compute time from `started_at`, `expires_at` or the computer clock.

Stale screen (for example the same interview open in two tabs): `SESSION_ALREADY_STARTED` and
`SESSION_NOT_IN_PROGRESS` reload the session, and `QUESTION_NOT_CURRENT` reloads the question. No error is shown.

### 6.7 Summary (inside `/interviews/:sessionId`) — `SummaryView.tsx`

Shows exactly what the session contains: status label, company, role, round, difficulty, duration, answered,
skipped, total questions, started and ended times in local time. No score in Stage 1; answer review and AI feedback
come in Stage 2.

### 6.8 History — `/interviews?page=N` — `features/history/HistoryPage.tsx`

`GET /api/interviews?page_number=N&page_size=20`, one row per session **in the order received** (newest first):
company, role, round, difficulty, duration, status, "`answered_count` of `total_questions` answered", created time.
"Next page" appears when the page is full (20 rows); "Previous page" from page 2.

Status labels and buttons on session rows (`features/sessions/sessionStatus.ts`):

| `status` | Label | Button |
|---|---|---|
| `CREATED` | Not started | Continue |
| `IN_PROGRESS` | In progress | Continue |
| `COMPLETED` | Completed | View |
| `EXPIRED` | Time is up | View |

---

## 7. Error codes

Any error not listed shows its `detail` at the top of the form or page. A network failure or a `500` shows
"Something went wrong. Please try again."

| Code | HTTP | Screen | What the frontend does | Where |
|---|---|---|---|---|
| `EMAIL_ALREADY_REGISTERED` | 409 | Sign up | `detail` under the email field | `SignupPage.tsx` |
| `INVALID_CREDENTIALS` | 401 | Log in | `detail` at the top of the form | `LoginPage.tsx` |
| `INVALID_TOKEN` | 401 | any | delete the token, go to `/login` | `client.ts`, `AuthProvider.tsx` |
| `PROFILE_NOT_FOUND` | 404 | Profile | empty form; saving creates the profile | `ProfilePage.tsx` |
| `COMPANY_NOT_FOUND`, `ROLE_NOT_FOUND`, `NO_QUESTIONS_AVAILABLE` | 400 | Interview setup | `detail` at the top, keep the choices | `InterviewSetupForm.tsx` |
| `SESSION_NOT_FOUND` | 404 | Interview | "Interview not found" page with a link to the dashboard | `InterviewPage.tsx` |
| `SESSION_ALREADY_STARTED`, `SESSION_NOT_IN_PROGRESS` | 409 | Interview | reload the session and show its view | `staleSession.ts` |
| `QUESTION_NOT_CURRENT` | 409 | Interview | reload the current question | `AnswerForm.tsx` |
| `QUESTION_NOT_FOUND`, `NO_PENDING_QUESTION` | 404 / 409 | Interview | show `detail` (server data problem: report it) | `AsyncContent` |

---

## 8. API reference

🔒 = sends the token. Types are in `src/api/types.ts`; they mirror the backend `Form` / `Data` classes in
`backend/app/model/`. Live docs with every field: http://localhost:8000/docs.

| Method | Path | 🔒 | Frontend function | Sends | Returns |
|---|---|---|---|---|---|
| POST | `/api/auth/register` | | `authApi.register` | `RegisterForm` | 201 `UserData` |
| POST | `/api/auth/login` | | `authApi.login` | `LoginForm` | 200 `TokenData` |
| GET | `/api/auth/me` | 🔒 | `authApi.getMe` | | 200 `UserData` |
| GET | `/api/candidate-profiles/me` | 🔒 | `profileApi.getMine` | | 200 `CandidateProfileData` |
| PUT | `/api/candidate-profiles/me` | 🔒 | `profileApi.saveMine` | `CandidateProfileForm` | 200 `CandidateProfileData` |
| GET | `/api/interviews/setup-options` | | `interviewApi.getSetupOptions` | | 200 `SetupOptionsData` |
| POST | `/api/interviews` | 🔒 | `interviewApi.createSession` | `InterviewSessionForm` | 201 `InterviewSessionData` |
| GET | `/api/interviews?page_number=&page_size=` | 🔒 | `interviewApi.listSessions` | page 1+, size 1–100 | 200 `InterviewSessionData[]`, newest first |
| GET | `/api/interviews/{id}` | 🔒 | `interviewApi.getSession` | | 200 `InterviewSessionData` |
| POST | `/api/interviews/{id}/start` | 🔒 | `interviewApi.startSession` | | 200 `InterviewSessionData` |
| GET | `/api/interviews/{id}/current-question` | 🔒 | `interviewApi.getCurrentQuestion` | | 200 `CurrentQuestionData` |
| POST | `/api/interviews/{id}/answers` | 🔒 | `interviewApi.submitAnswer` | `AnswerForm` | 200 `InterviewSessionData` |
| POST | `/api/interviews/{id}/end` | 🔒 | `interviewApi.endSession` | | 200 `InterviewSessionData` |

* Dates are ISO 8601 strings in UTC (`"2026-12-07T10:00:00.123456Z"`); show them in local time.
* A field typed `| null` can be `null`: show `—` (`formatDateTime` does).
* Session responses carry `company_name` and `role_title`: show those, never look a name up by id.
* The API only grows. New fields may appear in responses: ignore what you do not use.
* Call paths exactly as listed, without a trailing slash (a trailing slash gets a `307` redirect).
* Render every text from the API as plain text. Never use `dangerouslySetInnerHTML` (lint blocks it).

---

## 9. Styling and the design hand-off

The base styling is one file, `src/styles/global.css`:

* **Design tokens** at the top (`:root`): colours, radius, spacing, content width. Change these first.
* **Class names** follow `block__element--modifier`: `.button--primary`, `.session-row__title`, `.field__error`.
* Shared pieces live in `components/ui`, `components/feedback` and `components/layout`. Restyle them once and
  every screen follows.

You may move to CSS Modules, Tailwind or a component library. Keep these, whatever the styling tool:

* The layers and folders in [section 4](#4-architecture), and the props of the shared components.
* The screens' data flow (`useApiData`, `useApiAction`, `AsyncContent`). A redesign changes markup and styles, not
  how data is loaded or sent.
* Accessibility: every input has a label (`FormField`), errors use `aria-invalid` and `role="alert"`, buttons are
  real `<button>`s, and the app works with the keyboard.
* Mobile: every screen must work at 375 px wide.

---

## 10. Coding conventions

* TypeScript `strict`. No `any` (lint blocks it). Type every function's inputs; return types where they help.
* **No comments in code.** If code needs a comment, rename or split it. Explanations go in this guide.
* Named exports only. One component per `.tsx` file, named like the file (`SessionList.tsx` → `SessionList`).
* Files: components `PascalCase.tsx`, hooks `useSomething.ts`, everything else `camelCase.ts`. Tests sit next to the
  file: `format.ts` → `format.test.ts`.
* Field names from the API stay `snake_case`, exactly as the backend sends them. Everything else is `camelCase`.
* URLs only from `app/paths.ts`. Fixed values (page sizes) are `UPPER_SNAKE_CASE` constants at the top of the file.
* Small components. When a screen grows, move a part into its own file in the same feature folder.
* Pure logic (conversions, choices) goes in a `.ts` file with a test, not inside a component.

---

## 11. Checklist for every frontend change

Go through this before every pull request.

**Rules**

- [ ] No business logic: nothing that the backend should decide (statuses, limits, time, validation, next question).
      If the screen needs it, ask the backend team to send it ([README_backend.md](README_backend.md)).
- [ ] No company, role, round, difficulty, duration or question limit is hard-coded.
- [ ] Every message shown for an error is the backend's `detail` or field message, except the generic network message.
- [ ] Every API call goes through a function in `api/*Api.ts`. Nothing else calls `fetch`.
- [ ] If the backend changed a request or response, `api/types.ts` matches it.

**Behaviour**

- [ ] Loading and error states are shown (`AsyncContent`); buttons are disabled while their request runs.
- [ ] A page refresh at any point shows the same state (everything comes from the backend or the URL).
- [ ] New error codes are handled as in [section 7](#7-error-codes), and the table is updated.
- [ ] Works at 375 px (mobile) and on desktop. Inputs have labels; the flow works with the keyboard.

**Code**

- [ ] The right folder and layer ([section 4](#4-architecture)). No comments, no `any`.
- [ ] Pure logic has a test next to it.
- [ ] `npm run lint`, `npm test` and `npm run build` all pass ([section 3](#3-run-build-and-test)).

**By hand, against the real backend** (the project running: `docker compose up -d --build --wait`)

- [ ] The flow you changed, from start to end, plus its error cases.
- [ ] For changes to login, the interview or shared code, the full run below.

Full run (about 5 minutes):

1. Sign up with an empty form (field errors), then for real (lands on the dashboard). Sign up again with the same
   email (error under the email field).
2. Log out, log in with a wrong password (error), then correctly.
3. Profile: save a bad resume link (error under the field), fix it, save, refresh (values kept).
4. New interview: change the company (role resets) and the duration (number of questions resets). Create a
   3-question interview.
5. Start, answer question 1, refresh (same question, countdown continues), skip question 2, answer question 3
   (summary "Completed", 2 answered, 1 skipped).
6. Create and start another interview, then make its time run out without waiting 15 minutes. Use its id from the
   URL in the command below. Then open the interview and watch the countdown reach 0 ("Time is up").
7. History lists every session in order; `/interviews/9999` shows "Interview not found".
8. Put a wrong value in `localStorage` key `intellihire.access_token` and refresh (back to `/login`).

```bash
docker compose exec -T postgres psql -U postgres -d intellihire -c "UPDATE interview_sessions SET expires_at = now() + interval '10 seconds' WHERE id = 2"
```

**Docs**

- [ ] This guide matches the change: screens ([section 6](#6-screens)), routes (5.4), error codes
      ([section 7](#7-error-codes)), API ([section 8](#8-api-reference)).

---

## 12. Adding a screen, step by step

Example: Stage 2 "answer review" for a finished interview.

1. **Backend first.** The endpoint and every value the screen shows must exist in the backend. If not, ask for
   them ([README_backend.md §11](README_backend.md#11-adding-a-feature-step-by-step)).
2. **Types and API:** add the request and response types to `api/types.ts` and one function per endpoint to the
   matching `api/*Api.ts` (or a new `api/<area>Api.ts`).
3. **Route:** add the path to `app/paths.ts` and the route to `app/AppRouter.tsx`, under `RequireAuth` or
   `GuestOnly`.
4. **Screen:** create `features/<feature>/<Feature>Page.tsx`. Load with `useApiData` + `AsyncContent`; send changes
   with `useApiAction`. Split bigger parts into their own files in the same folder.
5. **Reuse** `components/ui` and `components/feedback`. A new piece that two features need goes into `components/`.
6. **Pure logic** (conversions, choices) in a `.ts` file with a `.test.ts` next to it.
7. **Navigation:** link to the screen from `AppLayout` or the screen that leads to it.
8. **Checklist:** [section 11](#11-checklist-for-every-frontend-change), including the docs.
