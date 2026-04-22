import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Story(Base):
    __tablename__ = "stories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    headline: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(120), nullable=False)
    source_provider: Mapped[str] = mapped_column(String(80), default="mock")
    source_type: Mapped[str] = mapped_column(String(40), default="mock")
    source_domain: Mapped[str] = mapped_column(String(255), default="")
    source_display_name: Mapped[str] = mapped_column(String(120), default="")
    provider_story_id: Mapped[str] = mapped_column(String(255), default="", index=True)
    publication_time: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    topic: Mapped[str] = mapped_column(String(50), nullable=False)
    region: Mapped[str] = mapped_column(String(20), nullable=False)
    section: Mapped[str] = mapped_column(String(50), nullable=False)
    link: Mapped[str] = mapped_column(String(500), nullable=False)
    credibility_score: Mapped[float] = mapped_column(Float, default=0.0)
    importance_score: Mapped[float] = mapped_column(Float, default=0.0)
    novelty_score: Mapped[float] = mapped_column(Float, default=0.0)
    supervisor_reason: Mapped[str] = mapped_column(Text, nullable=False)
    specialist_agent: Mapped[str] = mapped_column(String(50), nullable=False)
    cluster_key: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
