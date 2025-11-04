"""
WSGI config for halloween_vote project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/wsgi/
"""

# import os

# from django.core.wsgi import get_wsgi_application

# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'halloween_vote.settings')

# application = get_wsgi_application()


import os
import sys

path = '/home/DanielYustres/halloween_vote'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'halloween_vote.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
