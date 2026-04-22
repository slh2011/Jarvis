from app.services.ingestion.providers.mock import MockNewsProvider
from app.services.ingestion.service import IngestionService


def build_mock_stories() -> list[dict[str, object]]:
    normalized = IngestionService(providers=[MockNewsProvider()]).collect_stories()
    return [story.to_story_payload() for story in normalized]
