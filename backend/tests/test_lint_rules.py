"""The architecture rules that ruff enforces, checked by linting code that breaks them."""

import subprocess
import sys

import pytest

from backend.config.settings import BASE_DIR


def banned(code: str, filename: str) -> bool:
    command = [sys.executable, "-m", "ruff", "check", "--select", "TID251", "--no-cache"]
    result = subprocess.run(
        [*command, "--stdin-filename", filename, "-"],
        input=code,
        text=True,
        capture_output=True,
        cwd=BASE_DIR,
        check=False,
    )
    assert result.returncode in {0, 1}, result.stderr
    return "TID251" in result.stdout


@pytest.mark.parametrize(
    "code",
    [
        "import django\n",
        "from django.db import models\n",
        "import ninja\n",
        "import psycopg\n",
        "import socket\n",
        "from urllib.request import urlopen\n",
        "import time\n",
        "from datetime import datetime\nx = datetime.now()\n",
        "from datetime import date\nx = date.today()\n",
        "from backend.services import anything\n",
        "from backend.adapters import anything\n",
    ],
)
def test_core_cannot_import(code: str) -> None:
    assert banned(code, "backend/core/example.py")


def test_core_can_import_pure_python() -> None:
    assert not banned("from datetime import datetime\nimport json\n", "backend/core/example.py")


def test_only_the_clock_reads_the_time() -> None:
    code = "from django.utils import timezone\nx = timezone.now()\n"
    assert banned(code, "backend/services/example.py")
