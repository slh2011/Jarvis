# Architecture Notes

This document is the short technical companion to the fuller [project guide](/Users/robot/Documents/JARVIS%20project/docs/project-guide.md).

## System Shape

Javis has three primary architectural layers:

1. `frontend/`
   The user-facing dashboard built in Next.js.
2. `backend/`
   The FastAPI application that owns stories, ranking, preferences, feedback, agents, and ingestion.
3. `docs/`
   Product and engineering documentation for operating and extending the system.

## Core Architectural Principle

The system is built around normalized stories and isolated service boundaries.

That means:

- providers can change without changing ranking
- ranking can change without changing the frontend contract
- specialist agents can move from rule-based logic to LLM-backed implementations without changing the API contract
- personalisation can grow from simple inferred preferences to per-user adaptive models without rewriting the dashboard

## Frontend Boundaries

Primary frontend concerns:

- fetching stories and briefing data
- rendering grouped sections and insight panels
- collecting feedback actions
- providing voice output and lightweight voice input

Important files:

- [frontend/components/dashboard.tsx](/Users/robot/Documents/JARVIS%20project/frontend/components/dashboard.tsx)
- [frontend/components/story-card.tsx](/Users/robot/Documents/JARVIS%20project/frontend/components/story-card.tsx)
- [frontend/components/ask-sme-panel.tsx](/Users/robot/Documents/JARVIS%20project/frontend/components/ask-sme-panel.tsx)
- [frontend/lib/api.ts](/Users/robot/Documents/JARVIS%20project/frontend/lib/api.ts)

The frontend should not own ranking, provider parsing, or specialist reasoning logic.

## Backend Boundaries

Primary backend layers:

- `api/`
  Route handlers and transport orchestration
- `schemas/`
  Request and response contracts
- `models/`
  Persistence models
- `services/`
  Domain logic
- `seed/`
  Startup bootstrap

Important service areas:

- `stories.py`
  story listing and briefing assembly
- `ranking.py` and `ranking_model.py`
  supervisor scoring and personalisation-aware ranking
- `feedback.py`
  behavior capture and preference updates
- `preferences.py`
  inferred profile persistence
- `agents.py`
  explain and ask flows
- `specialists/`
  domain-specific expert services
- `ingestion/`
  provider interface, normalization, classification, dedup hooks

## Data Flow

At a high level:

1. A provider emits raw stories.
2. The ingestion layer normalizes them into a common internal schema.
3. Stories are stored in the database.
4. Feedback updates accumulate over time.
5. Ranking builds a preference-aware score per story.
6. Briefing assembly groups ranked stories by section.
7. Specialist agents add domain-specific framing.
8. The frontend renders stories and can ask follow-up questions.

## Why This Architecture Matters

This structure allows Javis to move through three maturity stages:

- MVP
  mock data, rule-based ranking, deterministic specialist services
- operational product
  real feeds, scheduled jobs, per-user profiles, better observability
- intelligent platform
  LLM-backed agents, richer retrieval, semantic ranking, multi-user intelligence workflows

## Related Documents

- [docs/project-guide.md](/Users/robot/Documents/JARVIS%20project/docs/project-guide.md)
- [docs/supervisor-ranking.md](/Users/robot/Documents/JARVIS%20project/docs/supervisor-ranking.md)
- [docs/ingestion-architecture.md](/Users/robot/Documents/JARVIS%20project/docs/ingestion-architecture.md)
