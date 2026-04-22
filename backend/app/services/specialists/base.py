from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class StoryContext(Protocol):
    id: str
    headline: str
    summary: str
    topic: str
    region: str
    source: str
    importance_score: float


@dataclass(frozen=True)
class SpecialistInsight:
    story_id: str
    domain: str
    why_this_matters: str
    domain_summary: str
    impact_type: str
    impact_summary: str


class SpecialistAgentService(Protocol):
    agent_id: str
    agent_name: str
    domain: str

    def analyze_story(self, story: StoryContext) -> SpecialistInsight:
        ...

    def analyze_stories(self, stories: list[StoryContext]) -> list[SpecialistInsight]:
        ...


class BaseSpecialistAgentService:
    agent_id: str
    agent_name: str
    domain: str

    def analyze_stories(self, stories: list[StoryContext]) -> list[SpecialistInsight]:
        return [self.analyze_story(story) for story in stories]

