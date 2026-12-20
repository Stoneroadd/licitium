from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class Usuario(Base, TimestampMixin):
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(primary_key=True)
    empresa_id: Mapped[int] = mapped_column(ForeignKey("empresa.id"))
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    nombre_completo: Mapped[str] = mapped_column(String(200))
    rol: Mapped[str] = mapped_column(String(40), default="analista")
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    empresa: Mapped[Empresa] = relationship(back_populates="usuarios")
