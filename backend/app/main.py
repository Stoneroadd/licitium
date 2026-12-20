from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.routers import admin, auth, dashboard, oportunidades, radar, sync
from app.core.audit_middleware import AuditMiddleware
from app.core.config import get_settings
from app.core.database import SessionLocal
from app.core.health import build_health_response
from app.core.rate_limit import limiter
from app.core.security_headers import SecurityHeadersMiddleware
from app.core.seed import sembrar_datos_iniciales
from app.services.chilecompra.sync_job import iniciar_scheduler

settings = get_settings()
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger("licitium.api")

_scheduler = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = SessionLocal()
    try:
        sembrar_datos_iniciales(db)
    finally:
        db.close()

    global _scheduler
    if settings.is_serverless:
        logger.info("Entorno serverless detectado: el scheduler en proceso se reemplaza por GET /api/sync/cron")
    elif settings.mp_ticket_configurado:
        _scheduler = iniciar_scheduler()
        logger.info("Scheduler de sincronización con ChileCompra iniciado (cada %sh)", settings.mp_sync_interval_horas)
    else:
        logger.warning("MP_TICKET no configurado o es un placeholder: el scheduler de sync no se inicia")

    yield

    if _scheduler is not None:
        _scheduler.shutdown(wait=False)


app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="API de Licitium — inteligencia comercial para licitaciones públicas chilenas.",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── Middlewares (orden crítico) ──────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
    max_age=3600,
)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(AuditMiddleware)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(auth.router)
app.include_router(oportunidades.router)
app.include_router(radar.router)
app.include_router(dashboard.router)
app.include_router(sync.router)
app.include_router(admin.router)


@app.get("/health")
@app.get("/api/health")
def health() -> JSONResponse:
    return JSONResponse(build_health_response())
