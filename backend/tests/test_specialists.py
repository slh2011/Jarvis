import unittest

from app.services.specialists.finance import FinanceSpecialistAgent
from app.services.specialists.geopolitics import GeopoliticsSpecialistAgent
from app.services.specialists.registry import get_specialist_for_topic
from app.services.specialists.security import SecuritySpecialistAgent
from app.services.specialists.technology import TechnologySpecialistAgent


class StoryStub:
    def __init__(self, *, story_id: str, headline: str, summary: str, topic: str, region: str, source: str) -> None:
        self.id = story_id
        self.headline = headline
        self.summary = summary
        self.topic = topic
        self.region = region
        self.source = source
        self.importance_score = 8.5


class SpecialistAgentsTest(unittest.TestCase):
    def test_technology_agent_returns_opportunity_view(self) -> None:
        story = StoryStub(
            story_id="1",
            headline="Platform regulation tightens",
            summary="Summary",
            topic="Technology",
            region="UK",
            source="Reuters",
        )
        insight = TechnologySpecialistAgent().analyze_story(story)
        self.assertEqual(insight.impact_type, "opportunity")
        self.assertIn("enterprise", insight.why_this_matters.lower())

    def test_security_agent_returns_risk_view(self) -> None:
        story = StoryStub(
            story_id="2",
            headline="Ransomware pressure rises",
            summary="Summary",
            topic="Security",
            region="UK",
            source="The Record",
        )
        insight = SecuritySpecialistAgent().analyze_story(story)
        self.assertEqual(insight.impact_type, "risk")
        self.assertIn("threat", insight.why_this_matters.lower())

    def test_geopolitics_agent_returns_strategic_impact_view(self) -> None:
        story = StoryStub(
            story_id="3",
            headline="State policy shifts",
            summary="Summary",
            topic="Geopolitics",
            region="Europe",
            source="Politico Europe",
        )
        insight = GeopoliticsSpecialistAgent().analyze_story(story)
        self.assertEqual(insight.impact_type, "strategic impact")
        self.assertIn("policy", insight.why_this_matters.lower())

    def test_finance_agent_returns_market_impact_view(self) -> None:
        story = StoryStub(
            story_id="4",
            headline="Markets react to issuance",
            summary="Summary",
            topic="Finance",
            region="Global",
            source="Bloomberg",
        )
        insight = FinanceSpecialistAgent().analyze_story(story)
        self.assertEqual(insight.impact_type, "impact")
        self.assertIn("market", insight.why_this_matters.lower())

    def test_registry_returns_expected_specialist(self) -> None:
        specialist = get_specialist_for_topic("Security")
        self.assertEqual(specialist.agent_id, "security-sme")

    def test_batch_analysis_uses_shared_interface(self) -> None:
        specialist = TechnologySpecialistAgent()
        stories = [
            StoryStub(story_id="a", headline="A", summary="Summary", topic="Technology", region="UK", source="Reuters"),
            StoryStub(story_id="b", headline="B", summary="Summary", topic="Technology", region="Europe", source="FT"),
        ]
        insights = specialist.analyze_stories(stories)
        self.assertEqual(len(insights), 2)


if __name__ == "__main__":
    unittest.main()
