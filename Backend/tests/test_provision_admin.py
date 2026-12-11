import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from Backend import main
from Backend.database.database import Base
from Backend.models import Administrador, Usuario
from Backend.provision_admin import (
    AdminProvisioningError,
    provision_admin,
    provision_configured_admin,
)


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def test_provisioned_admin_can_start_login(db, monkeypatch):
    usuario = Usuario(
        nombre="Admin Inicial",
        email="admin@example.com",
        documento="1234567890",
        password="hash",
        rol="usuario",
    )
    db.add(usuario)
    db.commit()

    provision_admin(db, " 1234567890 ", "  CODIGO-NUEVO  ")

    db.refresh(usuario)
    administrador = (
        db.query(Administrador)
        .filter(Administrador.id_usuario == usuario.id_usuario)
        .one()
    )
    assert usuario.rol == "administrador"
    assert administrador.codigo_administrador == "CODIGO-NUEVO"

    monkeypatch.setitem(main.app.dependency_overrides, main.get_db, lambda: db)
    monkeypatch.setattr(main, "enviar_correo", lambda *_: True)
    monkeypatch.setattr(main, "generar_codigo_verificacion", lambda: "1234")
    response = TestClient(main.app).post(
        "/administrador-login",
        json={
            "documento": "1234567890",
            "codigo_administrador": "CODIGO-NUEVO",
        },
    )

    assert response.status_code == 200
    assert response.json()["usuario"]["rol"] == "administrador"
    assert response.json()["challenge_id"]


def test_provision_admin_rejects_code_owned_by_another_user_without_changes(db):
    propietario = Usuario(
        nombre="Admin Existente",
        email="existente@example.com",
        documento="1111111111",
        password="hash",
        rol="administrador",
    )
    usuario = Usuario(
        nombre="Usuario",
        email="usuario@example.com",
        documento="2222222222",
        password="hash",
        rol="usuario",
    )
    db.add_all([propietario, usuario])
    db.commit()
    db.add(
        Administrador(
            id_usuario=propietario.id_usuario,
            codigo_administrador="CODIGO-EN-USO",
        )
    )
    db.commit()

    with pytest.raises(AdminProvisioningError, match="ya está asignado"):
        provision_admin(db, usuario.documento, "CODIGO-EN-USO")

    db.refresh(usuario)
    assert usuario.rol == "usuario"
    assert (
        db.query(Administrador)
        .filter(Administrador.id_usuario == usuario.id_usuario)
        .count()
        == 0
    )


def test_provision_admin_requires_existing_user(db):
    with pytest.raises(AdminProvisioningError, match="No existe un usuario"):
        provision_admin(db, "9999999999", "CODIGO-NUEVO")


def test_configured_bootstrap_provisions_admin_and_can_be_disabled(
    db,
    monkeypatch,
):
    usuario = Usuario(
        nombre="Admin Inicial",
        email="admin@example.com",
        documento="1234567890",
        password="hash",
        rol="usuario",
    )
    db.add(usuario)
    db.commit()
    session_factory = sessionmaker(bind=db.get_bind())

    monkeypatch.setattr(
        "Backend.provision_admin.SessionLocal",
        session_factory,
    )
    monkeypatch.setenv("ADMIN_BOOTSTRAP_DOCUMENTO", "1234567890")
    monkeypatch.setenv("ADMIN_BOOTSTRAP_CODE", "CODIGO-NUEVO")

    assert provision_configured_admin() is True
    db.refresh(usuario)
    assert usuario.rol == "administrador"
    assert (
        db.query(Administrador)
        .filter(Administrador.id_usuario == usuario.id_usuario)
        .one()
        .codigo_administrador
        == "CODIGO-NUEVO"
    )

    monkeypatch.delenv("ADMIN_BOOTSTRAP_DOCUMENTO")
    monkeypatch.delenv("ADMIN_BOOTSTRAP_CODE")
    assert provision_configured_admin() is False


def test_configured_bootstrap_requires_both_values(monkeypatch):
    monkeypatch.setenv("ADMIN_BOOTSTRAP_DOCUMENTO", "1234567890")
    monkeypatch.delenv("ADMIN_BOOTSTRAP_CODE", raising=False)

    with pytest.raises(AdminProvisioningError, match="deben configurarse juntos"):
        provision_configured_admin()
