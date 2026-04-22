from datetime import datetime

from pydantic import BaseModel, Field


class PreferencesBase(BaseModel):
    preferred_topics: list[str] = Field(
        default_factory=lambda: ["Technology", "Security", "Geopolitics", "Finance"]
    )
    preferred_regions: list[str] = Field(default_factory=lambda: ["UK", "Europe", "Global"])
    preferred_sources: list[str] = Field(default_factory=list)
    suppressed_topics: list[str] = Field(default_factory=list)
    suppressed_sources: list[str] = Field(default_factory=list)
    sort_by: str = "relevance"
    sort_order: str = "desc"


class PreferencesUpdate(PreferencesBase):
    pass


class PreferencesResponse(PreferencesBase):
    id: str
    updated_at: datetime
