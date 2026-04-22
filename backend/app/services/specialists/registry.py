from app.services.specialists.base import SpecialistAgentService
from app.services.specialists.finance import FinanceSpecialistAgent
from app.services.specialists.geopolitics import GeopoliticsSpecialistAgent
from app.services.specialists.security import SecuritySpecialistAgent
from app.services.specialists.technology import TechnologySpecialistAgent


SPECIALIST_SERVICES: dict[str, SpecialistAgentService] = {
    "Technology": TechnologySpecialistAgent(),
    "Security": SecuritySpecialistAgent(),
    "Geopolitics": GeopoliticsSpecialistAgent(),
    "Finance": FinanceSpecialistAgent(),
}


def get_specialist_for_topic(topic: str) -> SpecialistAgentService:
    return SPECIALIST_SERVICES.get(topic, TechnologySpecialistAgent())
