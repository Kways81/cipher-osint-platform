# Cipher

A full-stack OSINT and case-management platform: analysts open investigations,
add entities (people, organisations, locations), link them in a relationship
graph, run open-source lookups, keep encrypted notes, and get risk scores and
anomaly alerts from an R analytics layer.

> **Demo data is fictional.** Every person, organisation and case in the seed
> data is invented. Cipher is a portfolio/learning project —
> it is not for profiling real private individuals.

## Screenshots

Seeded with fictional demo data (`backend/seed_demo.py`).

![Dashboard](docs/screenshots/dashboard.png)

![Case detail with entities and encrypted notes](docs/screenshots/case-detail.png)

![Entity relationship graph](docs/screenshots/entity-graph.png)

![Analytics — entity risk scores](docs/screenshots/analytics.png)

## Architecture

| Layer | Tech |
|---|---|
| API | Python, FastAPI, SQLAlchemy 2, JWT auth (PyJWT), bcrypt |
| Database | Postgres in production; SQLite for local dev/tests (portable types) |
| Web | React 18, TypeScript, Vite, Tailwind, D3 relationship graph |
| Mobile | Flutter + Riverpod (screens implemented; platform scaffolding not included) |
| Analytics | R scripts (risk scoring, network centrality/Louvain, anomaly detection) via subprocess bridge |
| OSINT | NewsAPI headlines + Wikipedia summaries per entity, cached and deduped |

## Security design

- **Per-user isolation** — a case is visible only to its creator/assignee;
  every case-scoped endpoint (entities, relationships, intel, alerts, notes,
  OSINT, analytics, stats) gates through one ownership helper. Non-owners get
  `404`, not `403`, so other analysts' cases aren't leaked by existence.
- **Encrypted notes** — AES-256 encrypted at rest, owner-only reads.
- **CORS** is env-configured (`CORS_ORIGINS`), never `*`.
- Secrets come from environment variables only; see `backend/.env.example`.

## Run locally

Backend (SQLite by default, no Postgres needed):

```bash
cd backend
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env        # set SECRET_KEY / ENCRYPTION_KEY
.venv/bin/python seed_demo.py
.venv/bin/uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev                 # http://localhost:5173
```

Demo login after seeding: `demo` / `demo-password-123` (fictional data).

## Tests

```bash
cd backend
.venv/bin/python -m pytest -q
```

The suite runs on SQLite by default (set `TEST_DATABASE_URL` for Postgres)
and includes per-user isolation tests (`tests/test_isolation.py`).

## Layout

```
backend/    FastAPI app (routers, models, schemas, services) + tests + seed
frontend/   React/TypeScript web app
mobile/     Flutter app (lib/ only)
analytics/  R analytics scripts
database/   Postgres schema + migrations
docs/       Portfolio-pass plan
```
