from __future__ import annotations

import re

from app.services.ingestion.contracts import RawStoryRecord


class SimpleDeduplicationHook:
    def build_cluster_key(self, raw_story: RawStoryRecord, topic: str, region: str) -> str:
        headline = re.sub(r"[^a-z0-9]+", "-", raw_story.title.lower()).strip("-")
        normalized = "-".join(headline.split("-")[:6])
        return f"{region.lower()}-{topic.lower()}-{normalized}"

