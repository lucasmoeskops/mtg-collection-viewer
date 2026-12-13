"""
Django settings for the price updater. Only the bulk_update management command is used; there is no web part.
"""

import os
from urllib.parse import unquote, urlparse

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-local-only')

INSTALLED_APPS = [
    'mtg_updater',
]

# Same DATABASE_URL as the Next.js app; falls back to the "mtg" entry in the pg service file.
if database_url := os.environ.get('DATABASE_URL'):
    _url = urlparse(database_url)
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': _url.path.lstrip('/'),
            'USER': unquote(_url.username or ''),
            'PASSWORD': unquote(_url.password or ''),
            'HOST': _url.hostname or '',
            'PORT': _url.port or '',
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'OPTIONS': {
                "service": "mtg",
            }
        }
    }

TIME_ZONE = 'UTC'

USE_TZ = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Price files: written by download_prices, read by replay_prices. In the container the host's PRICES_DIR is mounted at /prices;
# without Docker, set PRICES_DIR to the folder itself.
PRICES_DIR = os.environ.get('PRICES_DIR') or '/prices'

# Logging: the console always; a Telegram chat too when TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are set.
# Commands log progress at INFO (sent to Telegram), details at DEBUG (console only, with --verbose / -v 2).
_handlers = {
    'console': {'class': 'logging.StreamHandler', 'stream': 'ext://sys.stdout', 'formatter': 'console'},
}
if os.environ.get('TELEGRAM_BOT_TOKEN') and os.environ.get('TELEGRAM_CHAT_ID'):
    _handlers['telegram'] = {
        '()': 'mtg_updater.telegram_logging.TelegramHandler',
        'token': os.environ['TELEGRAM_BOT_TOKEN'],
        'chat_id': os.environ['TELEGRAM_CHAT_ID'],
        'prefix': 'MTG prices: ',
        'level': os.environ.get('TELEGRAM_LOG_LEVEL') or 'INFO',
    }

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'console': {'format': '%(asctime)s %(levelname)s %(message)s', 'datefmt': '%Y-%m-%d %H:%M:%S'},
    },
    'handlers': _handlers,
    'loggers': {
        'mtg_updater': {'handlers': list(_handlers), 'level': 'INFO', 'propagate': False},
    },
}
