from dataclasses import dataclass

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.domain.entities import MarkerTier, PublicationStatus
from app.infrastructure.database.models import EntityRow

# Ordem em que o globo recebe os marcadores: os sempre visíveis primeiro. O agrupamento no globo dá
# prioridade a quem vem antes.
TIER_ORDER = (MarkerTier.PRINCIPAL, MarkerTier.ESPECIAL, MarkerTier.SECUNDARIO)


@dataclass(frozen=True)
class MarkerRecord:
    slug: str
    name: str
    entity_type: str
    marker_tier: str
    longitude: float
    latitude: float
    start_year: int | None
    end_year: int | None


def list_map_markers(session: Session) -> list[MarkerRecord]:
    """Entidades publicadas com localização, por nível e nome."""
    tier_rank = case({tier.value: rank for rank, tier in enumerate(TIER_ORDER)}, value=EntityRow.marker_tier)
    rows = session.execute(
        select(
            EntityRow.slug,
            EntityRow.name,
            EntityRow.entity_type,
            EntityRow.marker_tier,
            func.ST_X(EntityRow.location),
            func.ST_Y(EntityRow.location),
            EntityRow.start_year,
            EntityRow.end_year,
        )
        .where(EntityRow.status == PublicationStatus.PUBLISHED, EntityRow.location.is_not(None))
        .order_by(tier_rank, EntityRow.name, EntityRow.slug)
    ).all()
    return [MarkerRecord(*row) for row in rows]
