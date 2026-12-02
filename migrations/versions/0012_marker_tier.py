"""Nível do marcador da entidade no globo: principal, secundário ou especial.

Decisão editorial, feita no painel (docs/projects/exploracao-globo do oAtlas). Toda entidade nasce
secundária: aparece no globo só ao aproximar. Principal aparece sempre; especial, sempre e com marca própria.

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-02
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0012"
down_revision: str | Sequence[str] | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE entities
            ADD COLUMN marker_tier VARCHAR(16) NOT NULL DEFAULT 'secundario',
            ADD CONSTRAINT ck_entities_marker_tier CHECK (marker_tier IN ('principal', 'secundario', 'especial'));
    """)


def downgrade() -> None:
    op.execute("ALTER TABLE entities DROP COLUMN marker_tier;")
