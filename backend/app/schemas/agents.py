from pydantic import BaseModel


class AgentResponse(BaseModel):
    id: str
    name: str
    role: str
    description: str
    topics: list[str]


class ExplainStoryRequest(BaseModel):
    story_id: str


class ExplainStoryResponse(BaseModel):
    story_id: str
    title: str
    explanation: str
    agent_id: str
    agent_name: str
    why_this_matters: str
    domain_summary: str
    impact_type: str
    impact_summary: str


class AskAgentRequest(BaseModel):
    question: str
    agent_id: str | None = None
    region: str = "UK"
    topic: str = "All"


class AskAgentResponse(BaseModel):
    answer: str
    agent_id: str
    agent_name: str
    suggested_follow_up: str
    referenced_story_ids: list[str]
