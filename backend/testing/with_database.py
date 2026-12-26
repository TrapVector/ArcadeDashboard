"""Run a command against a fresh, migrated database: `python -m backend.testing.with_database CMD`.

Used by `make dev` and `make e2e`.
"""

import os
import signal
import subprocess
import sys
from types import FrameType

from backend.testing.postgres import fresh_database


def _stop(signum: int, frame: FrameType | None) -> None:
    raise SystemExit(128 + signum)


def main(command: list[str]) -> int:
    # Playwright stops the server with a signal; exit through the `with`, so Postgres stops too.
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    with fresh_database() as url:
        env = {**os.environ, "DATABASE_URL": url}
        env.setdefault("DJANGO_SECRET_KEY", "local-only")
        env.setdefault("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost")
        subprocess.run([sys.executable, "manage.py", "migrate"], env=env, check=True)
        process = subprocess.Popen(command, env=env)  # noqa: S603 - the caller's own command
        try:
            return process.wait()
        finally:
            process.terminate()
            process.wait()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
