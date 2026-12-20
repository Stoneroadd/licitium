from __future__ import annotations

from sqlalchemy import ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class CriterioEvaluacion(Base, TimestampMixin):
    """Placeholder para el Módulo 3 (motor de calificación/priorización, fase futura)."""

    __tablename__ = "criterio_evaluacion"

    id: Mapped[int] = mapped_column(primary_key=True)
    oportunidad_id: Mapped[int] = mapped_column(ForeignKey("oportunidad.id"))
    nombre: Mapped[str] = mapped_column(String(300))
    ponderacion_pct: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)

    oportunidad: Mapped[Oportunidad] = relationship(back_populates="criterios_evaluacion")
