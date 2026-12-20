from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Requisito(Base, TimestampMixin):
    """Placeholder para el Módulo 5 (análisis inteligente de bases, fase futura).

    Se puebla a partir del procesamiento de documentos con DocuDino RAG. Vacío
    de lógica en Fase 1, pero con FK estable a Oportunidad.
    """

    __tablename__ = "requisito"

    id: Mapped[int] = mapped_column(primary_key=True)
    oportunidad_id: Mapped[int] = mapped_column(ForeignKey("oportunidad.id"))
    descripcion: Mapped[str] = mapped_column(Text)
    tipo: Mapped[str | None] = mapped_column(String(40), nullable=True)  # administrativo | tecnico | economico
    obligatorio: Mapped[bool] = mapped_column(Boolean, default=True)
    documento_id: Mapped[int | None] = mapped_column(ForeignKey("documento.id"), nullable=True)

    oportunidad: Mapped[Oportunidad] = relationship(back_populates="requisitos")
