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
from Backend.security import check_password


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
    assert administrador.codigo_administrador != "CODIGO-NUEVO"
    assert check_password("CODIGO-NUEVO", administrador.codigo_administrador)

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

    verified = TestClient(main.app).post(
        "/verificar-login",
        json={"challenge_id": response.json()["challenge_id"], "codigo": "1234"},
    )
    assert verified.status_code == 200
    assert verified.json()["token"]

    client = TestClient(main.app)
    access_headers = {
        "Authorization": f"Bearer {verified.json()['token']}",
    }
    permitted = client.get(
        "/administradores/estadisticas",
        headers=access_headers,
    )
    assert permitted.status_code == 200

    regular_user = Usuario(
        nombre="Usuario Normal",
        email="usuario@example.com",
        documento="2222222222",
        password="hash",
        rol="usuario",
    )
    db.add(regular_user)
    db.commit()
    denied = client.get(
        "/administradores/estadisticas",
        headers={
            "Authorization": f"Bearer {main.generate_token(regular_user.id_usuario)}",
        },
    )
    assert denied.status_code == 403


def test_admin_login_rejects_invalid_code_and_unknown_document(db, monkeypatch):
    usuario = Usuario(
        nombre="Admin Inicial",
        email="admin@example.com",
        documento="1234567890",
        password="hash",
        rol="usuario",
    )
    db.add(usuario)
    db.commit()
    provision_admin(db, usuario.documento, "CODIGO-VALIDO")
    monkeypatch.setitem(main.app.dependency_overrides, main.get_db, lambda: db)
    monkeypatch.setattr(main, "enviar_correo", lambda *_: True)
    client = TestClient(main.app)

    codigo_incorrecto = client.post(
        "/administrador-login",
        json={
            "documento": usuario.documento,
            "codigo_administrador": "CODIGO-INCORRECTO",
        },
    )
    documento_inexistente = client.post(
        "/administrador-login",
        json={
            "documento": "9999999999",
            "codigo_administrador": "CODIGO-VALIDO",
        },
    )

    assert codigo_incorrecto.status_code == 401
    assert codigo_incorrecto.json()["detail"] == "Código de administrador inválido"
    assert documento_inexistente.status_code == 401
    assert documento_inexistente.json()["detail"] == (
        "El documento no corresponde al administrador"
    )


def test_legacy_admin_code_is_verified_and_rehashed_after_login(db, monkeypatch):
    usuario = Usuario(
        nombre="Admin Existente",
        email="admin@example.com",
        documento="1234567890",
        password="hash",
        rol="administrador",
    )
    db.add(usuario)
    db.commit()
    administrador = Administrador(
        id_usuario=usuario.id_usuario,
        codigo_administrador="CODIGO-LEGACY",
    )
    db.add(administrador)
    db.commit()

    monkeypatch.setitem(main.app.dependency_overrides, main.get_db, lambda: db)
    monkeypatch.setattr(main, "enviar_correo", lambda *_: True)
    response = TestClient(main.app).post(
        "/administrador-login",
        json={
            "documento": usuario.documento,
            "codigo_administrador": "CODIGO-LEGACY",
        },
    )

    db.refresh(administrador)
    assert response.status_code == 200
    assert administrador.codigo_administrador != "CODIGO-LEGACY"
    assert check_password("CODIGO-LEGACY", administrador.codigo_administrador)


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
    administrador = (
        db.query(Administrador)
        .filter(Administrador.id_usuario == usuario.id_usuario)
        .one()
    )
    assert check_password("CODIGO-NUEVO", administrador.codigo_administrador)

    monkeypatch.delenv("ADMIN_BOOTSTRAP_DOCUMENTO")
    monkeypatch.delenv("ADMIN_BOOTSTRAP_CODE")
    assert provision_configured_admin() is False


def test_configured_bootstrap_requires_both_values(monkeypatch):
    monkeypatch.setenv("ADMIN_BOOTSTRAP_DOCUMENTO", "1234567890")
    monkeypatch.delenv("ADMIN_BOOTSTRAP_CODE", raising=False)

    with pytest.raises(AdminProvisioningError, match="deben configurarse juntos"):
        provision_configured_admin()
