"use client";

import type { Region, Topic } from "@/lib/types";

const REGIONS: Region[] = ["UK", "Europe", "Global"];
const TOPICS: Topic[] = ["All", "Technology", "Security", "Geopolitics", "Finance"];

type FilterBarProps = {
  region: Region;
  topic: Topic;
  onRegionChange: (region: Region) => void;
  onTopicChange: (topic: Topic) => void;
};

export function FilterBar({ region, topic, onRegionChange, onTopicChange }: FilterBarProps) {
  return (
    <section className="filter-bar content-panel">
      <div className="filter-group">
        <p className="panel-kicker">Region</p>
        <div className="filter-tabs" role="tablist" aria-label="Region selector">
          {REGIONS.map((item) => (
            <button
              key={item}
              type="button"
              className={item === region ? "active" : ""}
              onClick={() => onRegionChange(item)}
            >
              {item === "Europe" ? "EU" : item}
            </button>
          ))}
        </div>
      </div>

      <div className="filter-group">
        <p className="panel-kicker">Topic</p>
        <div className="filter-tabs" role="tablist" aria-label="Topic selector">
          {TOPICS.map((item) => (
            <button
              key={item}
              type="button"
              className={item === topic ? "active" : ""}
              onClick={() => onTopicChange(item)}
            >
              {item}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}

