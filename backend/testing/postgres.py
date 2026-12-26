"""A throwaway Postgres 18 for tests, end-to-end runs and `make dev`. Never used in production.

Uses the server in TEST_DATABASE_URL if set (GitHub Actions does this). Otherwise starts a private
one in a temporary folder, listening on a Unix socket only, and removes it afterwards.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit
from uuid import uuid4

import psycopg
from psycopg import sql

POSTGRES_MAJOR = 18
DEFAULT_BIN = Path(f"/usr/lib/postgresql/{POSTGRES_MAJOR}/bin")


@contextmanager
def postgres_server() -> Iterator[str]:
    """The URL of a running server's `postgres` database."""
    url = os.environ.get("TEST_DATABASE_URL")
    if url:
        yield url
        return

    bin_dir = Path(os.environ.get("POSTGRES_BIN", DEFAULT_BIN))
    if not (bin_dir / "initdb").exists():
        raise RuntimeError(
            f"No Postgres {POSTGRES_MAJOR} in {bin_dir}. Run scripts/cloud-setup.sh, or set "
            "POSTGRES_BIN or TEST_DATABASE_URL."
        )
    # Postgres refuses to run as root, which is what cloud sessions run as.
    as_postgres = ["runuser", "-u", "postgres", "--"] if os.geteuid() == 0 else []
    # A short path: Unix socket paths have a limit of about 100 characters.
    root = Path(tempfile.mkdtemp(prefix="arcade-pg-", dir="/tmp"))
    data = root / "data"
    pg_ctl = [*as_postgres, str(bin_dir / "pg_ctl"), "-D", str(data), "-w"]
    try:
        if as_postgres:
            shutil.chown(root, "postgres")
        initdb = [*as_postgres, str(bin_dir / "initdb"), "-D", str(data), "-U", "postgres"]
        _run([*initdb, "--auth=trust", "--encoding=UTF8", "--locale=C.UTF-8", "--no-sync"])
        options = f"-k {root} -c listen_addresses= -c fsync=off"
        _run([*pg_ctl, "-l", str(root / "server.log"), "-o", options, "start"])
        try:
            yield f"postgres://postgres@/postgres?host={quote(str(root), safe='')}"
        finally:
            _run([*pg_ctl, "-m", "immediate", "stop"])
    finally:
        shutil.rmtree(root, ignore_errors=True)


@contextmanager
def fresh_database() -> Iterator[str]:
    """The URL of a new, empty database, dropped afterwards."""
    with postgres_server() as server_url:
        name = f"arcade_{uuid4().hex[:12]}"
        with psycopg.connect(server_url, autocommit=True) as connection:
            connection.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        try:
            yield urlunsplit(urlsplit(server_url)._replace(path=f"/{name}"))
        finally:
            with psycopg.connect(server_url, autocommit=True) as connection:
                drop = sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(name))
                connection.execute(drop)


def _run(command: Sequence[str]) -> None:
    # Output goes to a file, not a pipe: the server inherits it, and would hold a pipe open.
    with tempfile.TemporaryFile("w+") as output:
        result = subprocess.run(  # noqa: S603 - fixed commands
            command, cwd="/", stdout=output, stderr=subprocess.STDOUT, check=False
        )
        if result.returncode != 0:
            output.seek(0)
            sys.stderr.write(output.read())
            result.check_returncode()
