from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from math import exp
from typing import Protocol


ACTION_WEIGHTS = {
    "like": 1.5,
    "save": 2.2,
    "important": 2.8,
    "dismiss": -2.5,
}

SOURCE_QUALITY_DEFAULTS = {
    "Financial Times": 9.2,
    "Reuters": 9.0,
    "Bloomberg": 9.0,
    "Wall Street Journal": 8.8,
    "Politico Europe": 8.0,
    "Euractiv": 7.8,
    "The Record": 8.2,
    "The Verge": 7.2,
    "Sifted": 7.4,
    "Sky News": 7.0,
    "TechCrunch": 6.9,
}

TOPIC_PREFERENCE_DEFAULTS = {
    "Technology": 7.6,
    "Security": 8.8,
    "Geopolitics": 7.9,
    "Finance": 7.4,
}

REGION_PREFERENCE_DEFAULTS = {
    "UK": 9.5,
    "Europe": 8.5,
    "Global": 7.0,
}


class StoryLike(Protocol):
    topic: str
    region: str
    source: str
    publication_time: datetime
    novelty_score: float
    importance_score: float


@dataclass(frozen=True)
class RankingWeights:
    recency: float = 0.2
    source_quality: float = 0.12
    topic_relevance: float = 0.14
    region_relevance: float = 0.16
    user_feedback: float = 0.15
    novelty: float = 0.08
    strategic_importance: float = 0.15


@dataclass(frozen=True)
class RankingConfig:
    weights: RankingWeights = field(default_factory=RankingWeights)
    region_bias: dict[str, float] = field(default_factory=lambda: REGION_PREFERENCE_DEFAULTS.copy())
    topic_bias: dict[str, float] = field(default_factory=lambda: TOPIC_PREFERENCE_DEFAULTS.copy())
    source_quality: dict[str, float] = field(default_factory=lambda: SOURCE_QUALITY_DEFAULTS.copy())
    recency_half_life_hours: float = 8.0
    duplicate_cluster_penalty: float = 1.3
    default_source_score: float = 6.5


@dataclass(frozen=True)
class FeedbackProfile:
    topic_affinity: dict[str, float]
    region_affinity: dict[str, float]
    source_affinity: dict[str, float]
    action_totals: dict[str, int]
    preferred_topics: list[str]
    preferred_regions: list[str]
    preferred_sources: list[str]
    suppressed_topics: list[str]
    suppressed_sources: list[str]


@dataclass(frozen=True)
class StoryScoreBreakdown:
    recency: float
    source_quality: float
    topic_relevance: float
    region_relevance: float
    user_feedback: float
    novelty: float
    strategic_importance: float
    total: float


@dataclass(frozen=True)
class FeedbackEvent:
    action: str
    topic: str
    region: str
    source: str


def clamp(value: float, lower: float = 0.0, upper: float = 10.0) -> float:
    return max(lower, min(value, upper))


def normalize_ten_scale(value: float) -> float:
    return clamp(value)


def compute_recency_score(
    published_at: datetime,
    *,
    now: datetime | None = None,
    half_life_hours: float = 8.0,
) -> float:
    reference_time = now or datetime.utcnow()
    age_seconds = max((reference_time - published_at).total_seconds(), 0.0)
    age_hours = age_seconds / 3600
    decay = exp(-age_hours / max(half_life_hours, 0.1))
    return round(clamp(decay * 10.0), 2)


def get_source_quality_score(source: str, source_quality_map: dict[str, float], default_score: float = 6.5) -> float:
    return round(normalize_ten_scale(source_quality_map.get(source, default_score)), 2)


def get_topic_relevance_score(topic: str, topic_bias: dict[str, float]) -> float:
    return round(normalize_ten_scale(topic_bias.get(topic, 6.0)), 2)


def get_region_relevance_score(region: str, region_bias: dict[str, float]) -> float:
    return round(normalize_ten_scale(region_bias.get(region, 6.0)), 2)


def get_strategic_importance_score(importance_score: float) -> float:
    return round(normalize_ten_scale(importance_score), 2)


def get_novelty_score(novelty_score: float, cluster_size: int, duplicate_cluster_penalty: float) -> float:
    duplicate_penalty = max(cluster_size - 1, 0) * duplicate_cluster_penalty
    return round(clamp(novelty_score - duplicate_penalty), 2)


def _sum_affinity(entries: list[float]) -> float:
    return round(clamp(sum(entries), -10.0, 10.0), 2)


def update_entity_preference(scores: dict[str, float], key: str, action: str, action_weights: dict[str, float]) -> None:
    scores[key] = round(scores.get(key, 0.0) + action_weights.get(action, 0.0), 2)


def derive_ranked_entities(
    scores: dict[str, float],
    *,
    threshold: float,
    descending: bool,
    limit: int = 5,
) -> list[str]:
    items = [
        (key, value)
        for key, value in scores.items()
        if (value >= threshold if descending else value <= threshold)
    ]
    ordered = sorted(items, key=lambda item: item[1], reverse=descending)
    return [key for key, _value in ordered[:limit]]


