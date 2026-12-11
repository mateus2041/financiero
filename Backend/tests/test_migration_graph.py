from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory


def test_alembic_migrations_have_a_single_head_and_safe_merge_order():
    project_root = Path(__file__).resolve().parents[2]
    config = Config(str(project_root / "Backend" / "alembic.ini"))
    script = ScriptDirectory.from_config(config)
    merge = script.get_revision("d3a6f1c890ab")
    final_merge = script.get_revision("a0b7d9e3c241")
    location_table = script.get_revision("c6e4a8f3d209")
    location_seed = script.get_revision("e14b7a3d91c2")

    admin_code_hashing = script.get_revision("c71d8af0423b")

    assert script.get_heads() == ["c71d8af0423b"]
    assert admin_code_hashing.down_revision == "e14b7a3d91c2"
    assert merge.down_revision == (
        "a8c139d27e4f",
        "91d8b15c4a22",
    )
    assert final_merge.down_revision == (
        "f14c0a3b8d72",
        "f19b62d3e740",
    )
    assert location_table.down_revision == "ab9146cde207"
    assert location_seed.down_revision == "c6e4a8f3d209"
