import pytest

from Backend.database.database import _build_connect_args


def test_mysql_connection_uses_ca_and_hostname_verification():
    connect_args = _build_connect_args(
        "mysql+pymysql://app_user:secret@mysql.example.com:3306/billetera",
        "C:/etc/secrets/aiven-ca.pem",
    )

    assert connect_args == {
        "ssl": {
            "ca": "C:/etc/secrets/aiven-ca.pem",
            "check_hostname": True,
        }
    }


def test_aiven_connection_requires_a_ca_certificate():
    with pytest.raises(RuntimeError, match="DB_SSL_CA"):
        _build_connect_args(
            "mysql+pymysql://app_user:secret@mysql-example.aivencloud.com:12345/billetera",
            None,
        )


def test_ssl_ca_is_rejected_for_non_mysql_connections():
    with pytest.raises(RuntimeError, match="solo aplica"):
        _build_connect_args("sqlite:///./billetera.db", "C:/etc/secrets/aiven-ca.pem")
