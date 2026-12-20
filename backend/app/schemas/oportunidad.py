from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class OportunidadResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo_externo_mp: str
    nombre: str
    tipo: str
    region: int | None
    monto_estimado: float | None
    moneda: str | None
    fecha_cierre: datetime | None
    estado: str


class OportunidadDetalle(OportunidadResumen):
    fuente: str
    fecha_publicacion: date | None
    organismo_id: int | None
    unspsc_codigos: list | None


class TransicionEstadoRequest(BaseModel):
    estado_nuevo: str
    comentario: str | None = None


class AutorizarPostulacionRequest(BaseModel):
    postulacion_id: int
