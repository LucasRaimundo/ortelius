from fastapi.testclient import TestClient
from geoalchemy2 import WKTElement
from sqlalchemy.orm import Session

from app.domain.entities import EntityType, MarkerTier, PublicationStatus
from tests.factories import add_entity


def place(
    session: Session,
    slug: str,
    *,
    tier: MarkerTier = MarkerTier.SECUNDARIO,
    entity_type: EntityType = EntityType.PLACE,
    status: PublicationStatus = PublicationStatus.PUBLISHED,
) -> None:
    published = status == PublicationStatus.PUBLISHED
    entity = add_entity(session, slug, entity_type=entity_type, status=status, with_source=published)
    entity.location = WKTElement("POINT(12.4964 41.9028)", srid=4326)
    entity.marker_tier = tier
    session.flush()


def test_lists_published_entities_with_location_by_tier_then_name(client: TestClient, db_session: Session) -> None:
    place(db_session, "virgilio", entity_type=EntityType.PERSON)
    place(db_session, "roma", tier=MarkerTier.PRINCIPAL)
    place(db_session, "augusto", entity_type=EntityType.PERSON)
    place(db_session, "batalha-de-alesia", tier=MarkerTier.PRINCIPAL, entity_type=EntityType.EVENT)
    place(db_session, "eneida-ilustrada", tier=MarkerTier.ESPECIAL, entity_type=EntityType.WORK)

    response = client.get("/v1/map/markers")

    assert response.status_code == 200
    assert [(m["slug"], m["marker_tier"]) for m in response.json()] == [
        ("batalha-de-alesia", "principal"),
        ("roma", "principal"),
        ("eneida-ilustrada", "especial"),
        ("augusto", "secundario"),
        ("virgilio", "secundario"),
    ]


def test_marker_carries_what_the_globe_needs(client: TestClient, db_session: Session) -> None:
    place(db_session, "roma", tier=MarkerTier.PRINCIPAL)
    roma = add_entity(db_session, "roma-antiga")
    roma.location = WKTElement("POINT(12.5 41.9)", srid=4326)
    roma.start_year = -752
    db_session.flush()

    marker = next(m for m in client.get("/v1/map/markers").json() if m["slug"] == "roma-antiga")

    assert marker == {
        "slug": "roma-antiga",
        "name": "Roma Antiga",
        "entity_type": "place",
        "marker_tier": "secundario",
        "coordinates": [12.5, 41.9],
        "start_year": -752,
        "end_year": None,
    }


def test_leaves_out_unpublished_entities_and_those_without_location(client: TestClient, db_session: Session) -> None:
    place(db_session, "roma")
    place(db_session, "rascunho", status=PublicationStatus.DRAFT)
    place(db_session, "arquivada", status=PublicationStatus.ARCHIVED)
    add_entity(db_session, "eneida", entity_type=EntityType.WORK)

    assert [m["slug"] for m in client.get("/v1/map/markers").json()] == ["roma"]


def test_empty_atlas_has_an_empty_list_that_caches_for_a_minute(client: TestClient) -> None:
    response = client.get("/v1/map/markers")

    assert response.json() == []
    assert response.headers["cache-control"] == "public, max-age=60"


def test_database_unavailable_returns_503(client_without_database: TestClient) -> None:
    assert client_without_database.get("/v1/map/markers").status_code == 503
