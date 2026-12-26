import pytest

from backend.config.env import database_from_url, env_flag, env_list


def test_database_url() -> None:
    database = database_from_url("postgres://app:p%40ss@db.example:5433/arcade?sslmode=require")
    assert database["NAME"] == "arcade"
    assert database["USER"] == "app"
    assert database["PASSWORD"] == "p@ss"  # noqa: S105 - made up
    assert (database["HOST"], database["PORT"]) == ("db.example", "5433")
    assert database["OPTIONS"] == {"sslmode": "require"}


def test_database_url_with_a_socket_folder() -> None:
    database = database_from_url("postgres://postgres@/arcade?host=%2Ftmp%2Fpg")
    assert database["HOST"] == "/tmp/pg"  # noqa: S108 - a made-up path
    assert database["OPTIONS"] == {}


@pytest.mark.parametrize("url", ["mysql://host/arcade", "postgres://host/", ""])
def test_bad_database_urls_are_refused(url: str) -> None:
    with pytest.raises(ValueError, match="DATABASE_URL"):
        database_from_url(url)


def test_flags_and_lists(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXAMPLE", "1")
    assert env_flag("EXAMPLE")
    monkeypatch.setenv("EXAMPLE", " a.example, ,b.example ")
    assert not env_flag("EXAMPLE")
    assert env_list("EXAMPLE") == ["a.example", "b.example"]
