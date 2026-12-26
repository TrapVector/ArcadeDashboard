"""Settings, all from environment variables. See .env.example.

There is no admin site or user table yet: M1 task 4 adds them, along with the choice of user model,
which can't easily change once a database has been migrated with it.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from backend.config.env import database_from_url, env_flag, env_list

BASE_DIR = Path(__file__).resolve().parents[2]

DEBUG = env_flag("DJANGO_DEBUG")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    raise ImproperlyConfigured("Set DJANGO_SECRET_KEY")

if "DATABASE_URL" not in os.environ:
    raise ImproperlyConfigured("Set DATABASE_URL")
DATABASES = {"default": database_from_url(os.environ["DATABASE_URL"])}

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

INSTALLED_APPS = ["ninja"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "backend.config.urls"
WSGI_APPLICATION = "backend.config.wsgi.application"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LANGUAGE_CODE = "en-gb"
USE_TZ = True
TIME_ZONE = "Europe/London"

# Cloud Run ends HTTPS in front of the app and says so in this header.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG


# WhiteNoise serves the built tablet app (web/dist) from the site's root.
STATIC_URL = "/static/"
WHITENOISE_ROOT: Path | None = BASE_DIR / "web" / "dist"
WHITENOISE_INDEX_FILE = True
WHITENOISE_USE_FINDERS = False
WHITENOISE_MAX_AGE = 0


def WHITENOISE_IMMUTABLE_FILE_TEST(path: str, url: str) -> bool:  # noqa: N802 - Django setting
    """Vite puts a content hash in every name under /assets/, so those never change."""
    return url.startswith("/assets/")
