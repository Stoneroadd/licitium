from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class OrganismoComprador(Base, TimestampMixin):
    """Organismo del Estado que compra en Mercado Público, normalizado desde ChileCompra."""

    __tablename__ = "organismo_comprador"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo_organismo: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    nombre: Mapped[str] = mapped_column(String(300))
    region: Mapped[int | None] = mapped_column(Integer, nullable=True)

    oportunidades: Mapped[list[Oportunidad]] = relationship(back_populates="organismo")
