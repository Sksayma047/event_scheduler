"""
WSGI config for event_scheduler project.

It exposes the WSGI callable as a module-level variable named ``application``.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'event_scheduler.settings')

application = get_wsgi_application()

# Auto-migrate database tables on Vercel deployment
try:
    from django.core.management import call_command
    call_command('migrate', interactive=False)
except Exception as e:
    print("Auto-migration warning:", e)

app = application
