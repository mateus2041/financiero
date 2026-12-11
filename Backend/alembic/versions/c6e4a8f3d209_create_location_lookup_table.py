"""Create the location lookup table used by the API."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "c6e4a8f3d209"
down_revision = "ab9146cde207"
branch_labels = None
depends_on = None


TABLE_NAME = "ubicacionesPorCiudad"


def upgrade():
    if TABLE_NAME in inspect(op.get_bind()).get_table_names():
        return

    op.create_table(
        TABLE_NAME,
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("ciudad", sa.String(length=100), nullable=False),
        sa.Column("localidad", sa.String(length=100), nullable=False),
        sa.Column("barrios", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "ciudad",
            "localidad",
            name="uq_ciudad_localidad",
        ),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_unicode_ci",
    )


def downgrade():
    raise RuntimeError(
        "Esta migración conserva los datos de ubicación y no se puede revertir "
        "automáticamente."
    )
