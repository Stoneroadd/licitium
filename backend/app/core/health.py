from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import text

from app.core.config import get_settings
from app.core.database import engine


def _database_status() -> str:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return "connected"
    except Exception:  # noqa: BLE001 - un health check debe reportar "disconnected" ante cualquier fallo
        return "disconnected"


def build_health_response() -> dict[str, Any]:
    settings = get_settings()
    database = _database_status()
    production_errors = settings.production_errors
    status = "ok"
    if database != "connected" or production_errors:
        status = "degraded"
    return {
        "status": status,
        "service": settings.service_name,
        "version": settings.version,
        "environment": settings.environment,
        "database": database,
        "mp_ticket_configurado": settings.mp_ticket_configurado,
        "production_ready": not production_errors,
        "timestamp": datetime.now(UTC).isoformat(),
    }
