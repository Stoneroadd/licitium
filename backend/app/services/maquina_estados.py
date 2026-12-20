from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.estado_catalogo import EstadoCatalogo
from app.models.oportunidad import HistorialEstadoOportunidad, Oportunidad
from app.models.postulacion import Postulacion

# Tabla de transiciones válidas — diccionario explícito, no if/else disperso.
# Ver plan Licitium Fase 1, sección 4.2.
TRANSICIONES: dict[str, list[str]] = {
    "DETECTADA": ["EN_EVALUACION", "DESCARTADA"],
    "EN_EVALUACION": ["SELECCIONADA", "DESCARTADA", "DESIERTA", "NO_ADJUDICADA", "REVOCADA"],
    "SELECCIONADA": ["PREPARACION_DOCUMENTAL", "DESCARTADA", "REVOCADA"],
    "PREPARACION_DOCUMENTAL": ["PREPARACION_TECNICA", "DESCARTADA", "REVOCADA"],
    "PREPARACION_TECNICA": ["PREPARACION_ECONOMICA", "DESCARTADA", "REVOCADA"],
    "PREPARACION_ECONOMICA": ["REVISION_FINAL", "DESCARTADA", "REVOCADA"],
    "REVISION_FINAL": ["PRESENTADA", "DESCARTADA", "REVOCADA"],
    "PRESENTADA": ["EN_EVALUACION", "INADMISIBLE"],
    "ADJUDICADA": ["CONTRATO"],
    "CONTRATO": ["EJECUCION"],
    "EJECUCION": ["RECEPCION_CONFORME"],
    "RECEPCION_CONFORME": ["FACTURACION"],
    "FACTURACION": ["PAGO"],
    "PAGO": [],
    "DESCARTADA": [],
    "DESIERTA": [],
    "REVOCADA": [],
    "INADMISIBLE": [],
    "NO_ADJUDICADA": [],
}

ESTADOS_TERMINALES = {"DESCARTADA", "DESIERTA", "REVOCADA", "INADMISIBLE", "NO_ADJUDICADA", "PAGO"}

# Catálogo inicial a sembrar en estado_catalogo (código, nombre, es_terminal, orden)
CATALOGO_INICIAL: list[tuple[str, str, bool, int]] = [
    ("DETECTADA", "Detectada", False, 10),
    ("EN_EVALUACION", "En evaluación", False, 20),
    ("SELECCIONADA", "Seleccionada", False, 30),
    ("PREPARACION_DOCUMENTAL", "Preparación documental", False, 40),
    ("PREPARACION_TECNICA", "Preparación técnica", False, 50),
    ("PREPARACION_ECONOMICA", "Preparación económica", False, 60),
    ("REVISION_FINAL", "Revisión final", False, 70),
    ("PRESENTADA", "Presentada", False, 80),
    ("ADJUDICADA", "Adjudicada", False, 90),
    ("CONTRATO", "Contrato", False, 100),
    ("EJECUCION", "Ejecución", False, 110),
    ("RECEPCION_CONFORME", "Recepción conforme", False, 120),
    ("FACTURACION", "Facturación", False, 130),
    ("PAGO", "Pago", True, 140),
    ("DESCARTADA", "Descartada", True, 200),
    ("DESIERTA", "Desierta", True, 201),
    ("REVOCADA", "Revocada", True, 202),
    ("INADMISIBLE", "Inadmisible", True, 203),
    ("NO_ADJUDICADA", "No adjudicada", True, 204),
]


class TransicionInvalidaError(Exception):
    pass


class AutorizacionRequeridaError(Exception):
    """Se intentó presentar una postulación sin que un usuario la autorizara antes."""


@dataclass
class ResultadoTransicion:
    oportunidad: Oportunidad
    historial: HistorialEstadoOportunidad


def transiciones_validas_desde(estado: str) -> list[str]:
    return TRANSICIONES.get(estado, [])


def es_transicion_valida(estado_actual: str, estado_nuevo: str) -> bool:
    return estado_nuevo in TRANSICIONES.get(estado_actual, [])


def fase_postulacion(postulacion: Postulacion | None) -> str:
    """pre_postulacion | post_postulacion — distingue las dos apariciones de
    EN_EVALUACION del flujo sin duplicar el catálogo de estados."""
    if postulacion is not None and postulacion.fecha_presentacion is not None:
        return "post_postulacion"
    return "pre_postulacion"


def transicionar_oportunidad(
    db: Session,
    oportunidad: Oportunidad,
    estado_nuevo: str,
    *,
    usuario_id: int | None = None,
    comentario: str | None = None,
) -> ResultadoTransicion:
    """Aplica una transición de estado, validándola contra TRANSICIONES.

    Si la transición es REVISION_FINAL -> PRESENTADA, exige que la Postulación
    asociada ya esté autorizada (gate humano, ver Postulacion.autorizado_por_usuario_id).
    """
    estado_actual = oportunidad.estado

    if not es_transicion_valida(estado_actual, estado_nuevo):
        raise TransicionInvalidaError(
            f"No se puede pasar de {estado_actual} a {estado_nuevo}. "
            f"Transiciones válidas desde {estado_actual}: {transiciones_validas_desde(estado_actual)}"
        )

    if estado_actual == "REVISION_FINAL" and estado_nuevo == "PRESENTADA":
        postulacion = next(
            (p for p in oportunidad.postulaciones if p.estado == "REVISION_FINAL"),
            None,
        )
        if postulacion is None or not postulacion.autorizada:
            raise AutorizacionRequeridaError(
                "La postulación debe ser autorizada por un usuario (POST /postulaciones/{id}/autorizar) "
                "antes de poder presentarla."
            )
        postulacion.estado = "PRESENTADA"
        postulacion.fecha_presentacion = datetime.now(UTC)

    oportunidad.estado = estado_nuevo
    historial = HistorialEstadoOportunidad(
        oportunidad_id=oportunidad.id,
        estado_anterior=estado_actual,
        estado_nuevo=estado_nuevo,
        usuario_id=usuario_id,
        fecha=datetime.now(UTC),
        comentario=comentario,
    )
    db.add(historial)
    db.add(oportunidad)
    db.commit()
    db.refresh(oportunidad)

    return ResultadoTransicion(oportunidad=oportunidad, historial=historial)


def autorizar_postulacion(db: Session, postulacion: Postulacion, usuario_id: int) -> Postulacion:
    """Gate humano explícito. Queda trazado en la propia Postulación; la transición
    de estado de la Oportunidad sigue requiriendo una llamada separada a
    transicionar_oportunidad(..., "PRESENTADA")."""
    postulacion.autorizado_por_usuario_id = usuario_id
    postulacion.autorizado_en = datetime.now(UTC)
    db.add(postulacion)
    db.commit()
    db.refresh(postulacion)
    return postulacion


def sembrar_catalogo_estados(db: Session) -> None:
    existentes = {e.codigo for e in db.query(EstadoCatalogo.codigo).all()}
    for codigo, nombre, es_terminal, orden in CATALOGO_INICIAL:
        if codigo not in existentes:
            db.add(EstadoCatalogo(codigo=codigo, nombre=nombre, es_terminal=es_terminal, orden=orden))
    db.commit()
