# Supervisor Ranking Model

## Purpose

The supervisor agent decides which stories are most relevant for the Javis briefing.

For the MVP, the model uses a configurable weighted scoring system rather than learned ranking. This keeps the behavior transparent, easy to test, and easy to tune.

## Signals

Each story is scored on these normalized 0-10 signals:

- `recency`
- `source_quality`
- `topic_relevance`
- `region_relevance`
- `user_feedback`
- `novelty`
- `strategic_importance`

## Default Bias

The default regional bias is intentionally:

1. `UK`
2. `Europe`
3. `Global`

Topic bias is also configurable, with a slightly stronger default weight on `Security` and `Geopolitics` because those categories often carry higher urgency in an intelligence-style briefing.

## How The MVP Works

The ranking pipeline is implemented in [backend/app/services/ranking.py](/Users/robot/Documents/JARVIS%20project/backend/app/services/ranking.py).

High-level flow:

1. Gather historical feedback and aggregate affinity by topic, region, and source.
2. Compute normalized signal scores for each candidate story.
3. Blend those signals with configurable weights.
4. Penalize overlapping clusters through the novelty signal.
5. Sort by the weighted score.
6. Deduplicate near-identical stories by `cluster_key`.
7. Generate a human-readable explanation for why the story was shown.

## Tuning

The easiest tuning surface is `RankingConfig`:

- `weights`
- `region_bias`
- `topic_bias`
- `source_quality`
- `recency_half_life_hours`
- `duplicate_cluster_penalty`

This lets us change ranking behavior without changing route logic or storage.

## Future Learning Path

The current model is rule-based, but it is structured to improve incrementally:

1. Store feedback per user rather than globally.
2. Learn topic and region affinity from recent feedback windows instead of fixed aggregation.
3. Add source trust scores that adapt over time.
4. Learn personalized recency sensitivity, since some users care more about freshness than others.
5. Replace hand-authored duplicate penalties with semantic similarity or embedding-based novelty.
6. Learn weights from click/save/important outcomes instead of setting them manually.
7. Add session and time-of-day context so morning briefings and deeper afternoon research can rank differently.
