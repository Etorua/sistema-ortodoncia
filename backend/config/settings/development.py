from .base import *

# Debug
DEBUG = True

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Additional apps for development
# django_extensions ya está incluido en base.py

if DEBUG:
    # INSTALLED_APPS += [
    #     'debug_toolbar',
    # ]
    
    # MIDDLEWARE += [
    #     'debug_toolbar.middleware.DebugToolbarMiddleware',
    # ]
    
    INTERNAL_IPS = [
        '127.0.0.1',
    ]

# Email backend for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# CORS settings for development
CORS_ALLOW_ALL_ORIGINS = True