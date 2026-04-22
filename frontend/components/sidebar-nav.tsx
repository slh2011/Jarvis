"use client";

const NAV_ITEMS = [
  { label: "Dashboard", value: "dashboard" },
  { label: "Morning Brief", value: "morning-brief" },
  { label: "Top Stories", value: "top-stories" },
  { label: "Technology", value: "technology" },
  { label: "Security", value: "security" },
  { label: "Geopolitics", value: "geopolitics" },
  { label: "Finance", value: "finance" },
];

export function SidebarNav() {
  return (
    <aside className="sidebar">
      <div className="brand-block">
        <p className="brand-mark">J</p>
        <div>
          <p className="sidebar-kicker">Javis</p>
          <h1>Executive Briefing</h1>
        </div>
      </div>

      <nav className="sidebar-nav" aria-label="Sidebar navigation">
        {NAV_ITEMS.map((item) => (
          <a key={item.value} href={`#${item.value}`} className="sidebar-link">
            {item.label}
          </a>
        ))}
      </nav>

      <div className="sidebar-card">
        <p className="sidebar-kicker">Coverage</p>
        <p>Technology, cyber security, geopolitics, and finance curated for UK-first awareness.</p>
      </div>
    </aside>
  );
}

