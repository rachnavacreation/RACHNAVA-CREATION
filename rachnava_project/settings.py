"""
Django settings for RACHNAVA CREATION project.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

_env_file = BASE_DIR / '.env'
if _env_file.exists():
    for _line in _env_file.read_text().splitlines():
        _line = _line.strip()
        if not _line or _line.startswith('#') or '=' not in _line:
            continue
        _key, _value = _line.split('=', 1)
        os.environ.setdefault(_key.strip(), _value.strip().strip('"').strip("'"))


def get_env(key, default=None, required=False):
    """Get environment variable with optional default and required check."""
    value = os.environ.get(key, default)
    if required and value is None:
        raise ImproperlyConfigured(f"Missing required environment variable: {key}")
    return value


def parse_bool(value, default=False):
    """Parse string to boolean."""
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    return value.lower() in ('true', '1', 'yes', 'on')


def parse_list(value, default=None):
    """Parse comma-separated string to list."""
    if not value:
        return default or []
    return [item.strip() for item in value.split(',') if item.strip()]


# SECURITY: All secret/config via environment variables
# In development, allow a default insecure key; in production, require env var
if parse_bool(os.environ.get('DEBUG', 'True')):
    SECRET_KEY = get_env('DJANGO_SECRET_KEY', 'django-insecure-dev-key-change-in-production-abc123xyz')
else:
    SECRET_KEY = get_env('DJANGO_SECRET_KEY', required=True)

DEBUG = parse_bool(os.environ.get('DEBUG', 'True'))

ALLOWED_HOSTS = parse_list(os.environ.get('ALLOWED_HOSTS'), ['localhost', '127.0.0.1'])

# Render (and similar PaaS) auto-hostname — allow without manual env config
RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rachnaVA',
]

# Security middleware must be first
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # WhiteNoise serves static files in production (no separate CDN/nginx needed on free hosts)
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Custom security headers middleware
    'rachnaVA.middleware.SecurityHeadersMiddleware',
]

ROOT_URLCONF = 'rachnava_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'rachnava_project.wsgi.application'


# Database - DATABASE_URL (Neon/Render/Supabase) > PostgreSQL env vars > SQLite for local dev
if os.environ.get('DATABASE_URL'):
    import dj_database_url

    DATABASES = {
        'default': dj_database_url.parse(
            os.environ['DATABASE_URL'],
            conn_max_age=60,
            ssl_require=True,
        )
    }
elif parse_bool(os.environ.get('USE_POSTGRES', 'False')):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': get_env('DB_NAME', required=True),
            'USER': get_env('DB_USER', required=True),
            'PASSWORD': get_env('DB_PASSWORD', required=True),
            'HOST': get_env('DB_HOST', 'localhost'),
            'PORT': get_env('DB_PORT', '5432'),
            'CONN_MAX_AGE': 60,
            'OPTIONS': {
                'connect_timeout': 10,
            },
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_TZ = True


# Static files
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

if not DEBUG:
    STORAGES = {
        'default': {
            'BACKEND': 'django.core.files.storage.FileSystemStorage',
        },
        'staticfiles': {
            'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
        },
    }

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Email configuration
EMAIL_BACKEND = get_env('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
DEFAULT_FROM_EMAIL = get_env('DEFAULT_FROM_EMAIL', 'RACHNAVA CREATION <noreply@rachnava.com>')
CONTACT_EMAIL = get_env('CONTACT_EMAIL', 'rachnavacreation@gmail.com')

if EMAIL_BACKEND == 'django.core.mail.backends.smtp.EmailBackend':
    EMAIL_HOST = get_env('EMAIL_HOST', required=True)
    EMAIL_PORT = int(get_env('EMAIL_PORT', '587'))
    EMAIL_USE_TLS = parse_bool(get_env('EMAIL_USE_TLS', 'True'))
    EMAIL_HOST_USER = get_env('EMAIL_HOST_USER', required=True)
    EMAIL_HOST_PASSWORD = get_env('EMAIL_HOST_PASSWORD', required=True)


# Security settings for production
if not DEBUG:
    # Render/Neon/etc. terminate TLS at the proxy and forward as HTTP
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_BROWSER_XSS_FILTER = True
    X_FRAME_OPTIONS = 'DENY'

# CSRF settings
CSRF_TRUSTED_ORIGINS = parse_list(os.environ.get('CSRF_TRUSTED_ORIGINS'))
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = 'Lax'

# Session settings
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_AGE = 1209600  # 2 weeks
SESSION_SAVE_EVERY_REQUEST = True

# Admin URL obfuscation
if parse_bool(os.environ.get('DEBUG', 'True')):
    ADMIN_URL = get_env('ADMIN_URL', 'secret-admin-xyz789/')
else:
    ADMIN_URL = get_env('ADMIN_URL', required=True)

# Content Security Policy (report-only initially)
CSP_REPORT_ONLY = parse_bool(os.environ.get('CSP_REPORT_ONLY', 'True'))
CSP_DEFAULT_SRC = ["'self'"]
CSP_STYLE_SRC = ["'self'", "'unsafe-inline'", 'fonts.googleapis.com']
CSP_SCRIPT_SRC = ["'self'", "'unsafe-inline'"]
CSP_FONT_SRC = ["'self'", 'fonts.gstatic.com', 'fonts.googleapis.com']
CSP_IMG_SRC = ["'self'", 'data:']
CSP_CONNECT_SRC = ["'self'"]
CSP_FRAME_ANCESTORS = ["'none'"]
CSP_FORM_ACTION = ["'self'"]
CSP_BASE_URI = ["'self'"]
CSP_OBJECT_SRC = ["'none'"]

# Rate limiting
RATELIMIT_ENABLE = parse_bool(os.environ.get('RATELIMIT_ENABLE', 'True'))
RATELIMIT_CONTACT_PER_HOUR = int(get_env('RATELIMIT_CONTACT_PER_HOUR', '10'))
RATELIMIT_CONTACT_PER_DAY = int(get_env('RATELIMIT_CONTACT_PER_DAY', '50'))

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'security': {
            'format': 'SECURITY {asctime} {levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'security_file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'security.log',
            'maxBytes': 1024 * 1024 * 5,  # 5 MB
            'backupCount': 5,
            'formatter': 'security',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django.security': {
            'handlers': ['console', 'security_file'],
            'level': 'WARNING',
            'propagate': False,
        },
        'rachnaVA.security': {
            'handlers': ['console', 'security_file'],
            'level': 'INFO',
            'propagate': False,
        },
        'rachnaVA.views': {
            'handlers': ['console', 'security_file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# Ensure logs directory exists
os.makedirs(BASE_DIR / 'logs', exist_ok=True)


# Celery Configuration
CELERY_BROKER_URL = get_env('CELERY_BROKER_URL', 'redis://localhost:6379/0')
CELERY_RESULT_BACKEND = get_env('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TIMEZONE = 'Asia/Kolkata'
CELERY_ENABLE_UTC = True
CELERY_TASK_ALWAYS_EAGER = parse_bool(get_env('CELERY_TASK_ALWAYS_EAGER', 'False'))
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_WORKER_MAX_TASKS_PER_CHILD = 1000
CELERY_RESULT_EXPIRES = 3600
CELERY_RESULT_COMPRESSION = 'gzip'
CELERY_WORKER_SEND_TASK_EVENTS = True
CELERY_TASK_SEND_SENT_EVENT = True