def build_feedback_profile_from_events(
    events: list[FeedbackEvent],
    *,
    action_weights: dict[str, float] | None = None,
) -> FeedbackProfile:
    weights = action_weights or ACTION_WEIGHTS
    topic_affinity: dict[str, float] = {}
    region_affinity: dict[str, float] = {}
    source_affinity: dict[str, float] = {}
    action_totals: dict[str, int] = {}

    for event in events:
        update_entity_preference(topic_affinity, event.topic, event.action, weights)
        update_entity_preference(region_affinity, event.region, event.action, weights)
        source_affinity[event.source] = round(source_affinity.get(event.source, 0.0) + (weights.get(event.action, 0.0) * 0.7), 2)
        action_totals[event.action] = action_totals.get(event.action, 0) + 1

    preferred_topics = derive_ranked_entities(topic_affinity, threshold=1.5, descending=True)
    preferred_regions = derive_ranked_entities(region_affinity, threshold=1.0, descending=True)
    preferred_sources = derive_ranked_entities(source_affinity, threshold=1.0, descending=True)
    suppressed_topics = derive_ranked_entities(topic_affinity, threshold=-1.5, descending=False)
    suppressed_sources = derive_ranked_entities(source_affinity, threshold=-1.0, descending=False)

    return FeedbackProfile(
        topic_affinity=topic_affinity,
        region_affinity=region_affinity,
        source_affinity=source_affinity,
        action_totals=action_totals,
        preferred_topics=preferred_topics,
        preferred_regions=preferred_regions,
        preferred_sources=preferred_sources,
        suppressed_topics=suppressed_topics,
        suppressed_sources=suppressed_sources,
    )


def get_user_feedback_score(story: StoryLike, profile: FeedbackProfile) -> float:
    contributions = [
        profile.topic_affinity.get(story.topic, 0.0) * 0.7,
        profile.region_affinity.get(story.region, 0.0) * 0.9,
        profile.source_affinity.get(story.source, 0.0) * 0.4,
    ]
    preferred_bonus = 0.0
    suppression_penalty = 0.0

    if story.topic in profile.preferred_topics:
        preferred_bonus += 1.1
    if story.region in profile.preferred_regions:
        preferred_bonus += 0.9
    if story.source in profile.preferred_sources:
        preferred_bonus += 0.7

    if story.topic in profile.suppressed_topics:
        suppression_penalty += 2.4
    if story.source in profile.suppressed_sources:
        suppression_penalty += 2.0

    base = 5.0 + _sum_affinity(contributions) + preferred_bonus - suppression_penalty
    return round(clamp(base), 2)


def compute_weighted_score(breakdown: StoryScoreBreakdown, weights: RankingWeights) -> float:
    total = (
        breakdown.recency * weights.recency
        + breakdown.source_quality * weights.source_quality
        + breakdown.topic_relevance * weights.topic_relevance
        + breakdown.region_relevance * weights.region_relevance
        + breakdown.user_feedback * weights.user_feedback
        + breakdown.novelty * weights.novelty
        + breakdown.strategic_importance * weights.strategic_importance
    )
    return round(total, 2)


def build_story_explanation(story: StoryLike, breakdown: StoryScoreBreakdown, profile: FeedbackProfile) -> str:
    fragments = build_preference_signal_trace(story, profile)

    region_fragment = {
        "UK": "it matches your UK-first briefing bias",
        "Europe": "it fits your Europe follow-on coverage bias",
        "Global": "it remains globally relevant despite lower regional priority",
    }.get(story.region, f"it aligns with your {story.region} regional interest")
    fragments.insert(0, region_fragment)

    if breakdown.recency >= 8.0:
        fragments.append("it is very recent")
    elif breakdown.recency >= 6.0:
        fragments.append("it is still fresh enough to matter this cycle")

    if breakdown.strategic_importance >= 8.0:
        fragments.append("the strategic importance is high")

    if breakdown.novelty >= 7.5:
        fragments.append("it adds new information rather than duplicate coverage")
    elif breakdown.novelty <= 5.5:
        fragments.append("it survived ranking despite overlap because the impact signal is strong")

    return "Shown because " + " and ".join(fragments) + "."


def build_preference_signal_trace(story: StoryLike, profile: FeedbackProfile) -> list[str]:
    traces: list[str] = []

    if story.topic in profile.preferred_topics:
        traces.append(f"your profile strongly prefers {story.topic.lower()} coverage")
    elif profile.topic_affinity.get(story.topic, 0) > 0.5:
        traces.append(f"you often save or like {story.topic.lower()} stories")

    if story.region in profile.preferred_regions:
        traces.append(f"your profile shows strong interest in {story.region} stories")
    elif profile.region_affinity.get(story.region, 0) > 0.5:
        traces.append(f"you engage with {story.region} stories more than average")

    if story.source in profile.preferred_sources:
        traces.append(f"you respond well to reporting from {story.source}")

    if story.topic in profile.suppressed_topics:
        traces.append(f"this topic is usually suppressed because you dismiss similar items")

    if story.source in profile.suppressed_sources:
        traces.append(f"this source is usually suppressed because you often dismiss it")

    return traces
