from __future__ import annotations

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Presupuesto(Base, TimestampMixin):
    """Placeholder para el Módulo 6 (presupuestos e inteligencia financiera, fase futura)."""

    __tablename__ = "presupuesto"

    id: Mapped[int] = mapped_column(primary_key=True)
    postulacion_id: Mapped[int] = mapped_column(ForeignKey("postulacion.id"))
    item: Mapped[str] = mapped_column(String(300))
    monto: Mapped[float] = mapped_column(Numeric(18, 2))
    moneda: Mapped[str] = mapped_column(String(10), default="CLP")

    postulacion: Mapped[Postulacion] = relationship(back_populates="presupuestos")
