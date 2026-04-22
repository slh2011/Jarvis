from datetime import datetime

from pydantic import BaseModel


class FeedbackCreate(BaseModel):
    story_id: str
    action: str
    timestamp: datetime | None = None


class FeedbackResponse(BaseModel):
    id: str
    story_id: str
    action: str
    timestamp: datetime
    created_at: datetime
    updated_feedback: dict[str, int]
