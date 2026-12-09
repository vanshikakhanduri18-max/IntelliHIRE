# IntelliHire

IntelliHire is an AI mock-interview platform. A candidate creates an account, chooses a company, a job role, an
interview round, a difficulty and a duration, and then answers interview questions one at a time against a timer.
Every interview is saved, so the candidate can come back to their history at any time.

---

## 1. Where the project stands

**Stage 1** (this repository) builds the foundation: accounts, candidate profiles, the question bank and timed
interview sessions. The backend is complete and tested. The frontend is a complete, working base app with plain
styling, ready for the final design. **Stage 2** adds AI evaluation of the answers.

| Stage 1 checklist | Backend | Frontend |
|---|---|---|
| Candidate can register or log in | ✅ | ✅ |
| Candidate can open the dashboard | ✅ | ✅ |
| Candidate can select a company, job role, interview round and difficulty | ✅ | ✅ |
| Candidate can choose interview duration and question limit | ✅ 15 / 30 / 60 minutes, up to 5 / 10 / 20 questions | ✅ |
| Candidate can start an interview session | ✅ | ✅ |
| Questions are retrieved from the database | ✅ 900 curated questions | ✅ |
| Session details and progress are saved | ✅ | ✅ history and summary |
| Final visual design | — | to do |

---

## 2. How it is built

```
 Browser
    │
    ▼
 frontend   React + TypeScript (Vite), http://localhost:5173
    │       shows what the backend sends
    │  JSON over HTTP, login token in every request
    ▼
 backend    Python FastAPI, http://localhost:8000
    │       owns every business rule: limits, timer, statuses, validation
    ▼
 postgres   PostgreSQL 16 + pgvector, port 5432
```

All three run in Docker containers with fixed versions (Python 3.12, Node 24, PostgreSQL 16) and exactly
pinned packages, so the project behaves the same on every computer.

**The one rule for the whole project:** all business logic lives in the backend. The frontend only shows what the
backend sends and sends back what the user typed or clicked. If a screen needs a decision, the backend makes it.

The question bank has 900 curated questions: Amazon (SDE-1), Google (Software Engineer) and Microsoft (Software
Engineer), with 20 questions for every round (HR, Technical, Coding, System Design, Behavioral) and difficulty
(Easy, Medium, Hard).

---

## 3. Set it up on your computer

You only need **Docker**. Python, Node.js and PostgreSQL all run inside it, so the steps are the same on Windows,
macOS and Linux.

| System | Install | Check with |
|---|---|---|
| Windows | Docker Desktop (its installer also sets up WSL 2) | `docker compose version` |
| macOS | Docker Desktop | `docker compose version` |
| Linux | Docker Engine with the Compose plugin | `docker compose version` |

Make sure Docker is running, open a terminal in the project folder (the one with this file), and run:

```bash
docker compose up -d --build --wait
```

The first run takes a few minutes: it downloads the base images and installs every package. When the command
finishes, everything is ready. It has:

1. started PostgreSQL and created the databases and tables,
2. loaded the 900 interview questions,
3. started the backend and the frontend.

Then open **http://localhost:5173**, sign up, and start an interview.

| What | Address |
|---|---|
| The app | http://localhost:5173 |
| The API | http://localhost:8000 |
| Interactive API docs (try every endpoint) | http://localhost:8000/docs |
| Database | `postgresql://postgres:postgres@localhost:5432/intellihire` |
| Test database | `postgresql://postgres:postgres@localhost:5432/intellihire_test` |

### Everyday commands

Run them from the project folder. They are the same on every system.

| To | Run |
|---|---|
| Start everything (also after pulling new code) | `docker compose up -d --build --wait` |
| Stop everything (your data is kept) | `docker compose down` |
| See what is running | `docker compose ps` |
| Follow the backend log (`Ctrl+C` to stop following) | `docker compose logs -f backend` |
| Follow the frontend log | `docker compose logs -f frontend` |
| Wipe the database and start fresh (deletes all data) | `docker compose down -v`, then the start command |

### Changing code

* Changes in `backend/app/` and `frontend/src/` apply by themselves: the backend restarts and the page updates.
* After changing packages (`backend/requirements.txt`, `frontend/package.json`) or configuration
  (`Dockerfile`, `vite.config.ts`, `tsconfig*.json`, `index.html`, `frontend/.env`), run the start command again. It
  rebuilds only what changed.
