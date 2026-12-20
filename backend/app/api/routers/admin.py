from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import require_rol
from app.core.audit import query_audit_log
from app.core.database import get_db
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/audit-log")
def listar_audit_log(
    limite: int = Query(default=100, le=1000),
    usuario: str | None = Query(default=None),
    endpoint: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _actor: Usuario = Depends(require_rol("admin")),
) -> list[dict]:
    entradas = query_audit_log(db, limit=limite, usuario=usuario, endpoint=endpoint)
    return [
        {
            "id": e.id,
            "timestamp": e.timestamp,
            "usuario": e.usuario,
            "ip": e.ip,
            "accion": e.accion,
            "resultado": e.resultado,
            "metodo": e.metodo,
            "endpoint": e.endpoint,
            "status_code": e.status_code,
            "duracion_ms": e.duracion_ms,
        }
        for e in entradas
    ]
