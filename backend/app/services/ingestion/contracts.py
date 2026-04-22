from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class SourceMetadata:
    provider: str
    source_type: str
    source_name: str
    source_domain: str
    source_url: str
    provider_story_id: str
    curated: bool = False


@dataclass(frozen=True)
class RawStoryRecord:
    title: str
    summary: str
    published_at: datetime
    url: str
    source_metadata: SourceMetadata
    topic_hint: str | None = None
    region_hint: str | None = None
    importance_score: float = 0.0
    novelty_score: float = 0.0
    supervisor_reason: str = ""
    specialist_agent: str = ""
    extra: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class NormalizedStoryRecord:
    headline: str
    summary: str
    source: str
    source_provider: str
    source_type: str
    source_domain: str
    source_display_name: str
    provider_story_id: str
    publication_time: datetime
    topic: str
    region: str
    section: str
    link: str
    credibility_score: float
    importance_score: float
    novelty_score: float
    supervisor_reason: str
    specialist_agent: str
    cluster_key: str

    def to_story_payload(self) -> dict[str, object]:
        return {
            "headline": self.headline,
            "summary": self.summary,
            "source": self.source,
            "source_provider": self.source_provider,
            "source_type": self.source_type,
            "source_domain": self.source_domain,
            "source_display_name": self.source_display_name,
            "provider_story_id": self.provider_story_id,
            "publication_time": self.publication_time,
            "topic": self.topic,
            "region": self.region,
            "section": self.section,
            "link": self.link,
            "credibility_score": self.credibility_score,
            "importance_score": self.importance_score,
            "novelty_score": self.novelty_score,
            "supervisor_reason": self.supervisor_reason,
            "specialist_agent": self.specialist_agent,
            "cluster_key": self.cluster_key,
        }


class NewsProvider(Protocol):
    provider_name: str

    def fetch_stories(self) -> list[RawStoryRecord]:
        ...


class TopicClassifier(Protocol):
    def classify(self, raw_story: RawStoryRecord) -> str:
        ...


class RegionClassifier(Protocol):
    def classify(self, raw_story: RawStoryRecord) -> str:
        ...


class DeduplicationHook(Protocol):
    def build_cluster_key(self, raw_story: RawStoryRecord, topic: str, region: str) -> str:
        ...

