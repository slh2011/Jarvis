from app.services.specialists.base import BaseSpecialistAgentService, SpecialistInsight, StoryContext


class GeopoliticsSpecialistAgent(BaseSpecialistAgentService):
    agent_id = "geopolitics-sme"
    agent_name = "Geopolitics SME agent"
    domain = "geopolitics"

    def analyze_story(self, story: StoryContext) -> SpecialistInsight:
        why_this_matters = (
            f"This matters because it may alter policy direction, state behaviour, or strategic leverage affecting "
            f"{story.region} and adjacent actors."
        )
        domain_summary = (
            f"Geopolitics summary: {story.headline} points to shifts in policy posture, strategic competition, "
            "or state-backed economic positioning."
        )
        impact_summary = (
            "The main strategic impact is whether this changes bargaining power, industrial policy direction, or the "
            "operating environment for allied governments and exposed businesses."
        )
        return SpecialistInsight(
            story_id=story.id,
            domain=self.domain,
            why_this_matters=why_this_matters,
            domain_summary=domain_summary,
            impact_type="strategic impact",
            impact_summary=impact_summary,
        )

