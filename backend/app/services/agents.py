from sqlalchemy.orm import Session

from app.schemas.agents import AgentResponse, AskAgentResponse, ExplainStoryResponse
from app.services.specialists.registry import get_specialist_for_topic
from app.services.stories import StoryService


class AgentService:
    def __init__(self, story_service: StoryService) -> None:
        self.story_service = story_service

    def list_agents(self) -> list[AgentResponse]:
        return [
            AgentResponse(
                id="supervisor",
                name="Supervisor agent",
                role="supervisor",
                description="Ranks stories, deduplicates overlap, and explains why each story is in the briefing.",
                topics=["Technology", "Security", "Geopolitics", "Finance"],
            ),
            AgentResponse(
                id="tech-sme",
                name="Tech SME agent",
                role="specialist",
                description="Tracks technology, AI, cloud, startups, and developer ecosystem signals.",
                topics=["Technology"],
            ),
            AgentResponse(
                id="security-sme",
                name="Security SME agent",
                role="specialist",
                description="Tracks cyber security incidents, resilience, software supply chain, and regulation.",
                topics=["Security"],
            ),
            AgentResponse(
                id="geopolitics-sme",
                name="Geopolitics SME agent",
                role="specialist",
                description="Tracks strategic competition, defence, energy, and state-level policy shifts.",
                topics=["Geopolitics"],
            ),
            AgentResponse(
                id="finance-sme",
                name="Finance SME agent",
                role="specialist",
                description="Tracks macro, markets, capital allocation, and financial-system developments.",
                topics=["Finance"],
            ),
        ]

    def explain_story(self, db: Session, story_id: str) -> ExplainStoryResponse:
        story = self.story_service.get_story(db, story_id)
        specialist = get_specialist_for_topic(story.topic)
        insight = specialist.analyze_story(story)
        return ExplainStoryResponse(
            story_id=story.id,
            title=story.title,
            explanation=story.explanation,
            agent_id=specialist.agent_id,
            agent_name=specialist.agent_name,
            why_this_matters=insight.why_this_matters,
            domain_summary=insight.domain_summary,
            impact_type=insight.impact_type,
            impact_summary=insight.impact_summary,
        )

    def ask_agent(
        self,
        db: Session,
        *,
        question: str,
        region: str = "UK",
        topic: str = "All",
        agent_id: str | None = None,
    ) -> AskAgentResponse:
        stories = self.story_service.list_stories(db, region=region, topic=topic, limit=6)
        if not stories:
            selected_agent_id = agent_id or "supervisor"
            selected_agent_name = next(
                (agent.name for agent in self.list_agents() if agent.id == selected_agent_id),
                "Supervisor agent",
            )
            return AskAgentResponse(
                answer="I do not have matching stories in the current briefing yet, so I cannot give a grounded answer.",
                agent_id=selected_agent_id,
                agent_name=selected_agent_name,
                suggested_follow_up="Try broadening the region or topic filter and ask again.",
                referenced_story_ids=[],
            )

        normalized_question = question.lower()
        if agent_id and agent_id != "supervisor":
            selected_agent = next((agent for agent in self.list_agents() if agent.id == agent_id), None)
            selected_topic = selected_agent.topics[0] if selected_agent and selected_agent.topics else topic
            if selected_topic != "All":
                stories = [story for story in stories if story.topic == selected_topic] or stories
        else:
            if "security" in normalized_question or "cyber" in normalized_question:
                stories = [story for story in stories if story.topic == "Security"] or stories
            elif "finance" in normalized_question or "market" in normalized_question or "macro" in normalized_question:
                stories = [story for story in stories if story.topic == "Finance"] or stories
            elif "geopolitics" in normalized_question or "policy" in normalized_question or "state" in normalized_question:
                stories = [story for story in stories if story.topic == "Geopolitics"] or stories
            elif "tech" in normalized_question or "platform" in normalized_question or "ai" in normalized_question:
                stories = [story for story in stories if story.topic == "Technology"] or stories

        primary_story = stories[0]
        specialist = get_specialist_for_topic(primary_story.topic)
        insight = specialist.analyze_story(primary_story)

        if "risk" in normalized_question or "threat" in normalized_question:
            angle = insight.impact_summary
        elif "why" in normalized_question or "matter" in normalized_question:
            angle = insight.why_this_matters
        else:
            angle = insight.domain_summary

        answer = (
            f"{specialist.agent_name}: {primary_story.title}. {angle} "
            f"Right now the strongest supporting signal is {primary_story.explanation.lower()}"
        )
        suggested_follow_up = (
            f"Ask me to compare this with another {primary_story.topic.lower()} story, or ask what action a team should take next."
        )
        return AskAgentResponse(
            answer=answer,
            agent_id=specialist.agent_id,
            agent_name=specialist.agent_name,
            suggested_follow_up=suggested_follow_up,
            referenced_story_ids=[story.id for story in stories[:3]],
        )
