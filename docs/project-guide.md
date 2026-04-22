# Javis Project Guide

## 1. Product Overview

Javis is a personal intelligence assistant dashboard designed to help a user answer a simple question every morning:

What matters today, and why?

The product pulls together developments across:

- Technology
- Cyber security
- Geopolitics
- Finance

The intended editorial priority is:

1. United Kingdom
2. Europe
3. Global

The current MVP is not a general-purpose news reader. It is a decision-support interface that tries to surface:

- the most relevant stories
- a concise explanation of why they matter
- a lightweight understanding of what the user tends to care about
- specialist framing for domain-specific implications

## 2. Product Goals

The MVP is designed to prove five things:

1. A compact dashboard can feel more useful than a generic news feed.
2. A simple supervisor ranking model can produce an opinionated, explainable briefing.
3. Personalisation does not need full machine learning to create value.
4. Specialist domain services can enrich stories even before LLMs are added.
5. The product architecture can support real ingestion and smarter agents later without major rewrites.

## 3. Architecture Overview

Javis is a monorepo with a clear frontend/backend split.

### Frontend

- `Next.js`
- `TypeScript`
- app-router structure
- reusable dashboard components
- browser voice support for narration and speech input where supported

Primary responsibilities:

- render the dashboard
- fetch briefing and story data
- collect feedback actions
- play voice output
- send lightweight questions to the backend agent layer

### Backend

- `FastAPI`
- `SQLAlchemy`
- `SQLite` by default for fast local startup
- `Postgres` available via Docker for local development parity

Primary responsibilities:

- store normalized stories and user feedback
- rank and deduplicate stories
- infer lightweight preferences from actions
- expose agent and briefing APIs
- normalize provider data from ingestion adapters

### Why This Shape Was Chosen

This architecture is intentionally pragmatic:

- Python is the natural home for ranking, ingestion, and future agent logic
- FastAPI keeps the backend lean and fast to iterate on
- Next.js makes it easy to ship a polished dashboard quickly
- SQLAlchemy gives enough structure today while remaining flexible for Postgres tomorrow

## 4. Service Boundaries

The backend is separated into focused service areas so product behavior can evolve without tight coupling.

### Story Service

File:

- [backend/app/services/stories.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/stories.py)

Responsibilities:

- retrieve stories
- apply filtering and sorting
- assemble morning briefing sections
- support story detail retrieval

### Ranking Service

Files:

- [backend/app/services/ranking.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/ranking.py)
- [backend/app/services/ranking_model.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/ranking_model.py)

Responsibilities:

- build feedback-derived preference profiles
- compute weighted ranking scores
- deduplicate overlapping coverage
- generate explanation strings and explanation traces

### Preference Service

File:

- [backend/app/services/preferences.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/preferences.py)

Responsibilities:

- persist the lightweight profile object
- expose preferred and suppressed topics/regions/sources
- provide a stable place for future explicit user settings

### Feedback Service

File:

- [backend/app/services/feedback.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/feedback.py)

Responsibilities:

- store actions like `like`, `dismiss`, `save`, and `important`
- trigger inferred preference updates

### Agent Service

File:

- [backend/app/services/agents.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/agents.py)

Responsibilities:

- list available agents
- explain why a story matters
- answer lightweight follow-up questions grounded in the current briefing

### Specialist Agent Services

Files:

- [backend/app/services/specialists/technology.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/specialists/technology.py)
- [backend/app/services/specialists/security.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/specialists/security.py)
- [backend/app/services/specialists/geopolitics.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/specialists/geopolitics.py)
- [backend/app/services/specialists/finance.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/specialists/finance.py)

Responsibilities:

- accept a story or story set
- produce domain-specific “why this matters” framing
- produce domain-specific summaries
- highlight risk, opportunity, or impact depending on domain

### Ingestion Service

Files:

- [backend/app/services/ingestion/contracts.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/ingestion/contracts.py)
- [backend/app/services/ingestion/service.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/ingestion/service.py)
- [backend/app/services/ingestion/normalizer.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/ingestion/normalizer.py)

