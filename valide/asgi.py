"""
ASGI config for mourischolar project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ['DJANGO_SETTINGS_MODULE'] = 'mourischolar.settings'
application = get_asgi_application()