from pydantic import BaseModel, Field

from app.domain.entities import EntityType, MarkerTier


class MapMarker(BaseModel):
    slug: str
    name: str
    entity_type: EntityType
    marker_tier: MarkerTier = Field(
        description="`principal`: sempre visível; `secundario`: aparece ao aproximar; `especial`: sempre visível, "
        "com marca própria."
    )
    coordinates: tuple[float, float] = Field(description="[longitude, latitude] em WGS 84 (EPSG:4326).")
    start_year: int | None = Field(description="Ano astronômico (1 a.C. = 0).")
    end_year: int | None = Field(description="Ano astronômico (1 a.C. = 0).")