Responsibilities:

- define provider interfaces
- normalize provider-specific records into a common schema
- classify topic and region
- attach source metadata
- assign deduplication keys

This separation is important because provider logic should never leak into ranking.

## 5. Data Model

### Story

Primary entity:

- `id`
- `headline`
- `summary`
- `source`
- `source_provider`
- `source_type`
- `source_domain`
- `source_display_name`
- `provider_story_id`
- `publication_time`
- `topic`
- `region`
- `section`
- `link`
- `credibility_score`
- `importance_score`
- `novelty_score`
- `supervisor_reason`
- `specialist_agent`
- `cluster_key`

Conceptually, stories are the normalized internal representation of content, regardless of where they came from.

### StoryFeedback

Tracks user actions:

- `story_id`
- `action`
- `created_at`

This is the core behavioral signal for personalisation.

### UserPreference

Stores the lightweight inferred profile:

- `preferred_topics`
- `preferred_regions`
- `preferred_sources`
- `suppressed_topics`
- `suppressed_sources`
- `sort_by`
- `sort_order`
- `updated_at`

This model is intentionally simple. It acts as an interpretable profile store rather than a full ML feature store.

## 6. Ranking Logic

The supervisor ranking model uses a configurable weighted scoring system. The current signals are normalized to a simple 0-10 scale where possible.

Signals:

- `recency`
- `source_quality`
- `topic_relevance`
- `region_relevance`
- `user_feedback`
- `novelty`
- `strategic_importance`

Default regional bias:

1. `UK`
2. `Europe`
3. `Global`

High-level ranking flow:

1. Load candidate stories.
2. Load aggregated feedback counts and inferred preference profile.
3. Compute a score breakdown per story.
4. Blend scores using configurable weights.
5. Penalize overlap using cluster-based novelty pressure.
6. Sort by relevance.
7. Deduplicate using `cluster_key`.
8. Generate explanation text and traces.

Design principles:

- tuneable rather than opaque
- explainable rather than purely statistical
- good enough for MVP, replaceable later

More detail is documented in [docs/supervisor-ranking.md](/Users/robot/Documents/JARVIS%20project/docs/supervisor-ranking.md).

## 7. Personalisation Model

The personalisation engine is lightweight by design.

User actions currently supported:

- `like`
- `dismiss`
- `save`
- `important`

The system infers preferences over time for:

- topic
- region
- source

And turns them into a profile object shaped like:

```json
{
  "preferred_topics": [],
  "preferred_regions": [],
  "preferred_sources": [],
  "suppressed_topics": [],
  "suppressed_sources": []
}
```

### How Inference Works

- repeated `save`, `like`, and `important` actions increase affinity scores
- repeated `dismiss` actions reduce affinity scores
- strong positive scores move items into `preferred_*`
- strong negative scores move items into `suppressed_*`

### How Ranking Uses It

- preferred topics/regions/sources get bonus uplift
- suppressed topics/sources get stronger negative penalties
- explanation traces can show which preference signals influenced ranking

This is intentionally interpretable and testable. It is not trying to be a hidden recommendation engine yet.

## 8. How To Run Locally

### Fastest Path: Docker

```bash
docker compose up --build
```

Services:

- frontend: `http://localhost:3000`
- backend: `http://localhost:8000`
- backend docs: `http://localhost:8000/docs`

### Manual Backend

