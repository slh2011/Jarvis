from datetime import datetime
from typing import Any

from pydantic import BaseModel
from pydantic.config import ConfigDict


class StoryResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    title: str
    summary: str
    source: str
    source_provider: str = ""
    source_type: str = ""
    source_domain: str = ""
    source_display_name: str = ""
    provider_story_id: str = ""
    url: str
    published_at: datetime
    topic: str
    region: str
    relevance_score: float
    credibility_score: float = 0.0
    section: str
    explanation: str
    explanation_trace: list[str] = []
    specialist_agent: str
    feedback: dict[str, int]
    headline: str
    link: str
    publication_time: datetime

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "StoryResponse":
        return cls(**payload)


class StorySectionResponse(BaseModel):
    section: str
    stories: list[StoryResponse]


class BriefingResponse(BaseModel):
    generated_at: datetime
    region: str
    morning_brief: str
    supervisor_summary: str
    top_stories: list[StoryResponse]
    sections: list[StorySectionResponse]
