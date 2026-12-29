import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
try:  # backend/.env faylidan SECRET_KEY va DEBUG ni o'qiydi (python-dotenv o'rnatilgan bo'lsa)
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass
def env_list(name, default=""):
    return [x.strip() for x in os.getenv(name, default).split(",") if x.strip()]
SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
# Productionda DEBUG o'chiq. Lokal ishlatganda: DEBUG=1 qilib ishga tushiring.
DEBUG = os.getenv("DEBUG", "0") == "1"
if not DEBUG and SECRET_KEY == "change-me":
    raise RuntimeError("SECRET_KEY o'rnatilmagan. backend/.env faylini yarating (README'ga qarang).")
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")
CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS")

INSTALLED_APPS = ["django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "rest_framework", "corsheaders", "django_filters", "api"]
MIDDLEWARE = ["corsheaders.middleware.CorsMiddleware", "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware", "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware", "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware"]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": [], "APP_DIRS": True,
    "OPTIONS": {"context_processors": ["django.template.context_processors.request",
    "django.contrib.auth.context_processors.auth", "django.contrib.messages.context_processors.messages"]}}]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}  # prod: PostgreSQL
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")  # PythonAnywhere HTTPS ortida ishlaydi
STATIC_URL = "/static/"; STATIC_ROOT = BASE_DIR / "static"
MEDIA_URL = "/media/"; MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOCALE_PATHS = [BASE_DIR / "locale"]  # admin uchun o'zbekcha tarjimalar
LANGUAGE_CODE = "uz"; TIME_ZONE = "Asia/Tashkent"; USE_TZ = True
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework_simplejwt.authentication.JWTAuthentication"],
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.OrderingFilter", "rest_framework.filters.SearchFilter"],
    "DEFAULT_PAGINATION_CLASS": "api.pagination.Pag", "PAGE_SIZE": 24,
}
