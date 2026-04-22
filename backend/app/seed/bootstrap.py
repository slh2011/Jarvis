from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.story import Story
from app.services.mock_data import build_mock_stories


def seed_database(db: Session) -> None:
    existing_story = db.scalar(select(Story.id).limit(1))
    if existing_story:
        return

    for payload in build_mock_stories():
        db.add(Story(**payload))
    db.commit()

