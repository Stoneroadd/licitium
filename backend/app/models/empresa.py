from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Empresa(Base, TimestampMixin):
    """La empresa que opera la plataforma (NORTHMINE HUB INTELLIGENCE SpA en Fase 1).

    Multi-tenant futuro: en Fase 1 solo existe una fila.
    """

    __tablename__ = "empresa"

    id: Mapped[int] = mapped_column(primary_key=True)
    razon_social: Mapped[str] = mapped_column(String(200))
    rut: Mapped[str] = mapped_column(String(20), unique=True)
    giro: Mapped[str | None] = mapped_column(String(300), nullable=True)
    region_base: Mapped[int | None] = mapped_column(nullable=True)

    usuarios: Mapped[list[Usuario]] = relationship(back_populates="empresa")
