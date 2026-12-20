from __future__ import annotations

import hmac

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import require_rol
from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import limiter
from app.models.sincronizacion import SincronizacionLog
from app.models.usuario import Usuario
from app.services.chilecompra.sync_job import ejecutar_sincronizacion

router = APIRouter(prefix="/api/sync", tags=["sync"])
settings = get_settings()


@router.post("/trigger", status_code=202)
@limiter.limit("5/minute")
def disparar_sincronizacion(
    request: Request,
    background_tasks: BackgroundTasks,
    _usuario: Usuario = Depends(require_rol("admin", "director_comercial")),
) -> dict:
    background_tasks.add_task(ejecutar_sincronizacion)
    return {"mensaje": "Sincronización encolada"}


@router.get("/cron")
def ejecutar_desde_cron(request: Request) -> dict:
    """Reemplaza al scheduler en proceso cuando se corre serverless (Vercel): un
    Cron de Vercel llama este endpoint periódicamente. Vercel agrega
    automáticamente `Authorization: Bearer $CRON_SECRET` cuando esa variable de
    entorno existe — se valida aquí en vez de confiar en la red de origen.
    Corre de forma síncrona (no BackgroundTasks) porque una función serverless
    puede cortarse apenas se responde, antes de que una tarea en segundo plano
    termine.
    """
    auth = request.headers.get("authorization", "")
    token = auth.removeprefix("Bearer ").strip()
    if not settings.cron_secret or not hmac.compare_digest(token, settings.cron_secret):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No autorizado")

    log = ejecutar_sincronizacion()
    return {
        "estado": log.estado,
        "oportunidades_nuevas": log.oportunidades_nuevas,
        "oportunidades_actualizadas": log.oportunidades_actualizadas,
        "errores": log.errores,
    }


@router.get("/estado")
def ultimo_estado(
    db: Session = Depends(get_db),
    _usuario: Usuario = Depends(require_rol("admin", "director_comercial", "analista")),
) -> dict:
    log = db.query(SincronizacionLog).order_by(SincronizacionLog.id.desc()).first()
    if log is None:
        return {"estado": "nunca_ejecutado"}
    return {
        "estado": log.estado,
        "iniciado_en": log.iniciado_en,
        "finalizado_en": log.finalizado_en,
        "oportunidades_nuevas": log.oportunidades_nuevas,
        "oportunidades_actualizadas": log.oportunidades_actualizadas,
        "errores": log.errores,
    }
