from __future__ import annotations

from datetime import date

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Contrato(Base, TimestampMixin):
    """Placeholder para el Módulo 11 (gestión postadjudicación, fase futura)."""

    __tablename__ = "contrato"

    id: Mapped[int] = mapped_column(primary_key=True)
    adjudicacion_id: Mapped[int] = mapped_column(ForeignKey("adjudicacion.id"), unique=True)
    numero_contrato: Mapped[str | None] = mapped_column(String(100), nullable=True)
    fecha_inicio: Mapped[date | None] = mapped_column(nullable=True)
    fecha_termino: Mapped[date | None] = mapped_column(nullable=True)
    monto_total: Mapped[float | None] = mapped_column(Numeric(18, 2), nullable=True)

    adjudicacion: Mapped[Adjudicacion] = relationship(back_populates="contrato")
    entregables: Mapped[list[Entregable]] = relationship(back_populates="contrato")
    facturas: Mapped[list[Factura]] = relationship(back_populates="contrato")
