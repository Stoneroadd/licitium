from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ResumenDashboard(BaseModel):
    oportunidades_detectadas_30d: int
    desglose_por_estado: dict[str, int]
    cierres_proximos_7d: int
    monto_en_evaluacion_preparacion: float
    postulaciones_pendientes_autorizacion: int
    ultima_sincronizacion: datetime | None
    ultima_sincronizacion_estado: str | None
    cobertura_regional: int
    total_regiones: int
