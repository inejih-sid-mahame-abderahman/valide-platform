import os
import sys
from django.core.wsgi import get_wsgi_application

# Ensure the project root directory is in the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'valide.settings')

# Vercel looks for the variable named app
app = get_wsgi_application()