from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.feedback import StoryFeedback
from app.models.story import Story
from app.services.ranking import build_feedback_profile, sync_inferred_preferences


VALID_ACTIONS = {"like", "dismiss", "save", "important"}


class FeedbackService:
    def create_feedback(
        self, db: Session, story_id: str, action: str, timestamp: datetime | None = None
    ) -> StoryFeedback:
        if action not in VALID_ACTIONS:
            raise ValueError(f"Unsupported feedback action: {action}")

        story = db.scalar(select(Story).where(Story.id == story_id))
        if story is None:
            raise LookupError(f"Story {story_id} does not exist")

        feedback = StoryFeedback(story_id=story_id, action=action, created_at=timestamp or datetime.utcnow())
        db.add(feedback)
        db.commit()
        db.refresh(feedback)
        profile = build_feedback_profile(db)
        sync_inferred_preferences(db, profile)
        return feedback


def create_feedback(db: Session, story_id: str, action: str, timestamp: datetime | None = None) -> StoryFeedback:
    return FeedbackService().create_feedback(db, story_id, action, timestamp)
