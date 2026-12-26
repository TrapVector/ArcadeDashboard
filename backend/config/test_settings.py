"""Settings for tests and type checking: the real ones, with stand-in environment values.

The database here is never connected to. backend/tests/conftest.py points tests at a real one.
"""

import os

os.environ["DJANGO_DEBUG"] = "0"
os.environ["DJANGO_SECRET_KEY"] = "for-tests-only"  # noqa: S105 - not a secret
os.environ["DJANGO_ALLOWED_HOSTS"] = "testserver"
os.environ["DATABASE_URL"] = "postgres://unused.invalid/unused"

from backend.config.settings import *  # noqa: F403

# Tests don't need a built tablet app. The ones about serving it make their own.
WHITENOISE_ROOT = None
