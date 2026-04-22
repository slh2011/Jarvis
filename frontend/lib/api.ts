import { fallbackBriefing } from "./mock";
import type { Agent, AskAgentResponse, Briefing, Region, Story, StoryAction, Topic } from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export async function getBriefing(region: Region): Promise<Briefing> {
  try {
    const response = await fetch(`${API_BASE_URL}/briefing?region=${region}`, {
      cache: "no-store",
    });

    if (!response.ok) {
      throw new Error(`Briefing request failed: ${response.status}`);
    }

    return (await response.json()) as Briefing;
  } catch (_error) {
    return {
      ...fallbackBriefing,
      region,
    };
  }
}

export async function getStories(region: Region, topic: Topic): Promise<Story[]> {
  try {
    const params = new URLSearchParams({
      region,
      topic,
      limit: "24",
    });
    const response = await fetch(`${API_BASE_URL}/stories?${params.toString()}`, {
      cache: "no-store",
    });

    if (!response.ok) {
      throw new Error(`Stories request failed: ${response.status}`);
    }

    return (await response.json()) as Story[];
  } catch (_error) {
    const allStories = [
      ...fallbackBriefing.top_stories,
      ...fallbackBriefing.sections.flatMap((section) => section.stories),
    ];

    return allStories.filter((story) => {
      const regionMatch = story.region === region;
      const topicMatch = topic === "All" || story.topic === topic;
      return regionMatch && topicMatch;
    });
  }
}

export async function sendFeedback(storyId: string, action: StoryAction): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/feedback`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      story_id: storyId,
      action,
    }),
  });

  if (!response.ok) {
    throw new Error(`Feedback request failed: ${response.status}`);
  }
}

export async function getAgents(): Promise<Agent[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/agents`, {
      cache: "no-store",
    });

    if (!response.ok) {
      throw new Error(`Agents request failed: ${response.status}`);
    }

    return (await response.json()) as Agent[];
  } catch (_error) {
    return [
      {
        id: "supervisor",
        name: "Supervisor agent",
        role: "supervisor",
        description: "Ranks relevance, removes duplicates, and explains story selection.",
        topics: ["Technology", "Security", "Geopolitics", "Finance"],
      },
      {
        id: "tech-sme",
        name: "Tech SME agent",
        role: "specialist",
        description: "Tracks technology, AI, cloud, and startup ecosystem signals.",
        topics: ["Technology"],
      },
      {
        id: "security-sme",
        name: "Security SME agent",
        role: "specialist",
        description: "Tracks cyber security incidents, resilience, and regulatory risk.",
        topics: ["Security"],
      },
      {
        id: "geopolitics-sme",
        name: "Geopolitics SME agent",
        role: "specialist",
        description: "Tracks strategic competition, state policy, defence, and energy.",
        topics: ["Geopolitics"],
      },
      {
        id: "finance-sme",
        name: "Finance SME agent",
        role: "specialist",
        description: "Tracks markets, macro, capital allocation, and financial-system moves.",
        topics: ["Finance"],
      },
    ];
  }
}

export async function askAgent(
  question: string,
  *,
  agentId: string | null,
  region: Region,
  topic: Topic,
): Promise<AskAgentResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/agents/ask`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        question,
        agent_id: agentId,
        region,
        topic,
      }),
    });

    if (!response.ok) {
      throw new Error(`Ask agent request failed: ${response.status}`);
    }

    return (await response.json()) as AskAgentResponse;
  } catch (_error) {
    return {
      answer:
        "Javis cannot reach the backend right now, but the voice interface is ready. Once the API is live, spoken questions will be answered from the active briefing.",
      agent_id: agentId ?? "supervisor",
      agent_name: agentId ? "Selected specialist" : "Supervisor agent",
      suggested_follow_up: "Try asking which story matters most today or what risks are rising fastest.",
      referenced_story_ids: [],
    };
  }
}
