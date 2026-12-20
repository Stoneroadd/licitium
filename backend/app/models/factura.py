from __future__ import annotations

from datetime import date

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Factura(Base, TimestampMixin):
    """Placeholder para el Módulo 11 (gestión postadjudicación, fase futura)."""

    __tablename__ = "factura"

    id: Mapped[int] = mapped_column(primary_key=True)
    contrato_id: Mapped[int] = mapped_column(ForeignKey("contrato.id"))
    numero_factura: Mapped[str | None] = mapped_column(String(100), nullable=True)
    monto: Mapped[float | None] = mapped_column(Numeric(18, 2), nullable=True)
    fecha_emision: Mapped[date | None] = mapped_column(nullable=True)
    estado_pago: Mapped[str | None] = mapped_column(String(40), nullable=True)

    contrato: Mapped[Contrato] = relationship(back_populates="facturas")
    pagos: Mapped[list[Pago]] = relationship(back_populates="factura")
