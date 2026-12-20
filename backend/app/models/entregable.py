from __future__ import annotations

from datetime import date

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Entregable(Base, TimestampMixin):
    """Placeholder para el Módulo 11 (gestión postadjudicación, fase futura)."""

    __tablename__ = "entregable"

    id: Mapped[int] = mapped_column(primary_key=True)
    contrato_id: Mapped[int] = mapped_column(ForeignKey("contrato.id"))
    descripcion: Mapped[str] = mapped_column(Text)
    fecha_comprometida: Mapped[date | None] = mapped_column(nullable=True)
    fecha_entrega_real: Mapped[date | None] = mapped_column(nullable=True)
    estado: Mapped[str | None] = mapped_column(String(40), nullable=True)

    contrato: Mapped[Contrato] = relationship(back_populates="entregables")
