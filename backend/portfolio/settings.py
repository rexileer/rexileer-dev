import os
from pathlib import Path

from .signing_config import load_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = load_secret_key(os.environ)
SECRET_KEY_FALLBACKS = []
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
PORTFOLIO_DEMOS_ENABLED = os.environ.get("PORTFOLIO_DEMOS_ENABLED", "0") == "1"
PORTFOLIO_PRICEFLOW_ENABLED = os.environ.get("PORTFOLIO_PRICEFLOW_ENABLED", "0") == "1"
PORTFOLIO_DISPATCH_ENABLED = os.environ.get("PORTFOLIO_DISPATCH_ENABLED", "0") == "1"
PORTFOLIO_READY_LOCALES = frozenset(
    code.strip()
    for code in os.environ.get("PORTFOLIO_READY_LOCALES", "").split(",")
    if code.strip()
)
ALLOWED_HOSTS = os.environ.get(
    "DJANGO_ALLOWED_HOSTS",
    "rexileer.tech,www.rexileer.tech,localhost,127.0.0.1",
).split(",")

# За nginx: считать запрос HTTPS по заголовку и доверять origin для CSRF
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
CSRF_TRUSTED_ORIGINS = [
    s.strip()
    for s in os.environ.get(
        "DJANGO_CSRF_TRUSTED_ORIGINS", "https://rexileer.tech,https://www.rexileer.tech"
    ).split(",")
    if s.strip()
]

INSTALLED_APPS = [
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.inlines",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "rexileer_case_demos",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "core.middleware.VisitLoggingMiddleware",
]

ROOT_URLCONF = "portfolio.urls"
WSGI_APPLICATION = "portfolio.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("DJANGO_DB_PATH", str(BASE_DIR / "db.sqlite3")),
    }
}

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = (
    [BASE_DIR.parent / "site"] if (BASE_DIR.parent / "site").exists() else []
)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

UNFOLD = {
    "SITE_TITLE": "Rexileer Portfolio Admin",
    "SITE_HEADER": "Rexileer Portfolio",
    "SITE_SUBHEADER": "Projects, drafts, AI copy, and content",
    "SITE_SYMBOL": "layers",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "COLORS": {
        "primary": {
            "50": "239 246 255",
            "100": "219 234 254",
            "200": "191 219 254",
            "300": "147 197 253",
            "400": "96 165 250",
            "500": "59 130 246",
            "600": "37 99 235",
            "700": "29 78 216",
            "800": "30 64 175",
            "900": "30 58 138",
            "950": "23 37 84",
        },
    },
}

# Enable only if the portfolio origin is private and the trusted ingress always
# overwrites X-Portfolio-Country with its own coarse geolocation result.
PORTFOLIO_TRUST_NETWORK_COUNTRY = (
    os.environ.get("PORTFOLIO_TRUST_NETWORK_COUNTRY", "0") == "1"
)
