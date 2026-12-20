from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import JSON, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Oportunidad(Base, TimestampMixin):
    """Modelo unificado de una oportunidad de licitación/orden/Compra Ágil,
    independiente de la fuente (v1 licitaciones o v2 Compra Ágil)."""

    __tablename__ = "oportunidad"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo_externo_mp: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    nombre: Mapped[str] = mapped_column(String(500))
    tipo: Mapped[str] = mapped_column(String(40))  # "licitacion" | "compra_agil"
    fuente: Mapped[str] = mapped_column(String(20))  # "v1_licitacion" | "v2_compra_agil"

    organismo_id: Mapped[int | None] = mapped_column(ForeignKey("organismo_comprador.id"), nullable=True)
    region: Mapped[int | None] = mapped_column(nullable=True)

    monto_estimado: Mapped[float | None] = mapped_column(Numeric(18, 2), nullable=True)
    moneda: Mapped[str | None] = mapped_column(String(10), nullable=True)

    fecha_publicacion: Mapped[date | None] = mapped_column(nullable=True)
    fecha_cierre: Mapped[datetime | None] = mapped_column(nullable=True)

    unspsc_codigos: Mapped[list | None] = mapped_column(JSON, nullable=True)

    estado: Mapped[str] = mapped_column(String(40), ForeignKey("estado_catalogo.codigo"), default="DETECTADA")

    raw_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    organismo: Mapped[OrganismoComprador] = relationship(back_populates="oportunidades")
    historial_estados: Mapped[list[HistorialEstadoOportunidad]] = relationship(
        back_populates="oportunidad", order_by="HistorialEstadoOportunidad.fecha"
    )
    postulaciones: Mapped[list[Postulacion]] = relationship(back_populates="oportunidad")
    requisitos: Mapped[list[Requisito]] = relationship(back_populates="oportunidad")
    criterios_evaluacion: Mapped[list[CriterioEvaluacion]] = relationship(back_populates="oportunidad")
    documentos: Mapped[list[Documento]] = relationship(back_populates="oportunidad")


class HistorialEstadoOportunidad(Base):
    """Auditoría de cada transición de estado. El campo de autorización humana para
    transiciones críticas vive aquí (trazable por transición), no como columna suelta
    en Oportunidad."""

    __tablename__ = "historial_estado_oportunidad"

    id: Mapped[int] = mapped_column(primary_key=True)
    oportunidad_id: Mapped[int] = mapped_column(ForeignKey("oportunidad.id"))
    estado_anterior: Mapped[str | None] = mapped_column(String(40), nullable=True)
    estado_nuevo: Mapped[str] = mapped_column(String(40))
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"), nullable=True)
    autorizado_por_usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"), nullable=True)
    fecha: Mapped[datetime] = mapped_column()
    comentario: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    oportunidad: Mapped[Oportunidad] = relationship(back_populates="historial_estados")
