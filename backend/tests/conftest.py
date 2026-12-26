"""Every run gets a fresh database on a real Postgres 18, never a mock (CLAUDE.md)."""

from collections.abc import Iterator
from uuid import uuid4

import pytest
from django.conf import settings

from backend.config.env import database_from_url
from backend.testing.postgres import postgres_server


@pytest.fixture(scope="session")
def django_db_modify_db_settings() -> Iterator[None]:
    """pytest-django's hook, called before it creates the test database."""
    with postgres_server() as url:
        database = settings.DATABASES["default"]
        database.update(database_from_url(url))
        database.setdefault("TEST", {})["NAME"] = f"test_arcade_{uuid4().hex[:12]}"
        yield
