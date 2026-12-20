from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.regiones import CODIGOS_REGION
from app.models.oportunidad import Oportunidad
from app.models.postulacion import Postulacion
from app.models.sincronizacion import SincronizacionLog
from app.schemas.dashboard import ResumenDashboard

ESTADOS_ACTIVOS_PREPARACION = (
    "EN_EVALUACION",
    "SELECCIONADA",
    "PREPARACION_DOCUMENTAL",
    "PREPARACION_TECNICA",
    "PREPARACION_ECONOMICA",
)


def calcular_resumen(db: Session) -> ResumenDashboard:
    ahora = datetime.now(UTC)
    hace_30d = ahora - timedelta(days=30)
    en_7d = ahora + timedelta(days=7)

    detectadas_30d = db.scalar(
        select(func.count(Oportunidad.id)).where(Oportunidad.creado_en >= hace_30d)
    ) or 0

    desglose_rows = db.execute(
        select(Oportunidad.estado, func.count(Oportunidad.id)).group_by(Oportunidad.estado)
    ).all()
    desglose = {estado: cantidad for estado, cantidad in desglose_rows}

    cierres_7d = db.scalar(
        select(func.count(Oportunidad.id)).where(
            Oportunidad.fecha_cierre.is_not(None),
            Oportunidad.fecha_cierre.between(ahora, en_7d),
        )
    ) or 0

    monto_en_proceso = db.scalar(
        select(func.coalesce(func.sum(Oportunidad.monto_estimado), 0)).where(
            Oportunidad.estado.in_(ESTADOS_ACTIVOS_PREPARACION)
        )
    ) or 0

    pendientes_autorizacion = db.scalar(
        select(func.count(Postulacion.id)).where(
            Postulacion.estado == "REVISION_FINAL",
            Postulacion.autorizado_por_usuario_id.is_(None),
        )
    ) or 0

    ultimo_sync = db.execute(
        select(SincronizacionLog).order_by(SincronizacionLog.id.desc()).limit(1)
    ).scalar_one_or_none()

    cobertura = db.scalar(
        select(func.count(func.distinct(Oportunidad.region))).where(Oportunidad.region.is_not(None))
    ) or 0

    return ResumenDashboard(
        oportunidades_detectadas_30d=detectadas_30d,
        desglose_por_estado=desglose,
        cierres_proximos_7d=cierres_7d,
        monto_en_evaluacion_preparacion=float(monto_en_proceso),
        postulaciones_pendientes_autorizacion=pendientes_autorizacion,
        ultima_sincronizacion=ultimo_sync.finalizado_en if ultimo_sync else None,
        ultima_sincronizacion_estado=ultimo_sync.estado if ultimo_sync else None,
        cobertura_regional=cobertura,
        total_regiones=len(CODIGOS_REGION),
    )
