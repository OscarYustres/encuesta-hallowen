from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False
ALLOWED_HOSTS = ['*']

MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"

# if DEBUG:
#     INSTALLED_APPS += ["debug_toolbar"]
#     MIDDLEWARE += ["debug_toolbar.middleware.DebugToolbarMiddleware"]

# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}



# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.1/howto/static-files/

# STATIC_URL = 'static/'

# Middleware de Debug Toolbar
# MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')

# Solo permitir IPs locales
INTERNAL_IPS = ['127.0.0.1']

# Asegúrate de que Django puede acceder a los archivos estáticos de todas las aplicaciones
# STATICFILES_DIRS = [
#     os.path.join(BASE_DIR, 'applications/ciudades/static'),
# ]

CSRF_COOKIE_SECURE = False
CSRF_TRUSTED_ORIGINS = ['http://127.0.0.1:8000', 'http://localhost:8000']


# Deberia poner producción (por ejemplo, en un dominio real o con HTTPS), ahí sí deberías poner:
# CSRF_COOKIE_SECURE = True
# CSRF_TRUSTED_ORIGINS = ['https://tusitio.com']