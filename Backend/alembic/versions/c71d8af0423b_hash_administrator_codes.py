"""Expand administrator code storage for password hashes."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c71d8af0423b"
down_revision: Union[str, None] = "e14b7a3d91c2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("administradores") as batch_op:
        batch_op.alter_column(
            "codigo_administrador",
            existing_type=sa.String(length=30),
            type_=sa.String(length=255),
            existing_nullable=False,
        )


def downgrade() -> None:
    has_long_code = op.get_bind().execute(
        sa.text(
            "SELECT 1 FROM administradores "
            "WHERE LENGTH(codigo_administrador) > 30 LIMIT 1"
        )
    ).first()
    if has_long_code:
        raise RuntimeError(
            "Cannot shrink administrator code storage while hashed codes exist."
        )

    with op.batch_alter_table("administradores") as batch_op:
        batch_op.alter_column(
            "codigo_administrador",
            existing_type=sa.String(length=255),
            type_=sa.String(length=30),
            existing_nullable=False,
        )
