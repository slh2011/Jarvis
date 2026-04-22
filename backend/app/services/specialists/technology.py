from app.services.specialists.base import BaseSpecialistAgentService, SpecialistInsight, StoryContext


class TechnologySpecialistAgent(BaseSpecialistAgentService):
    agent_id = "tech-sme"
    agent_name = "Tech SME agent"
    domain = "technology"

    def analyze_story(self, story: StoryContext) -> SpecialistInsight:
        why_this_matters = (
            f"This matters because it may shape enterprise technology adoption across {story.region}, "
            "especially where platform choice, AI deployment, or vendor concentration is involved."
        )
        domain_summary = (
            f"Technology summary: {story.headline} signals likely implications for enterprise platforms, "
            "regulatory readiness, and product strategy."
        )
        impact_summary = (
            "Watch for platform leverage, compliance drag, and whether this creates a near-term implementation "
            "advantage for firms that move early."
        )
        return SpecialistInsight(
            story_id=story.id,
            domain=self.domain,
            why_this_matters=why_this_matters,
            domain_summary=domain_summary,
            impact_type="opportunity",
            impact_summary=impact_summary,
        )

