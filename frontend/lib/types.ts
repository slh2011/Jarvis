export type Region = "UK" | "Europe" | "Global";
export type Topic = "All" | "Technology" | "Security" | "Geopolitics" | "Finance";

export type Story = {
  id: string;
  title: string;
  headline: string;
  summary: string;
  source: string;
  url: string;
  published_at: string;
  publication_time: string;
  topic: string;
  region: Region;
  section: string;
  link: string;
  relevance_score: number;
  specialist_agent: string;
  explanation: string;
  explanation_trace?: string[];
  feedback: Record<string, number>;
};

export type StorySection = {
  section: string;
  stories: Story[];
};

export type Briefing = {
  generated_at: string;
  region: Region;
  morning_brief: string;
  supervisor_summary: string;
  top_stories: Story[];
  sections: StorySection[];
};

export type StoryAction = "like" | "dismiss" | "save" | "important";

export type Agent = {
  id: string;
  name: string;
  role: string;
  description: string;
  topics: string[];
};

export type AskAgentResponse = {
  answer: string;
  agent_id: string;
  agent_name: string;
  suggested_follow_up: string;
  referenced_story_ids: string[];
};