```bash
cd /Users/robot/Documents/JARVIS\ project/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Manual Frontend

```bash
cd /Users/robot/Documents/JARVIS\ project/frontend
npm install
cp .env.local.example .env.local
npm run dev
```

### Database Notes

For MVP speed, the backend defaults to SQLite if `DATABASE_URL` is not provided.

This keeps local setup simple.

To switch to Postgres:

1. start the Docker Postgres service
2. set `DATABASE_URL` to the Postgres connection string
3. restart the backend

If your local SQLite file was created before a schema change, recreate it to avoid stale column issues.

## 9. How To Extend With Real Feeds

The ingestion layer is already structured to support more providers.

Current provider flow:

1. Provider emits `RawStoryRecord`
2. Normalizer converts it into `NormalizedStoryRecord`
3. ORM payload is generated from the normalized record
4. Ranking sees only normalized stories

To add a real provider:

1. create a new provider module under `backend/app/services/ingestion/providers/`
2. implement the `NewsProvider` interface
3. emit `RawStoryRecord` objects
4. wire the provider into the ingestion service or future ingestion job

Planned provider types:

- RSS feeds
- news APIs
- curated source lists

Important constraint:

provider-specific parsing and quirks should stop at the ingestion layer. Ranking and agent logic should only work with the normalized schema.

## 10. How To Replace Mock SME Agents With LLM-Backed Ones

The current specialist services are deterministic and rule-based. They already have a shared interface, which is the main thing we need for later replacement.

Current shared contract:

- `analyze_story(story)`
- `analyze_stories(stories)`

Suggested migration path:

1. keep the current service interface unchanged
2. replace internal rule-based logic with an LLM call
3. preserve structured outputs:
   - `why_this_matters`
   - `domain_summary`
   - `impact_type`
   - `impact_summary`
4. add guardrails for response format and latency
5. fall back to deterministic logic if the LLM call fails

Recommended architecture for the swap:

- keep routing and schema contracts stable
- isolate LLM prompting inside the specialist service implementation
- avoid putting prompting logic in API routes
- keep deterministic tests around the non-LLM path

This lets the system evolve from “mock specialists” to “LLM specialists” without changing consumers.

## 11. Voice And Question Handling

The frontend currently supports:

- browser speech synthesis for reading the Morning Brief aloud
- reading individual story summaries aloud
- speech recognition where the browser supports it
- a lightweight `Ask Javis` flow backed by `POST /agents/ask`

This is still an MVP feature:

- voice quality depends on the browser and operating system
- speech recognition support varies across browsers
- answer generation is grounded but rule-based rather than fully conversational

## 12. Service Boundaries To Preserve

As the system grows, these boundaries are worth protecting:

- ingestion should normalize provider differences
- ranking should operate only on normalized stories and preference signals
- preference inference should remain separable from storage
- specialist agents should be isolated behind a stable interface
- routes should orchestrate services, not contain domain logic
- frontend components should remain presentation-oriented, with backend logic staying in the API layer

If those boundaries hold, v2 and v3 can be built without turning the MVP into a hard-to-change prototype.

## 13. V2 Roadmap

V2 should focus on making the product operationally credible.

Suggested V2 outcomes:

- real feed ingestion from RSS, APIs, and curated lists
- scheduled ingestion and ranking refresh jobs
- per-user preference and feedback isolation
- richer question answering grounded in the active story set
- stronger story detail pages and source drill-down
- better observability around ingestion success, ranking quality, and API health

Product-wise, V2 should prove that Javis is more than a mock dashboard and can become a dependable intelligence workflow.

## 14. V3 Roadmap

V3 should focus on making the product defensible and differentiated.

Suggested V3 outcomes:

- LLM-backed supervisor synthesis
- LLM-backed specialist agent analysis
- semantic deduplication and retrieval
- adaptive briefing modes by persona, role, or time of day
- multi-user workspaces with saved collections and history
- enterprise-grade auth, auditability, and admin controls
- evaluation loops for ranking quality and answer quality

At that point, Javis moves from “smart dashboard” toward “personal intelligence operating system.”

## 15. Summary

Javis is currently a well-structured MVP, not just a UI prototype.

It already has:

- a coherent product concept
- modular architecture
- explainable ranking
- lightweight personalisation
- specialist domain framing
- a future-ready ingestion layer
- a clear path to real feeds and LLM-backed agents

That is the right shape for an MVP whose next challenge is not invention, but disciplined extension.
