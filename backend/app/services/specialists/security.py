from app.services.specialists.base import BaseSpecialistAgentService, SpecialistInsight, StoryContext


class SecuritySpecialistAgent(BaseSpecialistAgentService):
    agent_id = "security-sme"
    agent_name = "Security SME agent"
    domain = "security"

    def analyze_story(self, story: StoryContext) -> SpecialistInsight:
        why_this_matters = (
            f"This matters because it changes the threat or resilience picture for {story.region} organisations, "
            "including defensive posture, incident readiness, or third-party exposure."
        )
        domain_summary = (
            f"Security summary: {story.headline} should be read through the lens of defensive relevance, attack "
            "surface, and operational criticality."
        )
        impact_summary = (
            "The key risk is that repeated exposure to this pattern can turn into a material resilience gap if teams "
            "do not adjust controls, response playbooks, or supplier oversight."
        )
        return SpecialistInsight(
            story_id=story.id,
            domain=self.domain,
            why_this_matters=why_this_matters,
            domain_summary=domain_summary,
            impact_type="risk",
            impact_summary=impact_summary,
        )

