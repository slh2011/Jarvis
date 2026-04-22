# Ingestion Architecture

## Goal

Prepare Javis to ingest stories from multiple provider types without pushing provider-specific logic into ranking or briefing assembly.

## Current Shape

The ingestion layer now has four main pieces:

- `contracts.py`
  Defines the shared provider and normalization interfaces.
- `providers/`
  Holds source adapters. The MVP currently includes `MockNewsProvider`.
- `classifiers.py`
  Provides topic and region classification hooks.
- `dedup.py`
  Provides a deduplication hook for building cluster keys.
- `normalizer.py`
  Converts raw provider output into a common normalized story schema.
- `service.py`
  Coordinates providers and normalization.

## Flow

1. A provider emits `RawStoryRecord`.
2. The normalizer applies:
   - topic classification hook
   - region classification hook
   - deduplication hook
3. The result becomes `NormalizedStoryRecord`.
4. Seed/bootstrap or future ingestion jobs convert that record into the ORM story payload.

## Why This Matters

This keeps ranking clean:

- ranking sees normalized stories only
- provider metadata is preserved on stories for traceability
- adding RSS/API/curated providers should not require ranking changes

## Fields Added For Future Providers

- `source_provider`
- `source_type`
- `source_domain`
- `source_display_name`
- `provider_story_id`
- `credibility_score`

## Next Provider Types

The current interfaces are designed so the next adapters can be added under `backend/app/services/ingestion/providers/`:

- `rss.py`
- `news_api.py`
- `curated.py`

Each should implement the `NewsProvider` interface and emit `RawStoryRecord` objects.
