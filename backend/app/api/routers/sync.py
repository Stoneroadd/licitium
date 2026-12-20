from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, Request
from sqlalchemy.orm import Session

from app.api.deps import require_rol
from app.core.database import get_db
from app.core.rate_limit import limiter
from app.models.sincronizacion import SincronizacionLog
from app.models.usuario import Usuario
from app.services.chilecompra.sync_job import ejecutar_sincronizacion

router = APIRouter(prefix="/api/sync", tags=["sync"])


@router.post("/trigger", status_code=202)
@limiter.limit("5/minute")
def disparar_sincronizacion(
    request: Request,
    background_tasks: BackgroundTasks,
    _usuario: Usuario = Depends(require_rol("admin", "director_comercial")),
) -> dict:
    background_tasks.add_task(ejecutar_sincronizacion)
    return {"mensaje": "Sincronización encolada"}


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
