import json

from django.test import Client

from backend.api.api import api
from backend.config.settings import BASE_DIR


def test_health(client: Client) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_exported_schema_is_current() -> None:
    """The tablets' types are generated from this file."""
    exported = json.loads((BASE_DIR / "web" / "openapi.json").read_text())
    current = json.loads(json.dumps(api.get_openapi_schema()))
    assert exported == current, "Run `make api-types` and commit the result"
