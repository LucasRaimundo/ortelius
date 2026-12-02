from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.domain.entities import EntityType, MarkerTier
from app.infrastructure.database.engine import get_session
from app.repositories.map import list_map_markers
from app.schemas.errors import ErrorResponse
from app.schemas.map import MapMarker

router = APIRouter(prefix="/map", tags=["map"])

# Alinhado ao cache das páginas no oAtlas (60 s): uma entidade publicada aparece no globo em até um minuto.
CACHE_CONTROL = "public, max-age=60"


@router.get(
    "/markers",
    summary="Marcadores do globo",
    description="Entidades publicadas com localização, ordenadas por nível (principal, especial, secundário) e nome.",
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": ErrorResponse}},
)
def get_map_markers(response: Response, session: Annotated[Session, Depends(get_session)]) -> list[MapMarker]:
    response.headers["Cache-Control"] = CACHE_CONTROL
    return [
        MapMarker(
            slug=record.slug,
            name=record.name,
            entity_type=EntityType(record.entity_type),
            marker_tier=MarkerTier(record.marker_tier),
            coordinates=(record.longitude, record.latitude),
            start_year=record.start_year,
            end_year=record.end_year,
        )
        for record in list_map_markers(session)
    ]
