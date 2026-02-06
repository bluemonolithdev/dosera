"""Development settings."""

from decouple import config

from .base import *  # noqa: F401,F403

DEBUG = True
ALLOWED_HOSTS = ["*"]

# Use PostgreSQL if DB_HOST is set (Docker), otherwise SQLite for local dev
DB_HOST = config("DB_HOST", default="")
if DB_HOST:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": config("DB_NAME", default="dosera"),
            "USER": config("DB_USER", default="dosera"),
            "PASSWORD": config("DB_PASSWORD", default="dosera_dev_pass"),
            "HOST": DB_HOST,
            "PORT": config("DB_PORT", default="5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# CORS: allow all in dev
CORS_ALLOW_ALL_ORIGINS = True

# Add browsable API renderer in dev
REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = (  # noqa: F405
    "rest_framework.renderers.JSONRenderer",
    "rest_framework.renderers.BrowsableAPIRenderer",
)

# Disable throttling in dev
REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = []  # noqa: F405

# Console email in dev
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Celery eager mode when no broker
CELERY_BROKER_URL_SETTING = config("CELERY_BROKER_URL", default="")
if not CELERY_BROKER_URL_SETTING:
    CELERY_TASK_ALWAYS_EAGER = True
    CELERY_TASK_EAGER_PROPAGATES = True

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}
