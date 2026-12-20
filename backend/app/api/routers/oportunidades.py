from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.oportunidad import Oportunidad
from app.models.postulacion import Postulacion
from app.models.usuario import Usuario
from app.schemas.oportunidad import OportunidadDetalle, TransicionEstadoRequest
from app.services.maquina_estados import (
    AutorizacionRequeridaError,
    TransicionInvalidaError,
    autorizar_postulacion,
    transicionar_oportunidad,
)
from app.services.oportunidad_service import crear_postulacion_si_no_existe

router = APIRouter(prefix="/api/oportunidades", tags=["oportunidades"])


def _obtener_oportunidad_o_404(db: Session, oportunidad_id: int) -> Oportunidad:
    oportunidad = db.get(Oportunidad, oportunidad_id)
    if oportunidad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Oportunidad no encontrada")
    return oportunidad


@router.get("/{oportunidad_id}", response_model=OportunidadDetalle)
def obtener_detalle(
    oportunidad_id: int,
    db: Session = Depends(get_db),
    _usuario: Usuario = Depends(get_current_user),
) -> OportunidadDetalle:
    return OportunidadDetalle.model_validate(_obtener_oportunidad_o_404(db, oportunidad_id))


@router.patch("/{oportunidad_id}/estado", response_model=OportunidadDetalle)
def transicionar_estado(
    oportunidad_id: int,
    body: TransicionEstadoRequest,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user),
) -> OportunidadDetalle:
    oportunidad = _obtener_oportunidad_o_404(db, oportunidad_id)

    # SELECCIONADA crea la Postulación asociada si todavía no existe (ver plan, sección 4.2).
    if oportunidad.estado == "EN_EVALUACION" and body.estado_nuevo == "SELECCIONADA":
        crear_postulacion_si_no_existe(db, oportunidad, usuario.empresa_id)

    try:
        resultado = transicionar_oportunidad(
            db, oportunidad, body.estado_nuevo, usuario_id=usuario.id, comentario=body.comentario
        )
    except TransicionInvalidaError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except AutorizacionRequeridaError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc

    return OportunidadDetalle.model_validate(resultado.oportunidad)


@router.post("/postulaciones/{postulacion_id}/autorizar", status_code=status.HTTP_204_NO_CONTENT)
def autorizar(
    postulacion_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user),
) -> None:
    postulacion = db.get(Postulacion, postulacion_id)
    if postulacion is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Postulación no encontrada")
    if usuario.rol not in ("admin", "director_comercial"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Rol sin permiso para autorizar postulaciones")
    autorizar_postulacion(db, postulacion, usuario.id)
