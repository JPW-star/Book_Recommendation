"""Settings for pytest (DJANGO_SETTINGS_MODULE=config.settings.test).

Isolated from Back/.env: external keys are blanked so tests never hit real services.
"""

from .base import *  # noqa: F403
from .base import BASE_DIR, REST_FRAMEWORK

DEBUG = False
SECRET_KEY = "test-secret-key-not-for-production-use-0123456789"
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    "DEFAULT_THROTTLE_RATES": {
        "anon": "10000/min",
        "user": "10000/min",
        "login": "10000/min",
        "login_failure": "10000/min",
        "register": "10000/min",
        "ai": "10000/min",
    },
}

CORS_ALLOWED_ORIGINS = ["http://localhost:5173"]

# never talk to real external services from tests
GOOGLE_CLIENT_ID = "test-google-client-id.apps.googleusercontent.com"
AI_OPENAI_API_KEY = ""
AI_OPENAI_BASE_URL = ""
AI_VECTOR_DIR = BASE_DIR / ".pytest_vector_storage"
ALADIN_TTB_KEY = ""

API_DOCS_ENABLED = False

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"null": {"class": "logging.NullHandler"}},
    "root": {"handlers": ["null"], "level": "WARNING"},
}
