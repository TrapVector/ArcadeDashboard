"""The Django service serves the built tablet app."""

from pathlib import Path

import pytest
from django.http import FileResponse
from django.test import Client
from pytest_django.fixtures import Settings

# Closing a response ends the request, and Django then looks at its database connections.
pytestmark = pytest.mark.django_db


@pytest.fixture
def built_app(tmp_path: Path, settings: Settings) -> None:
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<title>Tablet app</title>")
    (tmp_path / "assets" / "index-abc123.js").write_text("// app")
    settings.WHITENOISE_ROOT = tmp_path


@pytest.mark.usefixtures("built_app")
def test_root_serves_the_app_and_is_always_rechecked() -> None:
    response = Client().get("/")
    assert isinstance(response, FileResponse)
    assert b"Tablet app" in response.getvalue()
    assert "max-age=0" in response["Cache-Control"]
    response.close()


@pytest.mark.usefixtures("built_app")
def test_hashed_assets_are_cached_for_good() -> None:
    response = Client().get("/assets/index-abc123.js")
    assert "immutable" in response["Cache-Control"]
    response.close()


@pytest.mark.usefixtures("built_app")
def test_unknown_pages_are_not_found() -> None:
    assert Client().get("/nothing-here").status_code == 404
