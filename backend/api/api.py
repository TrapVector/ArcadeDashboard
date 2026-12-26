"""The JSON API. Its OpenAPI schema generates the tablets' types: run `make api-types`."""

from typing import Literal

from django.http import HttpRequest
from ninja import NinjaAPI, Schema

# No docs pages: the schema is exported to web/openapi.json instead of being served.
api = NinjaAPI(title="ArcadeDashboard", version="1", docs_url=None, openapi_url=None)


class Health(Schema):
    status: Literal["ok"]


@api.get("/health", response=Health, operation_id="health")
def health(request: HttpRequest) -> Health:
    """The service is up. Doesn't touch the database, so checking it never wakes Neon."""
    return Health(status="ok")
