from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.feedback import StoryFeedback
from app.models.story import Story
from app.schemas.story import StoryResponse
from app.services.preferences import PreferenceService
from app.services.ranking_model import (
    ACTION_WEIGHTS,
    FeedbackEvent,
    FeedbackProfile,
    RankingConfig,
    StoryScoreBreakdown,
    build_story_explanation,
    build_feedback_profile_from_events,
    build_preference_signal_trace,
    compute_recency_score,
    compute_weighted_score,
    get_novelty_score,
    get_region_relevance_score,
    get_source_quality_score,
    get_strategic_importance_score,
    get_topic_relevance_score,
    get_user_feedback_score,
)

SECTION_LIMITS = {
    "Top Stories": 4,
    "Technology": 4,
    "Security": 4,
    "Geopolitics": 4,
    "Finance": 4,
    "Morning Brief": 3,
}

def build_feedback_profile(
    db: Session,
    action_weights: dict[str, float] | None = None,
) -> FeedbackProfile:
    stmt = select(StoryFeedback.action, Story.topic, Story.region, Story.source).join(
        Story, Story.id == StoryFeedback.story_id
    )
    events = [
        FeedbackEvent(action=action, topic=topic, region=region, source=source)
        for action, topic, region, source in db.execute(stmt)
    ]
    return build_feedback_profile_from_events(events, action_weights=action_weights or ACTION_WEIGHTS)


def sync_inferred_preferences(db: Session, profile: FeedbackProfile) -> None:
    PreferenceService().replace_inferred_preferences(
        db,
        preferred_topics=profile.preferred_topics,
        preferred_regions=profile.preferred_regions,
        preferred_sources=profile.preferred_sources,
        suppressed_topics=profile.suppressed_topics,
        suppressed_sources=profile.suppressed_sources,
    )


class RankingService:
    def __init__(self, config: RankingConfig | None = None) -> None:
        self.config = config or RankingConfig()

    def get_feedback_counts(self, db: Session) -> dict[str, dict[str, int]]:
        stmt = (
            select(StoryFeedback.story_id, StoryFeedback.action, func.count(StoryFeedback.id))
            .group_by(StoryFeedback.story_id, StoryFeedback.action)
        )
        feedback_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for story_id, action, count in db.execute(stmt):
            feedback_counts[story_id][action] = count
        return {story_id: dict(actions) for story_id, actions in feedback_counts.items()}

    def build_cluster_sizes(self, stories: list[Story]) -> dict[str, int]:
        counts: dict[str, int] = defaultdict(int)
        for story in stories:
            counts[story.cluster_key] += 1
        return dict(counts)

    def score_story(
        self,
        story: Story,
        *,
        profile: FeedbackProfile,
        cluster_size: int,
        now: datetime | None = None,
    ) -> StoryScoreBreakdown:
        recency = compute_recency_score(
            story.publication_time,
            now=now,
            half_life_hours=self.config.recency_half_life_hours,
        )
        source_quality = get_source_quality_score(
            story.source,
            self.config.source_quality,
            self.config.default_source_score,
        )
        topic_relevance = get_topic_relevance_score(story.topic, self.config.topic_bias)
        region_relevance = get_region_relevance_score(story.region, self.config.region_bias)
        user_feedback = get_user_feedback_score(story, profile)
        novelty = get_novelty_score(
            story.novelty_score,
            cluster_size,
            self.config.duplicate_cluster_penalty,
        )
        strategic_importance = get_strategic_importance_score(story.importance_score)
        breakdown = StoryScoreBreakdown(
            recency=recency,
            source_quality=source_quality,
            topic_relevance=topic_relevance,
            region_relevance=region_relevance,
            user_feedback=user_feedback,
            novelty=novelty,
            strategic_importance=strategic_importance,
            total=0.0,
        )
        total = compute_weighted_score(breakdown, self.config.weights)
        return StoryScoreBreakdown(
            recency=recency,
            source_quality=source_quality,
            topic_relevance=topic_relevance,
            region_relevance=region_relevance,
            user_feedback=user_feedback,
            novelty=novelty,
            strategic_importance=strategic_importance,
            total=total,
        )

    def story_to_response(
        self,
        story: Story,
        *,
        feedback_counts: dict[str, dict[str, int]],
        profile: FeedbackProfile,
        cluster_size: int,
        now: datetime | None = None,
    ) -> StoryResponse:
        story_feedback = feedback_counts.get(story.id, {})
        breakdown = self.score_story(story, profile=profile, cluster_size=cluster_size, now=now)
        explanation = build_story_explanation(story, breakdown, profile)
        explanation_trace = build_preference_signal_trace(story, profile)
        return StoryResponse.from_payload(
            {
                "id": story.id,
                "title": story.headline,
                "headline": story.headline,
                "summary": story.summary,
                "source": story.source,
                "source_provider": getattr(story, "source_provider", ""),
                "source_type": getattr(story, "source_type", ""),
                "source_domain": getattr(story, "source_domain", ""),
                "source_display_name": getattr(story, "source_display_name", ""),
                "provider_story_id": getattr(story, "provider_story_id", ""),
                "url": story.link,
                "link": story.link,
                "published_at": story.publication_time,
                "publication_time": story.publication_time,
                "topic": story.topic,
                "region": story.region,
                "section": story.section,
                "credibility_score": getattr(story, "credibility_score", 0.0),
                "relevance_score": breakdown.total,
                "specialist_agent": story.specialist_agent,
                "explanation": explanation,
                "explanation_trace": explanation_trace,
                "feedback": story_feedback,
            }
        )


class DeduplicationService:
    def deduplicate(self, ranked: list[StoryResponse], stories: list[Story]) -> list[StoryResponse]:
        cluster_map = {story.id: story.cluster_key for story in stories}
        deduped: list[StoryResponse] = []
        seen_clusters: set[str] = set()
        for story in ranked:
            cluster_key = cluster_map.get(story.id, story.id)
            if cluster_key in seen_clusters:
                continue
            seen_clusters.add(cluster_key)
            deduped.append(story)
        return deduped


def get_feedback_counts(db: Session) -> dict[str, dict[str, int]]:
    return RankingService().get_feedback_counts(db)


def rank_and_deduplicate(
    stories: list[Story],
    feedback_counts: dict[str, dict[str, int]],
    *,
    profile: FeedbackProfile | None = None,
    config: RankingConfig | None = None,
    now: datetime | None = None,
) -> list[StoryResponse]:
    ranking_service = RankingService(config=config)
    feedback_profile = profile or FeedbackProfile({}, {}, {}, {}, [], [], [], [], [])
    cluster_sizes = ranking_service.build_cluster_sizes(stories)
    ranked = sorted(
        (
            ranking_service.story_to_response(
                story,
                feedback_counts=feedback_counts,
                profile=feedback_profile,
                cluster_size=cluster_sizes.get(story.cluster_key, 1),
                now=now,
            )
            for story in stories
        ),
        key=lambda story: (story.relevance_score, story.published_at),
        reverse=True,
    )
    return DeduplicationService().deduplicate(ranked, stories)
