"use client";

import { useEffect, useMemo, useState, useTransition } from "react";

import { AskSmePanel } from "@/components/ask-sme-panel";
import { FilterBar } from "@/components/filter-bar";
import { SidebarNav } from "@/components/sidebar-nav";
import { StorySection } from "@/components/story-section";
import { SupervisorPanel } from "@/components/supervisor-panel";
import { getAgents, getBriefing, getStories, sendFeedback } from "@/lib/api";
import type { Agent, Briefing, Region, Story, StoryAction, Topic } from "@/lib/types";

const SECTION_ORDER = ["Top Stories", "Technology", "Security", "Geopolitics", "Finance"];

export function Dashboard() {
  const [region, setRegion] = useState<Region>("UK");
  const [topic, setTopic] = useState<Topic>("All");
  const [briefing, setBriefing] = useState<Briefing | null>(null);
  const [stories, setStories] = useState<Story[]>([]);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [savedStories, setSavedStories] = useState<Story[]>([]);
  const [storyActions, setStoryActions] = useState<Record<string, StoryAction | null>>({});
  const [isPending, startTransition] = useTransition();
  const [statusMessage, setStatusMessage] = useState("Loading executive briefing...");

  useEffect(() => {
    let active = true;

    startTransition(() => {
      void Promise.all([getBriefing(region), getStories(region, topic), getAgents()]).then(
        ([nextBriefing, nextStories, nextAgents]) => {
          if (!active) {
            return;
          }
          setBriefing(nextBriefing);
          setStories(nextStories);
          setAgents(nextAgents);
          setStatusMessage(`Live ${region} briefing refreshed with ${topic.toLowerCase()} coverage.`);
        },
      );
    });

    return () => {
      active = false;
    };
  }, [region, topic]);

  async function handleAction(storyId: string, action: StoryAction) {
    setStoryActions((current) => ({
      ...current,
      [storyId]: action,
    }));

    const selectedStory = stories.find((story) => story.id === storyId);
    if (selectedStory && action === "save") {
      setSavedStories((current) =>
        current.some((story) => story.id === storyId) ? current : [selectedStory, ...current],
      );
    }
    if (action === "dismiss") {
      setSavedStories((current) => current.filter((story) => story.id !== storyId));
    }

    setStatusMessage(`Recorded ${action} feedback for ranking.`);
    try {
      await sendFeedback(storyId, action);
      const [refreshedBriefing, refreshedStories] = await Promise.all([
        getBriefing(region),
        getStories(region, topic),
      ]);
      setBriefing(refreshedBriefing);
      setStories(refreshedStories);
    } catch (_error) {
      setStatusMessage("Running in fallback mode while the backend is unavailable.");
    }
  }

  const groupedStories = useMemo(
    () =>
      SECTION_ORDER.map((section) => ({
        section,
        stories: stories.filter((story) => story.section === section),
      })).filter((section) => section.section === "Top Stories" || section.stories.length > 0),
    [stories],
  );

  const topStories = groupedStories.find((section) => section.section === "Top Stories")?.stories ?? [];
  const categorySections = groupedStories.filter((section) => section.section !== "Top Stories");
  const morningBriefText = briefing?.morning_brief ?? "Loading ranked stories, policy shifts, and market signals.";
  const trendingStories = useMemo(
    () =>
      SECTION_ORDER.map((section) => stories.find((story) => story.section === section))
        .filter((story): story is Story => Boolean(story))
        .slice(0, 4),
    [stories],
  );

  function speakText(text: string) {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) {
      setStatusMessage("Voice output is not supported in this browser.");
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-GB";
    utterance.rate = 1;
    utterance.pitch = 1;
    window.speechSynthesis.speak(utterance);
    setStatusMessage("Reading aloud.");
  }

  function handleReadStoryAloud(story: Story) {
    speakText(`${story.title}. ${story.summary}. Why shown: ${story.explanation}`);
  }

  return (
    <main className="dashboard-shell">
      <div className="dashboard-background" />
      <SidebarNav />

      <section className="dashboard-main">
        <section className="content-panel ai-banner-panel">
          <div className="ai-banner-row">
            <div>
              <p className="panel-kicker">AI Briefing</p>
              <h2>Signal-ranked briefing assembled across domains with personalisation and specialist oversight.</h2>
            </div>
            <div className="ai-badge">Adaptive mode</div>
          </div>
        </section>

        <div id="dashboard">
          <section id="morning-brief" className="content-panel morning-brief-panel">
            <div className="panel-header">
              <div>
                <p className="panel-kicker">Morning Brief</p>
                <h2>Daily signal, ranked for executive awareness.</h2>
              </div>
              <div className="brief-status">
                <span>{isPending ? "Refreshing" : "Live"}</span>
                <span>{briefing?.region ?? region}</span>
              </div>
            </div>
            <p className="brief-copy">{morningBriefText}</p>
            <div className="brief-metrics">
              <div>
                <span className="metric-label">Coverage priority</span>
                <strong>UK / Europe / Global</strong>
              </div>
              <div>
                <span className="metric-label">Stories loaded</span>
                <strong>{stories.length}</strong>
              </div>
              <div>
                <span className="metric-label">Status</span>
                <strong>{statusMessage}</strong>
              </div>
            </div>
          </section>
        </div>

        <FilterBar
          region={region}
          topic={topic}
          onRegionChange={setRegion}
          onTopicChange={setTopic}
        />

        <section className="content-panel trending-panel">
          <div className="panel-header">
            <div>
              <p className="panel-kicker">Cross-domain view</p>
              <h2>Trending across domains</h2>
            </div>
            <span className="panel-count">{trendingStories.length} signals</span>
          </div>
          {isPending ? (
            <div className="trending-grid">
              {Array.from({ length: 4 }).map((_, index) => (
                <div key={`trend-${index}`} className="trending-card trending-card-skeleton">
                  <div className="skeleton-line short" />
                  <div className="skeleton-line medium" />
                  <div className="skeleton-line full" />
                </div>
              ))}
            </div>
          ) : trendingStories.length === 0 ? (
            <div className="empty-state compact">
              <p className="empty-title">No trending stories yet</p>
              <p>As fresh stories arrive, this panel will surface the strongest signal from each domain.</p>
            </div>
          ) : (
            <div className="trending-grid">
              {trendingStories.map((story) => (
                <article key={story.id} className="trending-card">
                  <p className="panel-kicker">{story.topic}</p>
                  <h3>{story.title}</h3>
                  <p>{story.summary}</p>
                  <span className="trending-meta">
                    {story.region} · {story.source}
                  </span>
                </article>
              ))}
            </div>
          )}
        </section>

        <div id="top-stories">
          <StorySection
            title="Top Stories"
            stories={topStories}
            onAction={handleAction}
            storyActions={storyActions}
            isLoading={isPending && stories.length === 0}
            onReadAloud={handleReadStoryAloud}
          />
        </div>

        {categorySections.map((section) => (
          <div key={section.section} id={section.section.toLowerCase()}>
            <StorySection
              title={section.section}
              stories={section.stories}
              onAction={handleAction}
              storyActions={storyActions}
              isLoading={isPending && stories.length === 0}
              emptyMessage={`No ${section.section.toLowerCase()} stories matched the current filters.`}
              onReadAloud={handleReadStoryAloud}
            />
          </div>
        ))}

        <div id="saved-for-later">
          <StorySection
            title="Saved for later"
            stories={savedStories}
            onAction={handleAction}
            storyActions={storyActions}
            emptyMessage="Save stories from any section to build your review queue here."
            onReadAloud={handleReadStoryAloud}
          />
        </div>
      </section>

      <aside className="dashboard-rail">
        <SupervisorPanel briefing={briefing} topStories={topStories} statusMessage={statusMessage} />
        <AskSmePanel
          agents={agents}
          region={region}
          topic={topic}
          briefingText={morningBriefText}
        />
      </aside>
    </main>
  );
}
