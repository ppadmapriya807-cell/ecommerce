"""
pythonanywhere_wsgi.py
───────────────────────────────────────────────────────────
Paste this content into your PythonAnywhere WSGI config file
(found at: Web tab → WSGI configuration file link)

Replace YOUR_USERNAME with your PythonAnywhere username.
Replace /path/to/ecommerce_app with the actual path.
───────────────────────────────────────────────────────────
"""
import sys
import os

# ── Path setup ────────────────────────────────────────────
project_home = '/home/YOUR_USERNAME/ecommerce_app'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# ── Environment variables ─────────────────────────────────
os.environ['SECRET_KEY']      = 'your-secret-key-here'
os.environ['MYSQL_HOST']      = 'YOUR_USERNAME.mysql.pythonanywhere-services.com'
os.environ['MYSQL_USER']      = 'YOUR_USERNAME'
os.environ['MYSQL_PASSWORD']  = 'your-mysql-password'
os.environ['MYSQL_DB']        = 'YOUR_USERNAME$ecommerce_db'

# ── App import ────────────────────────────────────────────
from app import app as application  # noqa
