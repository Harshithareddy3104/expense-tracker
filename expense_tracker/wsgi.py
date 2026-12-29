"""
WSGI config for expense_tracker project.
"""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "expense_tracker.settings")

# Render's build and runtime containers do not share an ephemeral /tmp SQLite
# database. Apply migrations when the runtime process starts so signup/login
# never run against an empty database on a fresh instance.
from django import setup
setup()

from django.core.management import call_command
call_command("migrate", interactive=False, verbosity=1)

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
