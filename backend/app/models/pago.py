from __future__ import annotations

from datetime import date

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Pago(Base, TimestampMixin):
    """Placeholder para el Módulo 11 (gestión postadjudicación, fase futura)."""

    __tablename__ = "pago"

    id: Mapped[int] = mapped_column(primary_key=True)
    factura_id: Mapped[int] = mapped_column(ForeignKey("factura.id"))
    monto: Mapped[float | None] = mapped_column(Numeric(18, 2), nullable=True)
    fecha_pago: Mapped[date | None] = mapped_column(nullable=True)
    medio_pago: Mapped[str | None] = mapped_column(String(60), nullable=True)

    factura: Mapped[Factura] = relationship(back_populates="pagos")
