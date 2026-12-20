from __future__ import annotations

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Oferta(Base, TimestampMixin):
    """Placeholder para el Módulo 8 (generador de propuestas, fase futura)."""

    __tablename__ = "oferta"

    id: Mapped[int] = mapped_column(primary_key=True)
    postulacion_id: Mapped[int] = mapped_column(ForeignKey("postulacion.id"))
    tipo: Mapped[str | None] = mapped_column(String(40), nullable=True)  # tecnica | economica | administrativa
    documento_id: Mapped[int | None] = mapped_column(ForeignKey("documento.id"), nullable=True)
    version: Mapped[int] = mapped_column(default=1)

    postulacion: Mapped[Postulacion] = relationship(back_populates="ofertas")
