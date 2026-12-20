"""Entrypoint para el runtime Python serverless de Vercel.

Vercel invoca el objeto ASGI `app` directamente (sin necesitar uvicorn
corriendo ni un puerto propio). Todo el ensamblaje real vive en app/main.py;
este archivo solo lo re-expone donde el builder de Vercel lo espera.
"""

from app.main import app

__all__ = ["app"]
