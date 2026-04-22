from app.services.specialists.base import BaseSpecialistAgentService, SpecialistInsight, StoryContext


class FinanceSpecialistAgent(BaseSpecialistAgentService):
    agent_id = "finance-sme"
    agent_name = "Finance SME agent"
    domain = "finance"

    def analyze_story(self, story: StoryContext) -> SpecialistInsight:
        why_this_matters = (
            f"This matters because it can affect market pricing, funding conditions, or business confidence across "
            f"{story.region} exposure."
        )
        domain_summary = (
            f"Finance summary: {story.headline} has potential macro, capital-markets, or operating-cost implications "
            "that decision-makers should monitor."
        )
        impact_summary = (
            "The primary impact is on pricing, capital allocation, and whether firms need to adjust guidance, risk "
            "assumptions, or investment timing."
        )
        return SpecialistInsight(
            story_id=story.id,
            domain=self.domain,
            why_this_matters=why_this_matters,
            domain_summary=domain_summary,
            impact_type="impact",
            impact_summary=impact_summary,
        )

