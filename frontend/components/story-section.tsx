"use client";

import type { Story, StoryAction } from "@/lib/types";

import { StoryCard } from "@/components/story-card";

type StorySectionProps = {
  title: string;
  stories: Story[];
  onAction: (storyId: string, action: StoryAction) => void;
  storyActions?: Record<string, StoryAction | null>;
  isLoading?: boolean;
  emptyMessage?: string;
  onReadAloud?: (story: Story) => void;
};

export function StorySection({
  title,
  stories,
  onAction,
  storyActions,
  isLoading = false,
  emptyMessage = "No stories matched the current filters.",
  onReadAloud,
}: StorySectionProps) {
  return (
    <section className="content-panel">
      <div className="panel-header">
        <div>
          <p className="panel-kicker">Story group</p>
          <h2>{title}</h2>
        </div>
        <span className="panel-count">{isLoading ? "Refreshing..." : `${stories.length} stories`}</span>
      </div>
      {isLoading ? (
        <div className="story-grid">
          {Array.from({ length: 4 }).map((_, index) => (
            <article key={`${title}-${index}`} className="story-card story-card-skeleton">
              <div className="skeleton-line short" />
              <div className="skeleton-line medium" />
              <div className="skeleton-line full" />
              <div className="skeleton-line full" />
              <div className="skeleton-line medium" />
            </article>
          ))}
        </div>
      ) : stories.length === 0 ? (
        <div className="empty-state">
          <p className="empty-title">No stories here yet</p>
          <p>{emptyMessage}</p>
        </div>
      ) : (
        <div className="story-grid">
          {stories.map((story) => (
            <StoryCard
              key={story.id}
              story={story}
              onAction={onAction}
              lastAction={storyActions?.[story.id] ?? null}
              onReadAloud={onReadAloud}
            />
          ))}
        </div>
      )}
    </section>
  );
}
