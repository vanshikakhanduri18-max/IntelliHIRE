# IntelliHire — Backend Guide

How the backend is built, which rules it owns, and how to extend it without breaking anything.
Read this before changing any code in `backend/`. For setup, see [README.md](README.md).
For what the frontend shows and how it calls the API, see [README_frontend.md](README_frontend.md).

---

## Contents

1. [Ground rules](#1-ground-rules)
2. [Architecture](#2-architecture)
3. [Business rules](#3-business-rules)
4. [API summary and error codes](#4-api-summary-and-error-codes)
5. [Database](#5-database)
6. [Question bank](#6-question-bank)
7. [Security](#7-security)
8. [Coding conventions](#8-coding-conventions)
9. [Testing](#9-testing)
10. [Checklist for every backend change](#10-checklist-for-every-backend-change)
11. [Adding a feature, step by step](#11-adding-a-feature-step-by-step)
12. [Stage 2 hand-off](#12-stage-2-hand-off)
13. [Git workflow](#13-git-workflow)

---

## 1. Ground rules

1. **The backend owns every business rule.** Limits, validation, timers, statuses, ownership, what comes next.
   The frontend only displays what the backend sends ([README_frontend.md](README_frontend.md)). If a
   screen needs a decision, add it to the backend and send the result.
2. **One layering for all code**: controller → dto → flow → api → dao → pojo ([section 2](#2-architecture)).
3. **The API is append-only.** Never rename or remove a path, a response field or an error code. Add new ones.
4. **The SQL scripts in `backend/sql/` are the schema.** The code, the scripts and the tests must agree.
   A test fails if they drift apart.
5. **Every change ships with tests**, run on SQLite and on PostgreSQL before merging.

---

## 2. Architecture

### 2.1 Call direction

```
HTTP request
   │
   ▼
controller   FastAPI routes. One line per endpoint: hand the form to the dto.
   │
   ▼
dto          Transaction boundary (@transactional). Form → pojo, call flow/api, pojo → data.
   │
   ▼
flow         Use cases that need more than one api (e.g. register = user + empty profile).
   │
   ▼
api          Business rules for ONE table. Raises ApiException with an error code.
   │
   ▼
dao          SQL queries only. No rules, no exceptions.
   │
   ▼
pojo         SQLAlchemy table classes.
```

A layer only calls the layer directly below it. A dto may call an api directly when the use case touches
one table (for example `login` or `start_session`). Anything that touches two or more apis goes through a flow.

### 2.2 Folder structure

```
backend/
├── app/
│   ├── main.py                    create_app(): CORS, routers, error handler, startup schema check
│   ├── config/
│   │   ├── database.py            engine, session_factory, get_db_session (reads DATABASE_URL)
│   │   ├── settings.py            JWT_SECRET_KEY, JWT_EXPIRE_MINUTES, FRONTEND_ORIGIN
│   │   ├── dependencies.py        wiring: dto → flow → api → dao per request; get_current_user, CandidateId
│   │   └── schema.py              startup check that the database matches the code
│   ├── controller/                auth_controller, candidate_profile_controller, interview_controller
│   ├── dto/                       auth_dto, candidate_profile_dto, interview_dto, question_bank_dto
│   ├── flow/                      auth_flow, interview_flow, question_bank_flow
│   ├── api/                       user_api, candidate_profile_api, company_api, job_role_api,
│   │                              question_api, interview_session_api, session_question_api
│   ├── dao/                       base_dao + one dao per table
│   ├── pojo/                      base_pojo + one pojo per table
│   ├── model/
│   │   ├── enums.py               InterviewRound, Difficulty, InterviewDuration, SessionStatus, QuestionStatus
│   │   ├── form/                  request bodies (…Form)
│   │   └── data/                  response bodies (…Data)
│   ├── helper/conversion_helper.py   form → pojo and pojo → data
│   ├── exception/                 ApiException, ErrorCode base, one error-code enum per domain, handler
│   ├── util/                      time_util (utc_now), transaction_util (@transactional),
│   │                              password_util (Argon2), token_util (JWT)
│   └── script/load_questions.py   CSV → question bank
├── Dockerfile                     Python 3.12 image; docker-compose.yml adds live reload for development
├── requirements.txt               every package with its exact version
├── sql/                           001 → 004 schema scripts
├── data/questions.csv             curated question dataset
└── tests/
    ├── support/                   AuthClient, InterviewClient (HTTP helpers), seed data, schema helpers
    ├── unit/                      api, form and util tests, daos mocked
    └── integration/               HTTP → database tests, schema and contract tests
```

### 2.3 What each layer may do

| Layer | Must | Must not |
|---|---|---|
| controller | declare route, status code, inputs; call one dto method | validate, convert, query, catch exceptions |
| dto | be `@transactional`; convert forms/pojos/data via `conversion_helper` | contain business rules, run queries, return pojos |
| flow | orchestrate several apis in the right order | touch daos, forms or data classes |
| api | enforce the rules of its own table; `get_check_*` raises when missing | call other apis or other tables' daos |
| dao | build and run queries; `flush` after inserts | raise `ApiException`, commit, contain rules |
| pojo | describe columns and constraints | contain logic or ORM relationships |

### 2.4 One request, end to end: `POST /api/interviews`

1. **dependency** `get_current_user` reads the bearer token and loads the user (its own short transaction).
   `get_current_candidate_id` returns that user's id.
2. **controller** `create_session` receives a validated `InterviewSessionForm` and the `candidate_id`.
3. **dto** `create_session` opens the transaction and converts the form into an `InterviewSessionPojo`.
4. **flow** `create_session`:
   1. `CompanyApi.get_check`: the company exists
   2. `JobRoleApi.get_check_in_company`: the role exists **for that company**
   3. `QuestionApi.get_check_random_questions`: draws up to `max_questions` random matching questions
   4. `InterviewSessionApi.create`: saves the session with status `CREATED`
   5. `SessionQuestionApi.create_all`: saves the drawn questions with positions 1..N
5. **dto** converts the pojo to `InterviewSessionData`, the transaction commits, and FastAPI returns `201`.

If any step raises, the whole transaction rolls back. Nothing is half-saved.

### 2.5 Login wiring (read before touching `dependencies.py`)

```python
def get_current_user(credentials, auth_dto) -> UserData:            # 401 INVALID_TOKEN on any failure
    return auth_dto.get_me(credentials.credentials if credentials else "")

def get_current_candidate_id(current_user: CurrentUser) -> int:
    return current_user.id

CandidateId = Annotated[int, Depends(get_current_candidate_id)]     # every protected endpoint uses this
```

* All dtos of one request share **one** database session. `@transactional` calls `db_session.begin()`, which
  fails if something already queried outside a transaction. So: **never query outside a dto method**.
* Dependencies return **data classes, never pojos**. A pojo read after its transaction commits reloads itself
  and silently opens a new transaction, which breaks the next dto call.
* A protected endpoint only needs a `candidate_id: CandidateId` parameter. Nothing else is required.

---

## 3. Business rules

All of these live in the backend. The frontend never re-implements them.

### 3.1 Accounts and login

| Rule | Where |
|---|---|
| Email is stored lower-case, so `Asha@X.com` and `asha@x.com` are the same account | `RegisterForm`, `LoginForm` |
| One account per email; the database unique constraint decides (safe when two sign-ups race) | `UserApi.create` → `EMAIL_ALREADY_REGISTERED` |
| Password 8–128 characters, kept exactly as typed; full name 1–120 characters, trimmed | `RegisterForm` |
| Only an Argon2 hash is stored; the password is never returned or logged | `UserApi.create`, `password_util` |
| Registering also creates an empty candidate profile, in the same transaction | `AuthFlow.register` |
| A wrong email and a wrong password give the same answer | `UserApi.get_check_by_credentials` → `INVALID_CREDENTIALS` |
| Login returns a JWT (HS256, claims `sub` = user id, `exp`), valid for `JWT_EXPIRE_MINUTES` | `token_util` |
| A missing, malformed, expired or foreign-signed token, or one whose user no longer exists, is rejected | `UserApi.get_check_by_token` → `INVALID_TOKEN` |
| Sessions are stateless: logout = the frontend deletes the token | — |

### 3.2 Candidate profile

| Rule | Where |
|---|---|
| One profile per user (`candidate_profiles.user_id` is unique) | schema |
| `PUT` replaces the whole profile: a missing field becomes `null`, `experience_years` becomes `0` | `CandidateProfileApi.save` |
| Blank text (`""`, spaces) is saved as `null` | `CandidateProfileForm` |
| `phone` 7–20 chars (digits, spaces, `-`, optional leading `+`); `graduation_year` 1950–2100; `experience_years` 0–60; `college` ≤ 200; `target_role` ≤ 120; `skills` ≤ 2000; `resume_url` http(s), ≤ 500 | `CandidateProfileForm` |
| `GET` returns `404 PROFILE_NOT_FOUND` only for users created outside the API; `PUT` creates the missing profile | `CandidateProfileApi` |

### 3.3 Interview configuration

| Rule | Value |
|---|---|
| Rounds | `HR`, `TECHNICAL`, `CODING`, `SYSTEM_DESIGN`, `BEHAVIORAL` |
| Difficulties | `EASY`, `MEDIUM`, `HARD` |
| Durations | `15`, `30`, `60` minutes |
| Question limit | `max_questions` between 1 and `duration / 3` → 15 min: 5, 30 min: 10, 60 min: 20 |
| Role | must belong to the chosen company |
| Questions | drawn randomly from `questions` matching company + role + round + difficulty |
| Fewer questions in the bank than requested | the session uses what exists (`total_questions` < `max_questions`) |
| No matching question at all | rejected with `NO_QUESTIONS_AVAILABLE` |

`GET /api/interviews/setup-options` sends all of these lists to the frontend, including `max_questions` per duration.
Change a rule here and every screen follows.

### 3.4 Session lifecycle

```
             POST /start                 last question answered / POST /end
 CREATED ─────────────────► IN_PROGRESS ───────────────────────────────────► COMPLETED
                                 │
                                 │ duration is over (checked on every request)
                                 ▼
                              EXPIRED
```

| Status | Meaning |
|---|---|
| `CREATED` | configuration saved and questions drawn; timer not running |
| `IN_PROGRESS` | timer running (`expires_at = started_at + duration`); `remaining_seconds` is filled, rounded up, so it is `0` only once the time is over |
| `COMPLETED` | every question answered or skipped, or the candidate ended early |
| `EXPIRED` | time ran out before completion; `ended_at = expires_at` |

The backend is the only clock. Any request on a session whose time is up turns it `EXPIRED` first.

### 3.5 Answering

* Questions are served one at a time, in `position` order (the first `PENDING` question is the current one).
* An answer must carry the `question_id` of the **current** question. A double click or a retry sends the previous
  question's id and is rejected with `QUESTION_NOT_CURRENT`, so a question is never skipped by accident.
* A blank or missing `answer_text` marks the question `SKIPPED`; otherwise it is `ANSWERED`. Maximum 10,000 characters.
* Answers are stored in `interview_session_questions.answer_text`, ready for Stage 2 evaluation.

### 3.6 Ownership

Every session belongs to the candidate whose token created it. A request for another candidate's session returns
`404 SESSION_NOT_FOUND` (not `403`), so session ids cannot be probed.

### 3.7 Question bank

* Every company + role offered must have at least **20** questions for each round × difficulty, so a 60-minute
  session is always full. A test enforces this on `data/questions.csv`.
* Questions used by a session are never hard-deleted (the foreign key blocks it).

---

## 4. API summary and error codes

Request and response shapes are the `Form` and `Data` classes in `app/model/`. The frontend mirrors them in
`frontend/src/api/types.ts` ([README_frontend.md §8](README_frontend.md#8-api-reference)).
Live docs: `http://localhost:8000/docs`.

| Method | Path | Login | Success | Business errors |
|---|---|---|---|---|
| POST | `/api/auth/register` | — | 201 `UserData` | `EMAIL_ALREADY_REGISTERED` |
| POST | `/api/auth/login` | — | 200 `TokenData` | `INVALID_CREDENTIALS` |
| GET | `/api/auth/me` | ✔ | 200 `UserData` | `INVALID_TOKEN` |
| GET | `/api/candidate-profiles/me` | ✔ | 200 `CandidateProfileData` | `INVALID_TOKEN`, `PROFILE_NOT_FOUND` |
| PUT | `/api/candidate-profiles/me` | ✔ | 200 `CandidateProfileData` | `INVALID_TOKEN` |
| GET | `/api/interviews/setup-options` | — | 200 `SetupOptionsData` | — |
| POST | `/api/interviews` | ✔ | 201 `InterviewSessionData` | `COMPANY_NOT_FOUND`, `ROLE_NOT_FOUND`, `NO_QUESTIONS_AVAILABLE` |
| GET | `/api/interviews?page_number=1&page_size=20` | ✔ | 200 `InterviewSessionData[]` | — |
| GET | `/api/interviews/{session_id}` | ✔ | 200 `InterviewSessionData` | `SESSION_NOT_FOUND` |
| POST | `/api/interviews/{session_id}/start` | ✔ | 200 `InterviewSessionData` | `SESSION_NOT_FOUND`, `SESSION_ALREADY_STARTED` |
| GET | `/api/interviews/{session_id}/current-question` | ✔ | 200 `CurrentQuestionData` | `SESSION_NOT_FOUND`, `SESSION_NOT_IN_PROGRESS` |
| POST | `/api/interviews/{session_id}/answers` | ✔ | 200 `InterviewSessionData` | `SESSION_NOT_FOUND`, `SESSION_NOT_IN_PROGRESS`, `QUESTION_NOT_CURRENT` |
| POST | `/api/interviews/{session_id}/end` | ✔ | 200 `InterviewSessionData` | `SESSION_NOT_FOUND`, `SESSION_NOT_IN_PROGRESS` |

Every ✔ endpoint can also return `401 INVALID_TOKEN`. Every endpoint with a body or query can return `422`.

### 4.1 Error format

Business errors (`ApiException`):

```json
{ "code": "SESSION_NOT_IN_PROGRESS", "detail": "Interview session 12 is EXPIRED, not IN_PROGRESS" }
```

Request validation errors (FastAPI, `422`):

```json
{ "detail": [ { "loc": ["body", "password"], "msg": "String should have at least 8 characters", "type": "string_too_short" } ] }
```

Only `ApiException` has a custom handler. Never raise `HTTPException` below the controller.

### 4.2 Error codes (append-only)

| Code | HTTP | Enum | When |
|---|---|---|---|
| `EMAIL_ALREADY_REGISTERED` | 409 | `AuthErrorCode` | register with an email that already has an account |
| `INVALID_CREDENTIALS` | 401 | `AuthErrorCode` | login with a wrong email or password |
| `INVALID_TOKEN` | 401 | `AuthErrorCode` | token missing, malformed, expired, wrongly signed, or its user was deleted |
| `PROFILE_NOT_FOUND` | 404 | `ProfileErrorCode` | the user has no profile row |
| `COMPANY_NOT_FOUND` | 400 | `QuestionBankErrorCode` | `company_id` does not exist |
| `ROLE_NOT_FOUND` | 400 | `QuestionBankErrorCode` | `role_id` does not exist for that company |
| `NO_QUESTIONS_AVAILABLE` | 400 | `QuestionBankErrorCode` | no question for company + role + round + difficulty |
| `QUESTION_NOT_FOUND` | 404 | `QuestionBankErrorCode` | a stored question id no longer exists |
| `SESSION_NOT_FOUND` | 404 | `InterviewErrorCode` | session does not exist or belongs to another candidate |
| `SESSION_ALREADY_STARTED` | 409 | `InterviewErrorCode` | `start` on a session that is not `CREATED` |
| `SESSION_NOT_IN_PROGRESS` | 409 | `InterviewErrorCode` | question/answer/end on a session that is not `IN_PROGRESS` (includes expired) |
| `NO_PENDING_QUESTION` | 409 | `InterviewErrorCode` | an in-progress session has no pending question (data inconsistency) |
| `QUESTION_NOT_CURRENT` | 409 | `InterviewErrorCode` | answer sent for a question that is not the current one |

---

## 5. Database

### 5.1 Scripts

`backend/sql/` holds the whole schema. Scripts run in order and can each be run again safely (`IF NOT EXISTS`).

| Script | Creates |
|---|---|
| `001_question_bank_and_sessions.sql` | `companies`, `job_roles`, `questions`, `interview_sessions`, `interview_session_questions` |
| `002_users_and_profiles.sql` | `users`, `candidate_profiles` |
| `003_pgvector.sql` | the `vector` extension |
| `004_link_sessions_to_users.sql` | foreign key `interview_sessions.candidate_id → users.id` |

`docker compose up` runs them automatically the first time (empty data volume). To apply a new script to an
existing database (macOS / Linux terminal or Windows PowerShell):

```bash
docker compose exec postgres sh -c 'for script in /sql/*.sql; do psql -v ON_ERROR_STOP=1 -U postgres -d intellihire -f "$script"; done'
```

Start over with an empty database: `docker compose down -v`, then `docker compose up -d --build --wait`. The
scripts run again and the questions are loaded again.

### 5.2 Tables

| Table | Columns | Notes |
|---|---|---|
| `companies` | `id`, `name` (unique) | |
| `job_roles` | `id`, `company_id` → companies, `title` | `title` unique per company |
| `questions` | `id`, `company_id` → companies, `role_id` → job_roles, `round`, `difficulty`, `topic`, `question_text`, `source_url` (nullable) | `round`/`difficulty` checked against the enum values, upper case |
| `users` | `id`, `email` (unique, lower case), `password_hash`, `full_name`, `created_at` | `id` must stay `INTEGER`: sessions store it |
| `candidate_profiles` | `id`, `user_id` (unique) → users `ON DELETE CASCADE`, `phone`, `college`, `graduation_year`, `experience_years`, `target_role`, `skills`, `resume_url`, `updated_at` | every column except `experience_years` and `updated_at` is nullable |
| `interview_sessions` | `id`, `candidate_id` → users, `company_id`, `role_id`, `round`, `difficulty`, `duration_minutes`, `max_questions`, `total_questions`, `answered_count`, `skipped_count`, `status`, `created_at`, `started_at`, `expires_at`, `ended_at` | one row per attempt: configuration + progress |
| `interview_session_questions` | `id`, `session_id` → sessions `ON DELETE CASCADE`, `question_id` → questions, `position`, `status`, `answer_text`, `answered_at` | the drawn questions and the answers; `(session_id, position)` and `(session_id, question_id)` unique |

All times are `TIMESTAMPTZ` in UTC. Enums are `VARCHAR(32)` with a `CHECK` constraint.

### 5.3 Changing the schema

* **Never rename or remove** an existing column. The app checks the schema at startup and refuses to start with
  a clear message, e.g. `Database schema does not match the scripts in backend/sql: column 'questions.question_text' is missing`.
* Added columns must be nullable or have a default, so older code keeps working.
* A new table means: a new numbered script (`005_….sql`, re-runnable), a pojo, a dao, and an entry in
  `config/schema.py` if the app depends on it. Add the script to `TABLE_SCRIPTS` in `tests/integration/test_sql_scripts.py`;
  that test fails if the script and the pojos describe different tables.
* Constraint names follow `pk_`, `fk_`, `uq_`, `ck_`, `ix_` (generated by `BasePojo`; use the same names in SQL).

### 5.4 pgvector

`003` only enables the extension. When the embedding model is chosen, add a nullable column, for example for
`all-MiniLM-L6-v2`:

```sql
ALTER TABLE questions ADD COLUMN IF NOT EXISTS embedding vector(384);
```

A test proves that an added `embedding` column does not affect interview sessions.

---

## 6. Question bank

### 6.1 Dataset

`backend/data/questions.csv`, one question per row:

```
company,role,round,difficulty,topic,question_text,source_url
Amazon,SDE-1,TECHNICAL,EASY,Operating Systems,What is the difference between a process and a thread?,
```

* Coverage: Amazon SDE-1, Google Software Engineer, Microsoft Software Engineer; **20 questions per round × difficulty**
  (900 questions). CODING questions link to the matching LeetCode problem.
* `round` and `difficulty` are upper case, from the lists in 3.3. Quote any field that contains a comma.
* To offer a new company or role, add 20 rows for each of its 15 round × difficulty combinations.

### 6.2 Loading

The backend container loads `data/questions.csv` every time it starts. To load it by hand, for example right after
editing the file:

```bash
docker compose exec backend python -m app.script.load_questions data/questions.csv
```

It prints a line such as `Loaded data/questions.csv: 20 questions inserted, 900 already existed`.

* Creates missing companies and roles and inserts new questions. Skips a question that the same company + role already has,
  so it is safe to run again after adding rows.
* Every row is validated before anything is written. A bad row stops the load and names its line number.
* The whole file is one transaction, through the normal dto → flow → api → dao layers (no raw SQL).

---

## 7. Security

* Passwords: Argon2 (`pwdlib`), 8–128 characters. Never return, log or store the plain password.
* Tokens: JWT HS256 signed with `JWT_SECRET_KEY`. With `APP_ENV=production` the app refuses to start without it.
  Use at least 32 random bytes: `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
* CORS: only `FRONTEND_ORIGIN` may call the API from a browser.
* Login gives the same error for a wrong email and a wrong password. Other users' sessions answer `404`, not `403`.
* Known trade-off: `register` still reveals that an email exists (`409`), as the product requires.

---

## 8. Coding conventions

Follow these everywhere so the backend reads as if one person wrote it.

### 8.1 Layers and files

| Kind | File | Class / object | Example |
|---|---|---|---|
| Controller | `controller/<feature>_controller.py` | `router = APIRouter(prefix="/api/<feature>s")` | `interview_controller.py` |
| Dto | `dto/<feature>_dto.py` | `<Feature>Dto` | `InterviewDto` |
| Flow | `flow/<feature>_flow.py` | `<Feature>Flow` | `AuthFlow` |
| Api | `api/<table>_api.py` | `<Table>Api` | `UserApi` |
| Dao | `dao/<table>_dao.py` | `<Table>Dao(BaseDao[<Table>Pojo])` | `UserDao` |
| Pojo | `pojo/<table>_pojo.py` | `<Table>Pojo(BasePojo)` | `UserPojo` |
| Request body | `model/form/<feature>_form.py` | `<Something>Form` | `RegisterForm` |
| Response body | `model/data/<feature>_data.py` | `<Something>Data` | `UserData` |
| Enums | `model/enums.py` | `StrEnum` / `IntEnum` | `SessionStatus` |
| Error codes | `exception/<domain>_error_code.py` | `<Domain>ErrorCode(ErrorCode)` | `AuthErrorCode` |
| Conversions | `helper/conversion_helper.py` | `to_<target>(source)` functions | `to_user_data` |
| Wiring | `config/dependencies.py` | `get_<feature>_dto` + `Annotated` alias | `AuthDtoDependency` |

### 8.2 Naming methods

| Prefix | Layer | Meaning |
|---|---|---|
| `select_*`, `insert`, `insert_all` | dao | run a query; `select_*` may return `None` / empty list |
| `get_check*` | api | fetch **or raise** `ApiException`; never returns `None` |
| `get_*` | api / flow | fetch, no "missing" error |
| `create*`, `start`, `end`, `save*`, `record_*` | api | change state, named after the business action |
| `to_*` | helper | convert one object into another |
| `_*` | any | private helper used only inside the class/module |

* Names say what happens: `get_check_in_progress`, `_expire_if_time_is_up`, `get_check_by_credentials`.
  If a function needs a comment, rename or split it instead.
* Full words, no abbreviations: `session_question`, not `sq`. Constants `UPPER_SNAKE_CASE`; booleans read as questions.

### 8.3 Functions

* Public methods are short (about 1–8 lines) and read like a list of steps. Push detail into private `_methods`
  (at most about 30 lines).
* One level of abstraction per function. A flow method only calls apis; an api method only calls its dao and helpers.
* Type hints on every parameter and return value (`X | None`, `list[X]`).
* No comments or docstrings in code. Explanations go in this guide.

### 8.4 Validation and errors

* **Form** validates everything that needs no database: types, ranges, enum values, cross-field rules.
* **Api** validates everything that needs the database or the current state: exists, belongs to, status.
* Raise `ApiException(<Domain>ErrorCode.<CODE>, **message_params)`. New domain → new `<Domain>ErrorCode` enum.
* Never `except Exception`. Catch only a specific error you turn into an error code (e.g. `IntegrityError` →
  `EMAIL_ALREADY_REGISTERED`). Everything else reaches the handler, so the transaction rolls back.

### 8.5 Database code

* Every table: `id SERIAL` primary key; plural snake_case table names.
* Foreign keys are plain integer columns. **No ORM `relationship()`**; fetch related rows through their api.
* Times: `TIMESTAMPTZ` in UTC; always `utc_now()`, never `datetime.now()`.
* Only the dto commits. Every public dto method is `@transactional` and the dto gets `db_session` in its constructor.
  A dao may `flush` to get ids, never `commit`.

### 8.6 Formatting

* `ruff format` and `ruff check` with `pyproject.toml` (line length 120, sorted imports):
  `docker compose exec backend ruff format`, then `docker compose exec backend ruff check`.
* Absolute imports (`from app.api.user_api import UserApi`), no wildcard imports.

### 8.7 Dependencies

* `requirements.txt` lists every package, including the packages they depend on, with an exact version (`==`).
  Every computer and every container installs exactly the same code.
* To add a package: `docker compose exec backend pip install <name>`, then run
  `docker compose exec backend pip freeze` and copy the new lines (with their `==` versions) into
  `requirements.txt`. Run the start command (`docker compose up -d --build --wait`) and the tests.
* To upgrade a package: change its version in `requirements.txt`, run the start command and the tests. If pip
  reports a conflict, upgrade the package it names in the same way.

---

## 9. Testing

Run from the project folder while the project is running ([README.md §3](README.md#3-set-it-up-on-your-computer)).
The commands are the same on every system. The first runs on SQLite (fast, no database needed), the second on
PostgreSQL:

```bash
docker compose exec backend python -m pytest
docker compose exec -e TEST_DATABASE_URL=postgresql://postgres:postgres@postgres:5432/intellihire_test backend python -m pytest
```

Coverage of every line and branch in `app/`, listing only the files with gaps (add the `-e TEST_DATABASE_URL=…`
part to measure on PostgreSQL):

```bash
docker compose exec backend python -m pytest --cov=app --cov-branch --cov-report=term-missing:skip-covered
```

| Test type | Folder | What it covers | How |
|---|---|---|---|
| Unit | `tests/unit/` | api rules, form validation, utils, settings | `Mock(spec=<Table>Dao)`, no database |
| Integration | `tests/integration/` | HTTP → controller → … → database | `AuthClient` / `InterviewClient` with a real login token |
| Contract | `test_sql_scripts.py`, `test_schema_contract.py`, `test_load_questions.py` | scripts = code, startup schema check, dataset coverage | real database |

* PostgreSQL-only tests (the SQL scripts) are skipped on SQLite. Run both before a pull request.
* Coverage is 100% of lines and branches on both databases. Keep it there: a missing line is a rule nobody checks.
* The tests drop and recreate tables: `TEST_DATABASE_URL` must point at `intellihire_test`, never `intellihire`.
* Names describe behaviour: `test_<action>_<expected_result>`, e.g. `test_login_gives_the_same_answer_for_a_wrong_password_and_an_unknown_email`.
* Arrange / act / assert, separated by blank lines. One behaviour per test.
* Assert the response **and** what was stored when a test changes data. Assert error **codes**, not only status codes.

### 9.1 Without Docker

Optional, for example so your editor can autocomplete imports or run a debugger. You need Python 3.11 or newer.
Keep the database in Docker and free port 8000 first:

```bash
docker compose up -d --wait postgres
docker compose stop backend
```

macOS / Linux:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Windows (PowerShell):

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

* If PowerShell says running scripts is disabled, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.
* Outside Docker the backend finds the database at `localhost:5432` by itself. Load the questions with
  `python -m app.script.load_questions data/questions.csv` if the database is new.
* Tests: `python -m pytest`. For PostgreSQL, set `TEST_DATABASE_URL` to
  `postgresql://postgres:postgres@localhost:5432/intellihire_test` first (macOS / Linux: put
  `TEST_DATABASE_URL=… ` before the command; PowerShell: `$env:TEST_DATABASE_URL = "…"`).
* Back to Docker: stop `uvicorn` with `Ctrl+C` and run the start command.

---

## 10. Checklist for every backend change

Go through this before every pull request.

**Rules and design**

- [ ] Every new or changed business rule lives in the backend and is written in [section 3](#3-business-rules).
- [ ] Code sits in the right layer ([2.3](#23-what-each-layer-may-do)). No query outside a dto method; dependencies
      return data classes, never pojos.
- [ ] The API only grows: no path, response field or error code renamed or removed. New error codes are appended to
      their enum and listed in [4.2](#42-error-codes-append-only).
- [ ] Every value a screen needs is in a response, ready to show. The frontend computes nothing.

**Database** (only if you changed it)

- [ ] A new numbered, re-runnable script in `backend/sql/`. Never edit a script that has already run somewhere.
- [ ] No column renamed or removed; new columns are nullable or have a default.
- [ ] Pojo, dao and `config/schema.py` updated; `test_sql_scripts.py` passes on PostgreSQL.
- [ ] `questions.csv` changed → `load_questions` runs cleanly and `test_load_questions.py` (20 per combination) passes.

**Code**

- [ ] Naming and size rules from [section 8](#8-coding-conventions): no comments or docstrings, type hints
      everywhere, short public methods.
- [ ] Unit tests for new api and form rules; integration tests through the HTTP clients; error codes asserted.
- [ ] `ruff format` and `ruff check` are clean.
- [ ] New or upgraded packages are pinned with `==` in `requirements.txt` ([8.7](#87-dependencies)).
- [ ] `python -m pytest` passes on SQLite **and** on PostgreSQL ([section 9](#9-testing)), and coverage stays at
      100%.

**By hand**

- [ ] The changed endpoints work at http://localhost:8000/docs, including their error cases.
- [ ] If the change reaches a screen, run the frontend and go through that flow
      ([README_frontend.md §11](README_frontend.md#11-checklist-for-every-frontend-change)).

**Frontend and docs**

- [ ] A request or response changed → `frontend/src/api/types.ts` and the matching `frontend/src/api/*Api.ts`
      function are updated, or the pull request tells the frontend team exactly what changed.
- [ ] This guide is updated: rules (3), endpoints and error codes (4), tables (5). Screen behaviour, error handling
      and the API table for the frontend are in [README_frontend.md](README_frontend.md) sections 6–8.

---

## 11. Adding a feature, step by step

Example: Stage 2 "evaluate a finished session".

1. **Rules first.** Write the new rules in [section 3](#3-business-rules) of this guide.
2. **Table** (if needed): `sql/005_….sql` + pojo + dao (see 5.3).
3. **Error codes**: a new `<Domain>ErrorCode` enum, or new members appended to an existing one.
4. **Api** per table (rules + `get_check_*`), a **flow** if two or more apis are involved.
5. **Form / Data** classes, `to_*` functions in `conversion_helper.py`.
6. **Dto** method with `@transactional`, wired in `config/dependencies.py`.
7. **Controller** with one line per endpoint; protected endpoints take `candidate_id: CandidateId`.
   New router → `app.include_router(...)` in `main.py`.
8. **Tests**: unit tests for the api and form; integration tests through a client in `tests/support/`.
9. **Frontend**: types in `frontend/src/api/types.ts` and a function in `frontend/src/api/*Api.ts`, or a clear
   request to the frontend team.
10. **Docs**: endpoint and error codes in [section 4](#4-api-summary-and-error-codes); screen behaviour in
   [README_frontend.md](README_frontend.md).
11. The [checklist](#10-checklist-for-every-backend-change), then the pull request.

---

## 12. Stage 2 hand-off

* Every answer is in `interview_session_questions` (`answer_text`, `status`, `answered_at`), linked to the question
  (`question_id`) and to the session configuration (`interview_sessions`).
* A `COMPLETED` or `EXPIRED` session never changes again. Evaluate it once it has one of those statuses.
* Semantic retrieval: add the `embedding` column (5.4). The interview module ignores it.

---

## 13. Git workflow

* One shared repository, one branch per member, e.g. `feature/member-2-auth`.
* Small commits with clear messages: `Add candidate profile endpoints`.
* Before a pull request: the [checklist](#10-checklist-for-every-backend-change) (backend) or
  [README_frontend.md §11](README_frontend.md#11-checklist-for-every-frontend-change) (frontend).
* Merge into `main` only after review and green tests.
