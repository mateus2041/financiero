import hmac

from sqlalchemy.orm import Session

from Backend.models import Administrador
from Backend.security import check_password


def admin_code_is_hashed(stored_code: str) -> bool:
    return stored_code.startswith(("$argon2", "$2a$", "$2b$", "$2y$"))


def verify_admin_code(submitted_code: str, stored_code: str) -> bool:
    if admin_code_is_hashed(stored_code):
        return check_password(submitted_code, stored_code)

    return hmac.compare_digest(
        submitted_code.encode("utf-8"),
        stored_code.strip().encode("utf-8"),
    )


def find_admin_by_code(db: Session, submitted_code: str) -> Administrador | None:
    for administrator in db.query(Administrador).all():
        if verify_admin_code(submitted_code, administrator.codigo_administrador):
            return administrator

    return None
