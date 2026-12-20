from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import JSON, Date, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class SincronizacionLog(Base):
    """Registro de cada corrida del job de sincronización con ChileCompra."""

    __tablename__ = "sincronizacion_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    iniciado_en: Mapped[datetime] = mapped_column()
    finalizado_en: Mapped[datetime | None] = mapped_column(nullable=True)
    regiones_procesadas: Mapped[int] = mapped_column(Integer, default=0)
    oportunidades_nuevas: Mapped[int] = mapped_column(Integer, default=0)
    oportunidades_actualizadas: Mapped[int] = mapped_column(Integer, default=0)
    errores: Mapped[list | None] = mapped_column(JSON, nullable=True)
    estado: Mapped[str] = mapped_column(String(20), default="ejecutando")  # ejecutando|exitosa|parcial|fallida


class CuotaApiUso(Base):
    """Contador diario de llamadas a la API de ChileCompra, para no exceder el límite del ticket."""

    __tablename__ = "cuota_api_uso"

    fecha: Mapped[date] = mapped_column(Date, primary_key=True)
    llamadas_realizadas: Mapped[int] = mapped_column(Integer, default=0)
