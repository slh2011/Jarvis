from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.agents import (
    AgentResponse,
    AskAgentRequest,
    AskAgentResponse,
    ExplainStoryRequest,
    ExplainStoryResponse,
)
from app.schemas.feedback import FeedbackCreate, FeedbackResponse
from app.schemas.preferences import PreferencesResponse, PreferencesUpdate
from app.schemas.story import BriefingResponse, StoryResponse
from app.services.agents import AgentService
from app.services.feedback import create_feedback
from app.services.preferences import PreferenceService
from app.services.ranking import get_feedback_counts
from app.services.stories import StoryService, build_briefing, list_ranked_stories


router = APIRouter()
story_service = StoryService()
preference_service = PreferenceService()
agent_service = AgentService(story_service)


@router.get("/stories", response_model=list[StoryResponse], tags=["stories"])
def get_stories(
    region: str = Query(default="All"),
    topic: str = Query(default="All"),
    section: str = Query(default="All"),
    limit: int = Query(default=20, le=50),
    sort_by: str = Query(default="relevance"),
    order: str = Query(default="desc"),
    db: Session = Depends(get_db),
) -> list[StoryResponse]:
    return list_ranked_stories(
        db,
        region=region,
        topic=topic,
        section=section,
        limit=limit,
        sort_by=sort_by,
        order=order,
    )


@router.get("/stories/{story_id}", response_model=StoryResponse, tags=["stories"])
def get_story(story_id: str, db: Session = Depends(get_db)) -> StoryResponse:
    try:
        return story_service.get_story(db, story_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/briefing", response_model=BriefingResponse, tags=["briefing"])
def get_briefing(
    region: str = Query(default="UK"),
    topic: str = Query(default="All"),
    db: Session = Depends(get_db),
) -> BriefingResponse:
    return build_briefing(db, region, topic=None if topic == "All" else topic)


@router.post("/feedback", response_model=FeedbackResponse, tags=["feedback"])
def post_feedback(payload: FeedbackCreate, db: Session = Depends(get_db)) -> FeedbackResponse:
    try:
        feedback = create_feedback(db, payload.story_id, payload.action, payload.timestamp)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    updated_feedback = get_feedback_counts(db).get(payload.story_id, {})
    return FeedbackResponse(
        id=feedback.id,
        story_id=feedback.story_id,
        action=feedback.action,
        timestamp=feedback.created_at,
        created_at=feedback.created_at,
        updated_feedback=updated_feedback,
    )


@router.get("/preferences", response_model=PreferencesResponse, tags=["preferences"])
def get_preferences(db: Session = Depends(get_db)) -> PreferencesResponse:
    return preference_service.get_preferences(db)


@router.post("/preferences", response_model=PreferencesResponse, tags=["preferences"])
def post_preferences(payload: PreferencesUpdate, db: Session = Depends(get_db)) -> PreferencesResponse:
    return preference_service.update_preferences(db, payload)


@router.get("/agents", response_model=list[AgentResponse], tags=["agents"])
def get_agents() -> list[AgentResponse]:
    return agent_service.list_agents()


@router.post("/agents/explain-story", response_model=ExplainStoryResponse, tags=["agents"])
def explain_story(payload: ExplainStoryRequest, db: Session = Depends(get_db)) -> ExplainStoryResponse:
    try:
        return agent_service.explain_story(db, payload.story_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/agents/ask", response_model=AskAgentResponse, tags=["agents"])
def ask_agent(payload: AskAgentRequest, db: Session = Depends(get_db)) -> AskAgentResponse:
    return agent_service.ask_agent(
        db,
        question=payload.question,
        region=payload.region,
        topic=payload.topic,
        agent_id=payload.agent_id,
    )
