from collections import defaultdict
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.story import Story
from app.schemas.story import BriefingResponse, StoryResponse, StorySectionResponse
from app.services.ranking import (
    SECTION_LIMITS,
    build_feedback_profile,
    get_feedback_counts,
    rank_and_deduplicate,
)


class StoryService:
    def list_stories(
        self,
        db: Session,
        *,
        region: str | None = None,
        topic: str | None = None,
        section: str | None = None,
        limit: int = 20,
        sort_by: str = "relevance",
        order: str = "desc",
    ) -> list[StoryResponse]:
        stmt = select(Story)
        if region and region != "All":
            stmt = stmt.where(Story.region == region)
        if topic and topic != "All":
            stmt = stmt.where(Story.topic == topic)
        if section and section != "All":
            stmt = stmt.where(Story.section == section)

        stories = list(db.scalars(stmt))
        feedback_counts = get_feedback_counts(db)
        feedback_profile = build_feedback_profile(db)
        ranked = rank_and_deduplicate(stories, feedback_counts, profile=feedback_profile)

        reverse = order != "asc"
        if sort_by == "published_at":
            ranked = sorted(ranked, key=lambda story: story.published_at, reverse=reverse)
        else:
            ranked = sorted(ranked, key=lambda story: story.relevance_score, reverse=reverse)
        return ranked[:limit]

    def get_story(self, db: Session, story_id: str) -> StoryResponse:
        story = db.scalar(select(Story).where(Story.id == story_id))
        if story is None:
            raise LookupError(f"Story {story_id} does not exist")

        feedback_counts = get_feedback_counts(db)
        feedback_profile = build_feedback_profile(db)
        ranked = rank_and_deduplicate([story], feedback_counts, profile=feedback_profile)
        if not ranked:
            raise LookupError(f"Story {story_id} does not exist")
        return ranked[0]

    def build_briefing(self, db: Session, region: str, topic: str | None = None) -> BriefingResponse:
        ranked_stories = self.list_stories(db, region=region, topic=topic, limit=40)
        section_map: dict[str, list[StoryResponse]] = defaultdict(list)
        for story in ranked_stories:
            section_map[story.section].append(story)

        ordered_sections = ["Top Stories", "Technology", "Security", "Geopolitics", "Finance"]
        section_payload = [
            StorySectionResponse(section=name, stories=section_map.get(name, [])[: SECTION_LIMITS.get(name, 4)])
            for name in ordered_sections
        ]

        top_stories = section_map.get("Top Stories", [])[:4]
        morning_candidates = ranked_stories[:3]
        morning_brief = " | ".join(f"{story.topic}: {story.title}" for story in morning_candidates)
        supervisor_summary = (
            f"The supervisor agent prioritized {region} developments first, removed duplicate cluster coverage, "
            "and blended editorial importance with your feedback signals to rank this briefing."
        )

        return BriefingResponse(
            generated_at=datetime.utcnow(),
            region=region,
            morning_brief=morning_brief,
            supervisor_summary=supervisor_summary,
            top_stories=top_stories,
            sections=section_payload,
        )


def list_ranked_stories(
    db: Session,
    *,
    region: str | None = None,
    topic: str | None = None,
    section: str | None = None,
    limit: int = 20,
    sort_by: str = "relevance",
    order: str = "desc",
) -> list[StoryResponse]:
    return StoryService().list_stories(
        db,
        region=region,
        topic=topic,
        section=section,
        limit=limit,
        sort_by=sort_by,
        order=order,
    )


def build_briefing(db: Session, region: str, topic: str | None = None) -> BriefingResponse:
    return StoryService().build_briefing(db, region, topic=topic)
