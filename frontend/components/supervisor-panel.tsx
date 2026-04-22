"use client";

import type { Briefing, Story } from "@/lib/types";

type SupervisorPanelProps = {
  briefing: Briefing | null;
  topStories: Story[];
  statusMessage: string;
};

export function SupervisorPanel({ briefing, topStories, statusMessage }: SupervisorPanelProps) {
  return (
    <section className="insight-panel">
      <div className="panel-header compact">
        <div>
          <p className="panel-kicker">Supervisor Insight</p>
          <h2>Why this briefing matters</h2>
        </div>
      </div>

      <p className="insight-summary">
        {briefing?.supervisor_summary ?? "Loading supervisor context and ranking rationale."}
      </p>

      <div className="insight-block">
        <p className="meta-label">Live status</p>
        <p>{statusMessage}</p>
      </div>

      <div className="insight-list">
        {topStories.slice(0, 3).map((story) => (
          <article className="insight-story" key={story.id}>
            <p className="meta-label">{story.specialist_agent}</p>
            <h3>{story.title}</h3>
            <p>{story.explanation}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

