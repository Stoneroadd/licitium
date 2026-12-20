from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Postulacion(Base, TimestampMixin):
    """Vive aquí el gate humano antes de presentar una oferta: la transición
    REVISION_FINAL -> PRESENTADA exige autorizado_por_usuario_id IS NOT NULL.

    Generaliza (sin contradecir) el patrón `on_before_submit` ya probado en
    TITAN Career Agent CLI para postulaciones de empleo.
    """

    __tablename__ = "postulacion"

    id: Mapped[int] = mapped_column(primary_key=True)
    oportunidad_id: Mapped[int] = mapped_column(ForeignKey("oportunidad.id"))
    empresa_id: Mapped[int] = mapped_column(ForeignKey("empresa.id"))

    estado: Mapped[str] = mapped_column(String(40), ForeignKey("estado_catalogo.codigo"))
    fecha_presentacion: Mapped[datetime | None] = mapped_column(nullable=True)
    monto_ofertado: Mapped[float | None] = mapped_column(Numeric(18, 2), nullable=True)

    requiere_autorizacion_presentar: Mapped[bool] = mapped_column(Boolean, default=True)
    autorizado_por_usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"), nullable=True)
    autorizado_en: Mapped[datetime | None] = mapped_column(nullable=True)

    oportunidad: Mapped[Oportunidad] = relationship(back_populates="postulaciones")
    ofertas: Mapped[list[Oferta]] = relationship(back_populates="postulacion")
    presupuestos: Mapped[list[Presupuesto]] = relationship(back_populates="postulacion")
    adjudicaciones: Mapped[list[Adjudicacion]] = relationship(back_populates="postulacion")

    @property
    def autorizada(self) -> bool:
        return self.autorizado_por_usuario_id is not None
