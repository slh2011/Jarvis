from __future__ import annotations

from urllib.parse import urlparse

from app.services.ingestion.classifiers import RuleBasedRegionClassifier, RuleBasedTopicClassifier
from app.services.ingestion.contracts import (
    DeduplicationHook,
    NormalizedStoryRecord,
    RawStoryRecord,
    RegionClassifier,
    TopicClassifier,
)
from app.services.ingestion.dedup import SimpleDeduplicationHook


TOPIC_TO_SECTION = {
    "Technology": "Technology",
    "Security": "Security",
    "Geopolitics": "Geopolitics",
    "Finance": "Finance",
}

TOPIC_TO_SPECIALIST = {
    "Technology": "Tech SME agent",
    "Security": "Security SME agent",
    "Geopolitics": "Geopolitics SME agent",
    "Finance": "Finance SME agent",
}


class StoryNormalizer:
    def __init__(
        self,
        topic_classifier: TopicClassifier | None = None,
        region_classifier: RegionClassifier | None = None,
        deduplication_hook: DeduplicationHook | None = None,
    ) -> None:
        self.topic_classifier = topic_classifier or RuleBasedTopicClassifier()
        self.region_classifier = region_classifier or RuleBasedRegionClassifier()
        self.deduplication_hook = deduplication_hook or SimpleDeduplicationHook()

    def normalize(self, raw_story: RawStoryRecord) -> NormalizedStoryRecord:
        topic = self.topic_classifier.classify(raw_story)
        region = self.region_classifier.classify(raw_story)
        section = raw_story.extra.get("section", TOPIC_TO_SECTION.get(topic, "Top Stories"))
        specialist_agent = raw_story.specialist_agent or TOPIC_TO_SPECIALIST.get(topic, "Tech SME agent")
        cluster_key = self.deduplication_hook.build_cluster_key(raw_story, topic, region)
        source_domain = raw_story.source_metadata.source_domain or urlparse(raw_story.url).netloc

        return NormalizedStoryRecord(
            headline=raw_story.title,
            summary=raw_story.summary,
            source=raw_story.source_metadata.source_name,
            source_provider=raw_story.source_metadata.provider,
            source_type=raw_story.source_metadata.source_type,
            source_domain=source_domain,
            source_display_name=raw_story.source_metadata.source_name,
            provider_story_id=raw_story.source_metadata.provider_story_id,
            publication_time=raw_story.published_at,
            topic=topic,
            region=region,
            section=str(section),
            link=raw_story.url,
            credibility_score=float(raw_story.extra.get("credibility_score", 0.0)),
            importance_score=raw_story.importance_score,
            novelty_score=raw_story.novelty_score,
            supervisor_reason=raw_story.supervisor_reason,
            specialist_agent=specialist_agent,
            cluster_key=cluster_key,
        )

