from __future__ import annotations

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

RATE_LIMITS: dict[str, str] = {
    "/api/auth/login": "5/minute",
    "/api/auth/refresh": "20/minute",
    "/api/sync/trigger": "5/minute",
    "/api/admin/audit-log": "30/minute",
}

DEFAULT_RATE_LIMIT = "60/minute"
