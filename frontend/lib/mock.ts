import type { Briefing } from "./types";

export const fallbackBriefing: Briefing = {
  generated_at: new Date().toISOString(),
  region: "UK",
  morning_brief:
    "Technology: UK cloud spending accelerates as NHS AI pilots expand | Security: UK firms increase cyber insurance scrutiny after ransomware claims spike | Finance: Sterling edges higher as UK services outlook improves",
  supervisor_summary:
    "Fallback briefing loaded from the web app because the API is unavailable. It mirrors the supervisor ranking model and keeps the dashboard usable during local setup.",
  top_stories: [
    {
      id: "fallback-1",
      title: "UK cloud spending accelerates as NHS AI pilots expand",
      headline: "UK cloud spending accelerates as NHS AI pilots expand",
      summary:
        "Public-sector buyers are increasing cloud and AI procurement after several hospital trust pilots reported lower admin workloads and faster triage support.",
      source: "Financial Times",
      url: "https://example.com/fallback-1",
      published_at: new Date().toISOString(),
      publication_time: new Date().toISOString(),
      topic: "Technology",
      region: "UK",
      section: "Top Stories",
      link: "https://example.com/fallback-1",
      relevance_score: 9.6,
      specialist_agent: "Tech SME agent",
      explanation:
        "The supervisor agent ranked this highly because it is UK-relevant, commercially significant, and aligned with recurring technology signals.",
      feedback: {},
    },
    {
      id: "fallback-2",
      title: "UK firms increase cyber insurance scrutiny after ransomware claims spike",
      headline: "UK firms increase cyber insurance scrutiny after ransomware claims spike",
      summary:
        "Boards are revisiting policy wording and incident response obligations after a wave of mid-market ransomware disruptions.",
      source: "The Record",
      url: "https://example.com/fallback-2",
      published_at: new Date().toISOString(),
      publication_time: new Date().toISOString(),
      topic: "Security",
      region: "UK",
      section: "Top Stories",
      link: "https://example.com/fallback-2",
      relevance_score: 9.1,
      specialist_agent: "Security SME agent",
      explanation:
        "The supervisor agent pushed this story up because of strong operational relevance and high feedback potential for security-conscious users.",
      feedback: {},
    },
    {
      id: "fallback-3",
      title: "European regulators outline tighter resilience checks for major SaaS vendors",
      headline: "European regulators outline tighter resilience checks for major SaaS vendors",
      summary:
        "Draft guidance would push key software providers to demonstrate incident recovery readiness and clearer reporting pathways for enterprise outages.",
      source: "Reuters",
      url: "https://example.com/fallback-3",
      published_at: new Date().toISOString(),
      publication_time: new Date().toISOString(),
      topic: "Security",
      region: "Europe",
      section: "Top Stories",
      link: "https://example.com/fallback-3",
      relevance_score: 8.9,
      specialist_agent: "Security SME agent",
      explanation:
        "This was selected for strong European cyber resilience relevance and clear operational consequences for enterprise software buyers.",
      feedback: {},
    },
    {
      id: "fallback-4",
      title: "Chipmakers rally after new demand forecast for data-centre accelerators",
      headline: "Chipmakers rally after new demand forecast for data-centre accelerators",
      summary:
        "Analysts lifted expectations for accelerator shipments into 2027, with cloud infrastructure firms seen as secondary beneficiaries.",
      source: "Bloomberg",
      url: "https://example.com/fallback-4",
      published_at: new Date().toISOString(),
      publication_time: new Date().toISOString(),
      topic: "Finance",
      region: "Global",
      section: "Top Stories",
      link: "https://example.com/fallback-4",
      relevance_score: 8.7,
      specialist_agent: "Finance SME agent",
      explanation:
        "The supervisor agent ranked this for broad market relevance across AI infrastructure, public equities, and supply-chain positioning.",
      feedback: {},
    }
  ],
  sections: [
    {
      section: "Top Stories",
      stories: []
    },
    {
      section: "Technology",
      stories: [
        {
          id: "fallback-tech",
          title: "London fintechs prepare for stricter AI governance expectations",
          headline: "London fintechs prepare for stricter AI governance expectations",
          summary:
            "Compliance teams are building internal controls around model usage, procurement oversight, and explainability ahead of likely supervisory updates.",
          source: "Sifted",
          url: "https://example.com/fallback-tech",
          published_at: new Date().toISOString(),
          publication_time: new Date().toISOString(),
          topic: "Technology",
          region: "UK",
          section: "Technology",
          link: "https://example.com/fallback-tech",
          relevance_score: 8.8,
          specialist_agent: "Tech SME agent",
          explanation: "Selected for direct relevance to regulated UK technology businesses.",
          feedback: {}
        }
      ]
    },
    {
      section: "Security",
      stories: [
        {
          id: "fallback-security",
          title: "UK telecom operators test faster incident coordination playbooks",
          headline: "UK telecom operators test faster incident coordination playbooks",
          summary:
            "Operators are revising escalation flows with government and suppliers after resilience exercises exposed slow vendor-to-operator communication.",
          source: "Sky News",
          url: "https://example.com/fallback-security",
          published_at: new Date().toISOString(),
          publication_time: new Date().toISOString(),
          topic: "Security",
          region: "UK",
          section: "Security",
          link: "https://example.com/fallback-security",
          relevance_score: 8.5,
          specialist_agent: "Security SME agent",
          explanation: "Selected for UK infrastructure resilience relevance.",
          feedback: {}
        }
      ]
    },
    {
      section: "Geopolitics",
      stories: [
        {
          id: "fallback-geo",
          title: "Brussels backs strategic funding for energy grid digitisation",
          headline: "Brussels backs strategic funding for energy grid digitisation",
          summary:
            "EU officials are directing fresh capital toward software-led grid upgrades, aiming to improve resilience as electrification demand rises.",
          source: "Politico Europe",
          url: "https://example.com/fallback-geo",
          published_at: new Date().toISOString(),
          publication_time: new Date().toISOString(),
          topic: "Geopolitics",
          region: "Europe",
          section: "Geopolitics",
          link: "https://example.com/fallback-geo",
          relevance_score: 8.4,
          specialist_agent: "Geopolitics SME agent",
          explanation: "Selected for strategic European infrastructure implications.",
          feedback: {}
        },
        {
          id: "fallback-geo-global",
          title: "Global banks warn of renewed volatility around sovereign debt issuance",
          headline: "Global banks warn of renewed volatility around sovereign debt issuance",
          summary:
            "Trading desks are preparing for sharper moves in yields as governments lean on fresh issuance while investors reprice rate paths.",
          source: "Wall Street Journal",
          url: "https://example.com/fallback-geo-global",
          published_at: new Date().toISOString(),
          publication_time: new Date().toISOString(),
          topic: "Geopolitics",
          region: "Global",
          section: "Geopolitics",
          link: "https://example.com/fallback-geo-global",
          relevance_score: 8.1,
          specialist_agent: "Geopolitics SME agent",
          explanation: "Included for broad international policy and strategic market relevance.",
          feedback: {}
        }
      ]
    },
    {
      section: "Finance",
      stories: [
        {
          id: "fallback-finance",
          title: "Sterling edges higher as UK services outlook improves",
          headline: "Sterling edges higher as UK services outlook improves",
          summary:
            "Currency traders marked up growth expectations after stronger demand signals, though markets still expect policy caution from the Bank of England.",
          source: "Reuters",
          url: "https://example.com/fallback-finance",
          published_at: new Date().toISOString(),
          publication_time: new Date().toISOString(),
          topic: "Finance",
          region: "UK",
          section: "Finance",
          link: "https://example.com/fallback-finance",
          relevance_score: 8.2,
          specialist_agent: "Finance SME agent",
          explanation: "Selected for direct UK macro and market relevance.",
          feedback: {}
        },
        {
          id: "fallback-finance-global",
          title: "Global investors rebalance toward defensive assets as issuance pressure builds",
          headline: "Global investors rebalance toward defensive assets as issuance pressure builds",
          summary:
            "Portfolio managers are rotating into more defensive positions as debt issuance calendars grow and volatility expectations rise.",
          source: "Financial Times",
          url: "https://example.com/fallback-finance-global",
          published_at: new Date().toISOString(),
          publication_time: new Date().toISOString(),
          topic: "Finance",
          region: "Global",
          section: "Finance",
          link: "https://example.com/fallback-finance-global",
          relevance_score: 8.0,
          specialist_agent: "Finance SME agent",
          explanation: "Selected to keep global market coverage visible in fallback mode.",
          feedback: {}
        }
      ]
    }
  ]
};
