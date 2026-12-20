from __future__ import annotations

from datetime import date

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Adjudicacion(Base, TimestampMixin):
    """Placeholder para el Módulo 9 (gestión de postulaciones, fase futura)."""

    __tablename__ = "adjudicacion"

    id: Mapped[int] = mapped_column(primary_key=True)
    oportunidad_id: Mapped[int] = mapped_column(ForeignKey("oportunidad.id"))
    postulacion_id: Mapped[int | None] = mapped_column(ForeignKey("postulacion.id"), nullable=True)
    monto_adjudicado: Mapped[float | None] = mapped_column(Numeric(18, 2), nullable=True)
    fecha_adjudicacion: Mapped[date | None] = mapped_column(nullable=True)
    resultado: Mapped[str | None] = mapped_column(String(40), nullable=True)  # adjudicada | no_adjudicada

    postulacion: Mapped[Postulacion] = relationship(back_populates="adjudicaciones")
    contrato: Mapped[Contrato | None] = relationship(back_populates="adjudicacion", uselist=False)
