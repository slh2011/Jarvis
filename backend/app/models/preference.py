import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    preferred_topics: Mapped[str] = mapped_column(Text, default="Technology,Security,Geopolitics,Finance")
    preferred_regions: Mapped[str] = mapped_column(Text, default="UK,Europe,Global")
    preferred_sources: Mapped[str] = mapped_column(Text, default="")
    suppressed_topics: Mapped[str] = mapped_column(Text, default="")
    suppressed_sources: Mapped[str] = mapped_column(Text, default="")
    sort_by: Mapped[str] = mapped_column(String(30), default="relevance")
    sort_order: Mapped[str] = mapped_column(String(10), default="desc")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False), default=datetime.utcnow, onupdate=datetime.utcnow
    )
