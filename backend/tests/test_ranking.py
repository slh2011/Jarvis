import unittest
from datetime import datetime, timedelta

from app.services.ranking_model import (
    ACTION_WEIGHTS,
    FeedbackEvent,
    FeedbackProfile,
    RankingConfig,
    RankingWeights,
    StoryScoreBreakdown,
    build_story_explanation,
    build_feedback_profile_from_events,
    build_preference_signal_trace,
    compute_recency_score,
    compute_weighted_score,
    get_novelty_score,
    get_region_relevance_score,
    get_source_quality_score,
    get_topic_relevance_score,
    get_user_feedback_score,
)


class StoryStub:
    def __init__(
        self,
        *,
        topic: str = "Security",
        region: str = "UK",
        source: str = "Reuters",
        publication_time: datetime | None = None,
        novelty_score: float = 8.0,
        importance_score: float = 8.5,
        supervisor_reason: str = "High-impact story",
    ) -> None:
        self.id = "story-1"
        self.headline = "Security alert"
        self.summary = "Summary"
        self.source = source
        self.publication_time = publication_time or datetime.now() - timedelta(hours=1)
        self.topic = topic
        self.region = region
        self.section = "Security"
        self.link = "https://example.com/story"
        self.importance_score = importance_score
        self.novelty_score = novelty_score
        self.supervisor_reason = supervisor_reason
        self.specialist_agent = "Security SME agent"
        self.cluster_key = "cluster-1"


class RankingFunctionsTest(unittest.TestCase):
    def test_recency_score_prefers_newer_stories(self) -> None:
        now = datetime.now()
        newer = compute_recency_score(now - timedelta(minutes=20), now=now)
        older = compute_recency_score(now - timedelta(hours=12), now=now)
        self.assertGreater(newer, older)

    def test_bias_scores_reflect_defaults(self) -> None:
        config = RankingConfig()
        self.assertGreater(
            get_region_relevance_score("UK", config.region_bias),
            get_region_relevance_score("Global", config.region_bias),
        )
        self.assertGreater(
            get_source_quality_score("Reuters", config.source_quality, config.default_source_score),
            get_source_quality_score("Unknown Blog", config.source_quality, config.default_source_score),
        )
        self.assertGreater(
            get_topic_relevance_score("Security", config.topic_bias),
            get_topic_relevance_score("Finance", config.topic_bias),
        )

    def test_novelty_penalizes_duplicate_clusters(self) -> None:
        unique = get_novelty_score(8.0, 1, 1.3)
        duplicate = get_novelty_score(8.0, 3, 1.3)
        self.assertGreater(unique, duplicate)

    def test_feedback_score_responds_to_topic_and_region_history(self) -> None:
        story = StoryStub()
        positive_profile = FeedbackProfile(
            topic_affinity={"Security": 3.0},
            region_affinity={"UK": 2.0},
            source_affinity={"Reuters": 1.0},
            action_totals={"save": 2},
            preferred_topics=["Security"],
            preferred_regions=["UK"],
            preferred_sources=["Reuters"],
            suppressed_topics=[],
            suppressed_sources=[],
        )
        neutral_profile = FeedbackProfile({}, {}, {}, {}, [], [], [], [], [])
        self.assertGreater(get_user_feedback_score(story, positive_profile), get_user_feedback_score(story, neutral_profile))

    def test_dismissed_topics_are_suppressed(self) -> None:
        story = StoryStub(topic="Finance", source="Unknown Blog")
        suppressed_profile = FeedbackProfile(
            topic_affinity={"Finance": -4.0},
            region_affinity={},
            source_affinity={"Unknown Blog": -3.0},
            action_totals={"dismiss": 4},
            preferred_topics=[],
            preferred_regions=[],
            preferred_sources=[],
            suppressed_topics=["Finance"],
            suppressed_sources=["Unknown Blog"],
        )
        neutral_profile = FeedbackProfile({}, {}, {}, {}, [], [], [], [], [])
        self.assertLess(get_user_feedback_score(story, suppressed_profile), get_user_feedback_score(story, neutral_profile))

    def test_weighted_score_is_tunable(self) -> None:
        breakdown = StoryScoreBreakdown(
            recency=8.0,
            source_quality=7.0,
            topic_relevance=9.0,
            region_relevance=9.5,
            user_feedback=8.0,
            novelty=7.0,
            strategic_importance=9.0,
            total=0.0,
        )
        conservative = RankingWeights(region_relevance=0.3, topic_relevance=0.05)
        aggressive = RankingWeights(region_relevance=0.05, topic_relevance=0.3)
        self.assertNotEqual(compute_weighted_score(breakdown, conservative), compute_weighted_score(breakdown, aggressive))

    def test_explanation_mentions_user_bias_and_impact(self) -> None:
        story = StoryStub()
        profile = FeedbackProfile(
            topic_affinity={"Security": 3.0},
            region_affinity={"UK": 2.5},
            source_affinity={},
            action_totals={"save": 3},
            preferred_topics=["Security"],
            preferred_regions=["UK"],
            preferred_sources=[],
            suppressed_topics=[],
            suppressed_sources=[],
        )
        breakdown = StoryScoreBreakdown(
            recency=8.5,
            source_quality=9.0,
            topic_relevance=8.8,
            region_relevance=9.5,
            user_feedback=8.9,
            novelty=8.0,
            strategic_importance=9.1,
            total=8.73,
        )
        explanation = build_story_explanation(story, breakdown, profile)
        self.assertIn("UK-first", explanation)
        self.assertIn("recent", explanation)
        self.assertIn("high", explanation)

    def test_profile_lists_are_inferred_from_feedback(self) -> None:
        events = [
            FeedbackEvent(action="save", topic="Security", region="UK", source="Reuters"),
            FeedbackEvent(action="like", topic="Security", region="UK", source="Reuters"),
            FeedbackEvent(action="important", topic="Geopolitics", region="Europe", source="Financial Times"),
            FeedbackEvent(action="dismiss", topic="Finance", region="Global", source="Unknown Blog"),
            FeedbackEvent(action="dismiss", topic="Finance", region="Global", source="Unknown Blog"),
        ]
        profile = build_feedback_profile_from_events(events, action_weights=ACTION_WEIGHTS)
        self.assertIn("Security", profile.preferred_topics)
        self.assertIn("UK", profile.preferred_regions)
        self.assertIn("Reuters", profile.preferred_sources)
        self.assertIn("Finance", profile.suppressed_topics)
        self.assertIn("Unknown Blog", profile.suppressed_sources)

    def test_preference_trace_mentions_preferred_and_suppressed_signals(self) -> None:
        story = StoryStub(topic="Security", region="UK", source="Reuters")
        profile = FeedbackProfile(
            topic_affinity={"Security": 2.5},
            region_affinity={"UK": 2.0},
            source_affinity={"Reuters": 1.6},
            action_totals={"save": 3},
            preferred_topics=["Security"],
            preferred_regions=["UK"],
            preferred_sources=["Reuters"],
            suppressed_topics=[],
            suppressed_sources=[],
        )
        trace = build_preference_signal_trace(story, profile)
        self.assertTrue(any("prefers security" in item.lower() or "save or like security" in item.lower() for item in trace))
        self.assertTrue(any("uk" in item.lower() for item in trace))
        self.assertTrue(any("reuters" in item.lower() for item in trace))

if __name__ == "__main__":
    unittest.main()
