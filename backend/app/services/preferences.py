from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.preference import UserPreference
from app.schemas.preferences import PreferencesResponse, PreferencesUpdate


def _split_csv(value: str) -> list[str]:
    return [item for item in value.split(",") if item]


def _join_csv(value: list[str]) -> str:
    return ",".join(value)


class PreferenceService:
    def get_preferences(self, db: Session) -> PreferencesResponse:
        preference = db.scalar(select(UserPreference).limit(1))
        if preference is None:
            preference = UserPreference()
            db.add(preference)
            db.commit()
            db.refresh(preference)
        return self._to_response(preference)

    def update_preferences(self, db: Session, payload: PreferencesUpdate) -> PreferencesResponse:
        preference = db.scalar(select(UserPreference).limit(1))
        if preference is None:
            preference = UserPreference()
            db.add(preference)

        preference.preferred_topics = _join_csv(payload.preferred_topics)
        preference.preferred_regions = _join_csv(payload.preferred_regions)
        preference.preferred_sources = _join_csv(payload.preferred_sources)
        preference.suppressed_topics = _join_csv(payload.suppressed_topics)
        preference.suppressed_sources = _join_csv(payload.suppressed_sources)
        preference.sort_by = payload.sort_by
        preference.sort_order = payload.sort_order
        db.commit()
        db.refresh(preference)
        return self._to_response(preference)

    def replace_inferred_preferences(
        self,
        db: Session,
        *,
        preferred_topics: list[str],
        preferred_regions: list[str],
        preferred_sources: list[str],
        suppressed_topics: list[str],
        suppressed_sources: list[str],
    ) -> PreferencesResponse:
        preference = db.scalar(select(UserPreference).limit(1))
        if preference is None:
            preference = UserPreference()
            db.add(preference)

        preference.preferred_topics = _join_csv(preferred_topics)
        preference.preferred_regions = _join_csv(preferred_regions)
        preference.preferred_sources = _join_csv(preferred_sources)
        preference.suppressed_topics = _join_csv(suppressed_topics)
        preference.suppressed_sources = _join_csv(suppressed_sources)
        db.commit()
        db.refresh(preference)
        return self._to_response(preference)

    def _to_response(self, preference: UserPreference) -> PreferencesResponse:
        return PreferencesResponse(
            id=preference.id,
            preferred_topics=_split_csv(preference.preferred_topics),
            preferred_regions=_split_csv(preference.preferred_regions),
            preferred_sources=_split_csv(preference.preferred_sources),
            suppressed_topics=_split_csv(preference.suppressed_topics),
            suppressed_sources=_split_csv(preference.suppressed_sources),
            sort_by=preference.sort_by,
            sort_order=preference.sort_order,
            updated_at=preference.updated_at,
        )
