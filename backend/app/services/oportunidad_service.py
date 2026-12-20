from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.oportunidad import Oportunidad
from app.models.postulacion import Postulacion


def buscar_oportunidades(
    db: Session,
    *,
    region: int | None = None,
    organismo_id: int | None = None,
    monto_min: float | None = None,
    monto_max: float | None = None,
    estado: str | None = None,
    texto: str | None = None,
    desde: date | None = None,
    hasta: date | None = None,
    limite: int = 100,
) -> list[Oportunidad]:
    """Radar nacional: búsqueda/filtrado sobre las oportunidades ya persistidas."""
    query = select(Oportunidad)
    if region is not None:
        query = query.where(Oportunidad.region == region)
    if organismo_id is not None:
        query = query.where(Oportunidad.organismo_id == organismo_id)
    if monto_min is not None:
        query = query.where(Oportunidad.monto_estimado >= monto_min)
    if monto_max is not None:
        query = query.where(Oportunidad.monto_estimado <= monto_max)
    if estado is not None:
        query = query.where(Oportunidad.estado == estado)
    if texto:
        patron = f"%{texto}%"
        query = query.where(Oportunidad.nombre.ilike(patron))
    if desde is not None:
        query = query.where(Oportunidad.fecha_publicacion >= desde)
    if hasta is not None:
        query = query.where(Oportunidad.fecha_publicacion <= hasta)

    query = query.order_by(Oportunidad.fecha_cierre.asc().nulls_last()).limit(limite)
    return list(db.execute(query).scalars().all())


def crear_postulacion_si_no_existe(db: Session, oportunidad: Oportunidad, empresa_id: int) -> Postulacion:
    existente = next((p for p in oportunidad.postulaciones if p.empresa_id == empresa_id), None)
    if existente is not None:
        return existente
    postulacion = Postulacion(
        oportunidad_id=oportunidad.id,
        empresa_id=empresa_id,
        estado=oportunidad.estado,
    )
    db.add(postulacion)
    db.commit()
    db.refresh(postulacion)
    return postulacion
