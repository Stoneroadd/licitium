from __future__ import annotations

import argparse
import logging
from datetime import UTC, date, datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from chile_public_market_sdk import AuthenticationError
from chile_public_market_sdk.core.enums import TenderStatus
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.core.regiones import CODIGOS_REGION
from app.models.oportunidad import Oportunidad
from app.models.organismo import OrganismoComprador
from app.models.sincronizacion import SincronizacionLog
from app.services.chilecompra.client import ChileCompraClient
from app.services.chilecompra.mapeo import agile_a_oportunidad, tender_a_oportunidad
from app.services.chilecompra.resiliencia import (
    CircuitoAbiertoError,
    llamar_con_resiliencia,
)

logger = logging.getLogger("licitium.sync")
settings = get_settings()


def _obtener_o_crear_organismo(db: Session, codigo: str | None, nombre: str | None, region: int | None) -> int | None:
    if not codigo:
        return None
    organismo = db.query(OrganismoComprador).filter_by(codigo_organismo=codigo).one_or_none()
    if organismo is None:
        organismo = OrganismoComprador(codigo_organismo=codigo, nombre=nombre or codigo, region=region)
        db.add(organismo)
        db.flush()
    return organismo.id


def _upsert_oportunidad(db: Session, datos: dict) -> bool:
    """Retorna True si fue creada, False si fue actualizada."""
    organismo_id = _obtener_o_crear_organismo(
        db, datos.pop("organismo_codigo", None), datos.pop("organismo_nombre", None), datos.get("region")
    )
    datos.pop("estado_origen", None)  # el estado interno de Licitium es independiente del estado crudo de la API
    existente = db.query(Oportunidad).filter_by(codigo_externo_mp=datos["codigo_externo_mp"]).one_or_none()
    if existente is None:
        nueva = Oportunidad(organismo_id=organismo_id, estado="DETECTADA", **datos)
        db.add(nueva)
        return True
    for campo, valor in datos.items():
        if campo != "codigo_externo_mp":
            setattr(existente, campo, valor)
    existente.organismo_id = organismo_id
    return False


def sincronizar_licitaciones_v1(db: Session, client: ChileCompraClient, fecha: date | None = None) -> tuple[int, int]:
    fecha = fecha or date.today()
    respuesta = llamar_con_resiliencia(lambda: client.licitaciones_por_fecha(fecha, estado=TenderStatus.ACTIVE), db=db)
    nuevas = actualizadas = 0
    for tender in respuesta.items:
        creada = _upsert_oportunidad(db, tender_a_oportunidad(tender))
        nuevas += int(creada)
        actualizadas += int(not creada)
    db.commit()
    return nuevas, actualizadas


def sincronizar_compra_agil_v2(db: Session, client: ChileCompraClient) -> tuple[int, int]:
    nuevas = actualizadas = 0
    pagina = 1
    while True:
        respuesta = llamar_con_resiliencia(
            lambda pagina=pagina: client.compra_agil_publicadas(
                regiones=CODIGOS_REGION, pagina=pagina, tamano_pagina=50
            ),
            db=db,
        )
        for resumen in respuesta.items:
            creada = _upsert_oportunidad(db, agile_a_oportunidad(resumen))
            nuevas += int(creada)
            actualizadas += int(not creada)
        db.commit()
        if not respuesta.items or len(respuesta.items) < 50:
            break
        pagina += 1
    return nuevas, actualizadas


def ejecutar_sincronizacion(db: Session | None = None) -> SincronizacionLog:
    propio = db is None
    db = db or SessionLocal()
    log = SincronizacionLog(iniciado_en=datetime.now(UTC), estado="ejecutando")
    db.add(log)
    db.commit()

    errores: list[str] = []
    nuevas_total = actualizadas_total = 0
    regiones_procesadas = len(CODIGOS_REGION)

    with ChileCompraClient() as client:
        try:
            n, a = sincronizar_licitaciones_v1(db, client)
            nuevas_total += n
            actualizadas_total += a
        except AuthenticationError as exc:
            errores.append(f"licitaciones v1: ticket inválido ({exc})")
        except CircuitoAbiertoError as exc:
            errores.append(f"licitaciones v1: {exc}")
        except Exception as exc:
            logger.exception("Fallo sincronizando licitaciones v1")
            errores.append(f"licitaciones v1: {exc}")

        try:
            n, a = sincronizar_compra_agil_v2(db, client)
            nuevas_total += n
            actualizadas_total += a
        except AuthenticationError as exc:
            errores.append(f"compra ágil v2: ticket inválido ({exc})")
        except CircuitoAbiertoError as exc:
            errores.append(f"compra ágil v2: {exc}")
        except Exception as exc:
            logger.exception("Fallo sincronizando Compra Ágil v2")
            errores.append(f"compra ágil v2: {exc}")

    log.finalizado_en = datetime.now(UTC)
    log.regiones_procesadas = regiones_procesadas
    log.oportunidades_nuevas = nuevas_total
    log.oportunidades_actualizadas = actualizadas_total
    log.errores = errores or None
    log.estado = "fallida" if len(errores) >= 2 else ("parcial" if errores else "exitosa")
    db.add(log)
    db.commit()
    db.refresh(log)

    if propio:
        db.close()
    return log


def iniciar_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="America/Santiago")
    scheduler.add_job(
        ejecutar_sincronizacion,
        trigger=IntervalTrigger(hours=settings.mp_sync_interval_horas),
        id="sync_chilecompra",
        replace_existing=True,
    )
    scheduler.start()
    return scheduler


def _main() -> None:
    parser = argparse.ArgumentParser(description="Sincroniza oportunidades desde ChileCompra")
    parser.add_argument("--once", action="store_true", help="Ejecuta una sola corrida y termina")
    args = parser.parse_args()

    if not args.once:
        parser.error("Por ahora solo se soporta --once; el scheduler periódico corre dentro de la app (main.py)")

    logging.basicConfig(level=logging.INFO)
    log = ejecutar_sincronizacion()
    print(
        f"Sincronización {log.estado}: {log.oportunidades_nuevas} nuevas, "
        f"{log.oportunidades_actualizadas} actualizadas, errores={log.errores or []}"
    )


if __name__ == "__main__":
    _main()