* Your editor may want the packages installed on your computer for autocompletion. That is optional: see
  "Without Docker" in [README_backend.md](README_backend.md#91-without-docker) and
  [README_frontend.md](README_frontend.md#31-without-docker).

### If something goes wrong

| Problem | Fix |
|---|---|
| "Cannot connect to the Docker daemon" | Start Docker Desktop (or the Docker service on Linux) and run the command again. |
| A port (5173, 8000 or 5432) "is already allocated" | Another program uses it, often a local PostgreSQL or a second copy of this project. Stop it and run the start command again. |
| Every screen says "Something went wrong" | Run `docker compose ps`. If the backend is not healthy, read `docker compose logs backend`. Also open `localhost:5173`, not `127.0.0.1:5173`. |
| The backend log says "Database schema does not match the scripts in backend/sql" | Your database is older than the code: `docker compose down -v`, then the start command. |
| Linux: "permission denied" on the Docker socket | Add yourself to the `docker` group (`sudo usermod -aG docker $USER`), log out and back in. |
| The database log shows `/bin/sh^M` or "bad interpreter" | `docker/initdb.sh` got Windows line endings. Save it with LF line endings (the repository's `.gitattributes` keeps it that way), then `docker compose down -v` and the start command. |

---

## 4. Configuration

Every default works on your computer. In Docker, the backend's settings are in `docker-compose.yml`
(`services.backend.environment`). Change them only for another setup or for production.

| Variable | Used by | Default | Notes |
|---|---|---|---|
| `DATABASE_URL` | backend | the `postgres` container | `postgres://…` and `postgresql://…` also work |
| `JWT_SECRET_KEY` | backend | a local development key | **required in production**: with `APP_ENV=production` the backend refuses to start without it |
| `APP_ENV` | backend | unset | set to `production` in production |
| `JWT_EXPIRE_MINUTES` | backend | `60` | how long a login lasts |
| `FRONTEND_ORIGIN` | backend | `http://localhost:5173` | the only browser address allowed to call the API |
| `VITE_API_BASE_URL` | frontend | `http://localhost:8000` | optional: copy `frontend/.env.example` to `frontend/.env` to change it |

---

## 5. Tests and checks

Run these from the project folder while the project is running. They work the same on every system.

Backend tests on SQLite, then on PostgreSQL, then the code style check:

```bash
docker compose exec backend python -m pytest
docker compose exec -e TEST_DATABASE_URL=postgresql://postgres:postgres@postgres:5432/intellihire_test backend python -m pytest
docker compose exec backend ruff format
docker compose exec backend ruff check
```

Frontend lint, tests and production build:

```bash
docker compose exec frontend npm run lint
docker compose exec frontend npm test
docker compose exec frontend npm run build
```

The PostgreSQL run also proves that the SQL scripts build exactly the tables the code expects. The tests drop and
recreate tables, so `TEST_DATABASE_URL` must always point at `intellihire_test`, never at `intellihire`.

Before every pull request, go through the checklist for the side you changed:
[backend](README_backend.md#10-checklist-for-every-backend-change),
[frontend](README_frontend.md#11-checklist-for-every-frontend-change).

---

## 6. Project layout

```
.
├── README.md               this file: the project and how to set it up
├── README_backend.md       backend guide: architecture, rules, database, conventions, checklist
├── README_frontend.md      frontend guide: architecture, screens, API, conventions, checklist
├── docker-compose.yml      the whole project: postgres, backend and frontend containers
├── docker/initdb.sh        first database start: creates the test database and runs backend/sql/*.sql
├── .gitattributes          keeps shell scripts with LF line endings on every system
├── backend/
│   ├── Dockerfile          Python 3.12 image with the pinned packages
│   ├── app/                FastAPI application (layers in README_backend.md §2)
│   ├── sql/                database schema scripts, run in order 001 → 004
│   ├── data/questions.csv  curated question bank, loaded on every backend start
│   ├── tests/              unit and integration tests
│   ├── requirements.txt    every package with its exact version
│   └── pyproject.toml      pytest and ruff settings
└── frontend/
    ├── Dockerfile          Node 24 image with the locked packages
    ├── src/                React application (layers in README_frontend.md §4)
    ├── package.json        scripts and dependencies (exact versions in package-lock.json)
    └── .env.example        optional settings; copy to .env to change them
```

---

## 7. Documents

| Read | If you… |
|---|---|
| **README.md** (this file) | are new to the project or setting it up |
| [README_backend.md](README_backend.md) | change anything in `backend/`: how it is built, every business rule, the database, error codes, coding and testing rules, and what to check before a pull request |
| [README_frontend.md](README_frontend.md) | change anything in `frontend/`: how it is built, every screen, the API it calls, how to restyle it, and what to check before a pull request |

---

## 8. Team and workflow

| Member | Area | Status |
|---|---|---|
| Member 1 | React frontend | base app done; next: the final design on top of it ([README_frontend.md §9](README_frontend.md#9-styling-and-the-design-hand-off)) |
| Member 2 | FastAPI backend and authentication | done |
| Member 3 | PostgreSQL and question bank | done |
| Member 4 | Interview session management | done |

One shared repository, one feature branch per member, a pull request for every change, and a merge into `main`
only after review and green tests ([README_backend.md §13](README_backend.md#13-git-workflow)).
