"""Nível do marcador no globo (migration 0012)."""

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.entities import MarkerTier
from tests.factories import add_entity


def test_every_entity_starts_as_secondary(db_session: Session) -> None:
    entity = add_entity(db_session, "roma")
    db_session.refresh(entity)

    assert entity.marker_tier == MarkerTier.SECUNDARIO


@pytest.mark.parametrize("tier", list(MarkerTier))
def test_accepts_each_tier(db_session: Session, tier: MarkerTier) -> None:
    entity = add_entity(db_session, "roma")

    entity.marker_tier = tier
    db_session.flush()


def test_rejects_an_unknown_tier(db_session: Session) -> None:
    entity = add_entity(db_session, "roma")

    entity.marker_tier = "destaque"
    with pytest.raises(IntegrityError, match="ck_entities_marker_tier"):
        db_session.flush()
