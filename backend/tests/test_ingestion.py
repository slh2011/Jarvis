import unittest
from datetime import datetime

from app.services.ingestion.classifiers import RuleBasedRegionClassifier, RuleBasedTopicClassifier
from app.services.ingestion.contracts import RawStoryRecord, SourceMetadata
from app.services.ingestion.dedup import SimpleDeduplicationHook
from app.services.ingestion.normalizer import StoryNormalizer
from app.services.ingestion.providers.mock import MockNewsProvider
from app.services.ingestion.service import IngestionService


def make_raw_story(
    *,
    title: str,
    summary: str,
    source_name: str = "Reuters",
    url: str = "https://example.com/story",
    topic_hint: str | None = None,
    region_hint: str | None = None,
) -> RawStoryRecord:
    return RawStoryRecord(
        title=title,
        summary=summary,
        published_at=datetime.now(),
        url=url,
        source_metadata=SourceMetadata(
            provider="mock",
            source_type="mock",
            source_name=source_name,
            source_domain="example.com",
            source_url=url,
            provider_story_id="mock::story",
        ),
        topic_hint=topic_hint,
        region_hint=region_hint,
        importance_score=8.0,
        novelty_score=7.0,
        supervisor_reason="Reason",
        specialist_agent="Tech SME agent",
        extra={"section": "Top Stories", "credibility_score": 8.5},
    )


class IngestionTests(unittest.TestCase):
    def test_mock_provider_returns_raw_stories(self) -> None:
        stories = MockNewsProvider().fetch_stories()
        self.assertGreater(len(stories), 0)
        self.assertEqual(stories[0].source_metadata.provider, "mock")

    def test_topic_classifier_works_without_hint(self) -> None:
        classifier = RuleBasedTopicClassifier()
        security_story = make_raw_story(
            title="Cyber resilience rules tighten",
            summary="Boards prepare for threat reporting obligations",
        )
        self.assertEqual(classifier.classify(security_story), "Security")

    def test_region_classifier_works_without_hint(self) -> None:
        classifier = RuleBasedRegionClassifier()
        uk_story = make_raw_story(
            title="London firms adopt new controls",
            summary="UK operators revise coordination playbooks",
        )
        self.assertEqual(classifier.classify(uk_story), "UK")

    def test_deduplication_hook_builds_cluster_key(self) -> None:
        story = make_raw_story(title="Europe markets rally on policy shift", summary="Summary")
        key = SimpleDeduplicationHook().build_cluster_key(story, "Finance", "Europe")
        self.assertIn("europe-finance", key)

    def test_normalizer_creates_common_schema(self) -> None:
        raw_story = make_raw_story(
            title="Chipmakers rally after forecast",
            summary="Accelerator demand lifts outlook",
            topic_hint="Finance",
            region_hint="Global",
        )
        normalized = StoryNormalizer().normalize(raw_story)
        payload = normalized.to_story_payload()
        self.assertEqual(payload["topic"], "Finance")
        self.assertEqual(payload["region"], "Global")
        self.assertIn("source_provider", payload)
        self.assertIn("credibility_score", payload)

    def test_ingestion_service_collects_normalized_records(self) -> None:
        records = IngestionService(providers=[MockNewsProvider()]).collect_stories()
        self.assertGreater(len(records), 0)
        self.assertTrue(all(record.source_provider == "mock" for record in records))


if __name__ == "__main__":
    unittest.main()
