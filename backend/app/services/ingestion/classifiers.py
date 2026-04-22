from __future__ import annotations

import re

from app.services.ingestion.contracts import RawStoryRecord


def _contains_any(text: str, keywords: list[str]) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in keywords)


class RuleBasedTopicClassifier:
    def classify(self, raw_story: RawStoryRecord) -> str:
        if raw_story.topic_hint:
            return raw_story.topic_hint

        text = f"{raw_story.title} {raw_story.summary}".lower()
        if _contains_any(text, ["cyber", "ransomware", "incident", "security", "resilience", "threat"]):
            return "Security"
        if _contains_any(text, ["market", "yield", "bank", "currency", "debt", "trading", "finance"]):
            return "Finance"
        if _contains_any(text, ["regulator", "defence", "policy", "state", "strategic", "autonomy"]):
            return "Geopolitics"
        return "Technology"


class RuleBasedRegionClassifier:
    def classify(self, raw_story: RawStoryRecord) -> str:
        if raw_story.region_hint:
            return raw_story.region_hint

        text = f"{raw_story.title} {raw_story.summary}".lower()
        if re.search(r"\buk\b|britain|london|nhs|bank of england|sterling", text):
            return "UK"
        if re.search(r"\beu\b|europe|european|brussels|member states", text):
            return "Europe"
        return "Global"

