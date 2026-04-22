# Javis

Javis is an MVP for a personal intelligence assistant dashboard. It helps a user start the day with a ranked briefing across:

- Technology
- Cyber security
- Geopolitics
- Finance

The current product is intentionally shaped for rapid iteration:

- a `Next.js + TypeScript` frontend for the dashboard experience
- a `FastAPI + SQLAlchemy` backend for stories, ranking, feedback, personalisation, agents, and ingestion
- seeded mock data so the full product can run immediately
- modular service boundaries so real feeds, richer ranking, and LLM-backed agents can be introduced without a rewrite

## Who This Is For

This documentation is written for:

- a technically literate product owner who wants to understand product shape, roadmap, and operating model
- an engineer who needs to run, extend, or replace parts of the system safely

## Product At A Glance

Javis currently provides:

- a premium dashboard with `Morning Brief`, `Top Stories`, topic sections, region filters, and saved items
- a supervisor ranking service that prioritises stories using recency, relevance, source quality, strategic importance, novelty, and user feedback
- a lightweight personalisation engine that learns preferences from user actions
- specialist agent services for technology, security, geopolitics, and finance
- a future-ready ingestion layer with provider adapters and normalization hooks
- browser voice output for briefing playback and a lightweight spoken question flow

## Repository Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── api/                  # FastAPI routes
│   │   ├── core/                 # Settings and app configuration
│   │   ├── db/                   # SQLAlchemy engine/session
│   │   ├── models/               # ORM models
│   │   ├── schemas/              # Pydantic models
│   │   ├── seed/                 # Startup seeding
│   │   └── services/             # Ranking, ingestion, agents, stories, preferences, feedback
│   ├── tests/                    # Unit tests
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app/                      # Next.js app router
│   ├── components/               # Dashboard UI components
│   ├── lib/                      # API client, types, mock fallback
│   ├── .env.local.example
│   ├── Dockerfile
│   └── package.json
├── docs/
│   ├── architecture.md
│   ├── ingestion-architecture.md
│   ├── project-guide.md
│   └── supervisor-ranking.md
├── .env.example
├── docker-compose.yml
└── README.md
```

## Documentation Map

Start here:

- [docs/project-guide.md](/Users/robot/Documents/JARVIS%20project/docs/project-guide.md)

Supporting documents:

- [docs/architecture.md](/Users/robot/Documents/JARVIS%20project/docs/architecture.md)
- [docs/supervisor-ranking.md](/Users/robot/Documents/JARVIS%20project/docs/supervisor-ranking.md)
- [docs/ingestion-architecture.md](/Users/robot/Documents/JARVIS%20project/docs/ingestion-architecture.md)

## Local Development

## Option 1: Run The Full Stack With Docker

From the repository root:

```bash
docker compose up --build
```

Then open:

- frontend: [http://localhost:3000](http://localhost:3000)
- backend API: [http://localhost:8000](http://localhost:8000)
- backend docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Option 2: Run Backend And Frontend Manually

### Backend

```bash
cd /Users/robot/Documents/JARVIS\ project/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Notes:

- if `DATABASE_URL` is not set, the backend falls back to local SQLite for fast MVP setup
- the provided backend `.env.example` is configured for the Docker Postgres service

### Frontend

```bash
cd /Users/robot/Documents/JARVIS\ project/frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Then open [http://localhost:3000](http://localhost:3000).

## Environment Files

- root example: [/.env.example](/Users/robot/Documents/JARVIS%20project/.env.example)
- backend example: [backend/.env.example](/Users/robot/Documents/JARVIS%20project/backend/.env.example)
- frontend example: [frontend/.env.local.example](/Users/robot/Documents/JARVIS%20project/frontend/.env.local.example)

## Current Backend Surface

Core endpoints include:

- `GET /health`
- `GET /stories`
- `GET /stories/{id}`
- `GET /briefing`
- `POST /feedback`
- `GET /preferences`
- `POST /preferences`
- `GET /agents`
- `POST /agents/explain-story`
- `POST /agents/ask`

These are also mounted under `/api/v1/...` for the frontend client.

## Current Product Boundaries

What is in scope now:

- dashboard UX
- mock story ingestion
- ranking and personalisation
- specialist agent logic
- voice playback and lightweight spoken Q&A

What is intentionally out of scope for this MVP:

- authentication
- multi-user isolation
- real feed ingestion jobs
- true LLM orchestration
- production search / archive / analytics infrastructure

## Roadmap Snapshot

### V2

- add real RSS/API/curated feed providers
- add per-user feedback and saved story history
- add stronger conversational answer generation
- add background ingestion/ranking jobs

### V3

- LLM-backed specialist agents and supervisor synthesis
- adaptive briefing modes by role and time of day
- semantic deduplication and richer retrieval
- enterprise-grade auth, multi-user workspaces, auditability, and monitoring

