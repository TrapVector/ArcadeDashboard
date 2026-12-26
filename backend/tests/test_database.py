import pytest
from django.db import connection

from backend.testing.postgres import POSTGRES_MAJOR


@pytest.mark.django_db
def test_server_is_postgres_18() -> None:
    assert POSTGRES_MAJOR == 18
    major = connection.cursor().connection.info.server_version // 10000
    assert major == POSTGRES_MAJOR, f"Tests need Postgres {POSTGRES_MAJOR}, this server is {major}"
