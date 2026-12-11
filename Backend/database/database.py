from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

load_dotenv()


def _build_connect_args(database_url: str, ssl_ca: str | None) -> dict[str, object]:
    url = make_url(database_url)
    if ssl_ca:
        if url.get_backend_name() != "mysql":
            raise RuntimeError("DB_SSL_CA solo aplica a conexiones MySQL.")
        return {"ssl": {"ca": ssl_ca, "check_hostname": True}}

    if (
        url.get_backend_name() == "mysql"
        and url.host
        and url.host.endswith(".aivencloud.com")
    ):
        raise RuntimeError(
            "DB_SSL_CA es obligatorio para verificar el certificado TLS de Aiven."
        )

    return {}


DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    DB_HOST = os.getenv("DB_HOST")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_PORT = os.getenv("DB_PORT")
    DB_NAME = os.getenv("DB_NAME")

    if DB_HOST and DB_USER and DB_PASSWORD and DB_PORT and DB_NAME:
        DATABASE_URL = URL.create(
            drivername="mysql+pymysql",
            username=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=int(DB_PORT),
            database=DB_NAME,
        ).render_as_string(hide_password=False)
    else:
        DATABASE_URL = "sqlite:///./billetera.db"

connect_args = _build_connect_args(DATABASE_URL, os.getenv("DB_SSL_CA"))

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    echo=False,
    pool_pre_ping=True,
    pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
    max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10")),
    pool_timeout=int(os.getenv("DB_POOL_TIMEOUT", "30")),
    pool_recycle=int(os.getenv("DB_POOL_RECYCLE", "1800")),
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()