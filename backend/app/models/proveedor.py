from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin


class Proveedor(Base, TimestampMixin):
    """Placeholder para inteligencia competitiva (Módulo 7, fase futura). Tabla creada
    desde Fase 1 para no requerir migraciones destructivas más adelante."""

    __tablename__ = "proveedor"

    id: Mapped[int] = mapped_column(primary_key=True)
    rut: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    razon_social: Mapped[str] = mapped_column(String(300))
