from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.usuario import Usuario
from app.schemas.oportunidad import OportunidadResumen
from app.services.oportunidad_service import buscar_oportunidades

router = APIRouter(prefix="/api/radar", tags=["radar"])


@router.get("", response_model=list[OportunidadResumen])
def radar_nacional(
    region: int | None = Query(default=None),
    organismo_id: int | None = Query(default=None),
    monto_min: float | None = Query(default=None),
    monto_max: float | None = Query(default=None),
    estado: str | None = Query(default=None),
    texto: str | None = Query(default=None),
    desde: date | None = Query(default=None),
    hasta: date | None = Query(default=None),
    limite: int = Query(default=100, le=500),
    db: Session = Depends(get_db),
    _usuario: Usuario = Depends(get_current_user),
) -> list[OportunidadResumen]:
    resultados = buscar_oportunidades(
        db,
        region=region,
        organismo_id=organismo_id,
        monto_min=monto_min,
        monto_max=monto_max,
        estado=estado,
        texto=texto,
        desde=desde,
        hasta=hasta,
        limite=limite,
    )
    return [OportunidadResumen.model_validate(o) for o in resultados]
