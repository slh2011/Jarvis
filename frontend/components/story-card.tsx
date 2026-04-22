"use client";

import { useMemo, useState } from "react";

import type { Story, StoryAction } from "@/lib/types";

function formatTime(timestamp: string) {
  return new Intl.DateTimeFormat("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
    day: "2-digit",
    month: "short",
  }).format(new Date(timestamp));
}

type StoryCardProps = {
  story: Story;
  onAction: (storyId: string, action: StoryAction) => void;
  lastAction?: StoryAction | null;
  onReadAloud?: (story: Story) => void;
};

export function StoryCard({ story, onAction, lastAction, onReadAloud }: StoryCardProps) {
  const [isWhyShownOpen, setIsWhyShownOpen] = useState(false);
  const actions: Array<{ label: string; action: StoryAction }> = [
    { label: "Like", action: "like" },
    { label: "Dismiss", action: "dismiss" },
    { label: "Save", action: "save" },
    { label: "Important", action: "important" },
  ];
  const traceItems = useMemo(() => {
    if (story.explanation_trace && story.explanation_trace.length > 0) {
      return story.explanation_trace;
    }
    return [story.explanation];
  }, [story.explanation, story.explanation_trace]);

  const regionClassName =
    story.region === "UK" ? "story-pill region-uk" : story.region === "Europe" ? "story-pill region-eu" : "story-pill region-global";

  return (
    <article className="story-card">
      <div className="story-card-top">
        <div className="story-pills">
          <span className="story-pill">{story.topic}</span>
          <span className={regionClassName}>{story.region === "Europe" ? "EU" : story.region}</span>
        </div>
        <span className="story-time">{formatTime(story.published_at)}</span>
      </div>

      <h3 className="story-title">{story.title}</h3>
      <p className="story-summary">{story.summary}</p>

      <div className="story-detail-row">
        <span>{story.source}</span>
        <span>{story.specialist_agent}</span>
        <span>Score {story.relevance_score}</span>
      </div>

      <div className="story-why-shown">
        <button
          type="button"
          className={`why-shown-toggle ${isWhyShownOpen ? "open" : ""}`}
          onClick={() => setIsWhyShownOpen((current) => !current)}
        >
          <span>Why shown</span>
          <span>{isWhyShownOpen ? "Hide" : "Expand"}</span>
        </button>
        {isWhyShownOpen ? (
          <div className="why-shown-panel">
            {traceItems.map((item) => (
              <p key={item}>{item}</p>
            ))}
          </div>
        ) : null}
      </div>

      <div className="story-footer">
        <div className="story-meta-grid">
          <div>
            <span className="meta-label">Region</span>
            <span>{story.region}</span>
          </div>
          <div>
            <span className="meta-label">Topic</span>
            <span>{story.topic}</span>
          </div>
        </div>
        <a className="story-link" href={story.url} target="_blank" rel="noreferrer">
          Open source
        </a>
      </div>

      {onReadAloud ? (
        <button type="button" className="read-aloud-button" onClick={() => onReadAloud(story)}>
          Read summary aloud
        </button>
      ) : null}

      <div className="story-actions">
        {actions.map((item) => (
          <button
            key={item.action}
            type="button"
            className={lastAction === item.action ? "active" : ""}
            onClick={() => onAction(story.id, item.action)}
          >
            {item.label}
          </button>
        ))}
      </div>
    </article>
  );
}
