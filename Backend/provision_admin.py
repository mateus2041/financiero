import hmac
import os
from getpass import getpass

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from Backend.admin_auth import find_admin_by_code
from Backend.database.database import SessionLocal
from Backend.models import Administrador, Usuario
from Backend.security import hash_password


class AdminProvisioningError(ValueError):
    pass


def provision_configured_admin() -> bool:
    documento = os.getenv("ADMIN_BOOTSTRAP_DOCUMENTO")
    codigo = os.getenv("ADMIN_BOOTSTRAP_CODE")
    if not documento and not codigo:
        return False
    if not documento or not codigo:
        raise AdminProvisioningError(
            "ADMIN_BOOTSTRAP_DOCUMENTO y ADMIN_BOOTSTRAP_CODE deben configurarse juntos."
        )

    with SessionLocal() as db:
        provision_admin(db, documento, codigo)
    return True


def provision_admin(db: Session, documento: str, codigo: str) -> None:
    documento = documento.strip()
    codigo = codigo.strip()
    if not documento or len(documento) > 50:
        raise AdminProvisioningError("El documento debe tener entre 1 y 50 caracteres.")
    if not codigo or len(codigo) > 30:
        raise AdminProvisioningError("El código debe tener entre 1 y 30 caracteres.")

    usuario = (
        db.query(Usuario)
        .filter(Usuario.documento == documento)
        .one_or_none()
    )
    if usuario is None:
        raise AdminProvisioningError(
            "No existe un usuario registrado con ese documento."
        )
    if not usuario.email or not usuario.email.strip():
        raise AdminProvisioningError(
            "El usuario debe tener un correo registrado para recibir el código de acceso."
        )

    propietario_codigo = find_admin_by_code(db, codigo)
    if (
        propietario_codigo is not None
        and propietario_codigo.id_usuario != usuario.id_usuario
    ):
        raise AdminProvisioningError(
            "Ese código ya está asignado a otro registro administrativo."
        )

    administrador = (
        db.query(Administrador)
        .filter(Administrador.id_usuario == usuario.id_usuario)
        .one_or_none()
    )
    if administrador is None:
        db.add(
            Administrador(
                id_usuario=usuario.id_usuario,
                codigo_administrador=hash_password(codigo),
            )
        )
    else:
        administrador.codigo_administrador = hash_password(codigo)

    usuario.rol = "administrador"
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AdminProvisioningError(
            "No se pudo guardar el administrador por un conflicto de integridad."
        ) from None


def main() -> None:
    print("Configuración puntual de acceso administrativo.")
    documento = input("Documento del usuario ya registrado: ").strip()
    codigo = getpass("Nuevo código de administrador (no se mostrará): ").strip()
    confirmacion = getpass("Confirma el código: ").strip()

    if not codigo or not hmac.compare_digest(codigo, confirmacion):
        raise SystemExit("Los códigos están vacíos o no coinciden; no se guardó nada.")

    print(
        "Se vinculará el usuario existente y su rol cambiará a administrador."
    )
    if input("Escribe CREAR_ADMINISTRADOR para confirmar: ").strip() != (
        "CREAR_ADMINISTRADOR"
    ):
        raise SystemExit("Operación cancelada; no se guardó nada.")

    try:
        with SessionLocal() as db:
            provision_admin(db, documento, codigo)
    except AdminProvisioningError as error:
        raise SystemExit(str(error)) from error

    print("Administrador configurado correctamente. El código no se imprimió.")


if __name__ == "__main__":
    main()
