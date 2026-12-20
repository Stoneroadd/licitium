from __future__ import annotations

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Documento(Base, TimestampMixin):
    """Placeholder para el expediente documental y el Módulo 5 (análisis de bases,
    ingesta vía DocuDino RAG en fase futura)."""

    __tablename__ = "documento"

    id: Mapped[int] = mapped_column(primary_key=True)
    empresa_id: Mapped[int] = mapped_column(ForeignKey("empresa.id"))
    oportunidad_id: Mapped[int | None] = mapped_column(ForeignKey("oportunidad.id"), nullable=True)
    tipo: Mapped[str | None] = mapped_column(String(60), nullable=True)
    nombre_archivo: Mapped[str] = mapped_column(String(400))
    ruta_almacenamiento: Mapped[str] = mapped_column(String(600))
    hash_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    version: Mapped[int] = mapped_column(default=1)
    subido_por: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"), nullable=True)

    oportunidad: Mapped[Oportunidad] = relationship(back_populates="documentos")
