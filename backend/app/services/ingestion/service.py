from __future__ import annotations

from app.services.ingestion.contracts import NewsProvider, NormalizedStoryRecord
from app.services.ingestion.normalizer import StoryNormalizer


class IngestionService:
    def __init__(self, providers: list[NewsProvider], normalizer: StoryNormalizer | None = None) -> None:
        self.providers = providers
        self.normalizer = normalizer or StoryNormalizer()

    def collect_stories(self) -> list[NormalizedStoryRecord]:
        normalized: list[NormalizedStoryRecord] = []
        for provider in self.providers:
            for raw_story in provider.fetch_stories():
                normalized.append(self.normalizer.normalize(raw_story))
        return normalized
