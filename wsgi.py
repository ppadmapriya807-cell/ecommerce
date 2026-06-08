"""
wsgi.py — Production entry point
Used by Gunicorn: gunicorn wsgi:application
"""
from app import app as application

if __name__ == "__main__":
    application.run()
