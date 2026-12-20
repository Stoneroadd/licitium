from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AuditLog(Base):
    """Migrado del sqlite3 crudo de NORTHMINE2 (app/core/audit.py) a una tabla
    Postgres vía SQLAlchemy — mismo esquema de columnas."""

    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    usuario: Mapped[str] = mapped_column(String(100), default="anon", index=True)
    ip: Mapped[str] = mapped_column(String(50), default="unknown")
    accion: Mapped[str | None] = mapped_column(String(120), nullable=True)
    resultado: Mapped[str | None] = mapped_column(String(40), nullable=True)
    metodo: Mapped[str] = mapped_column(String(10), default="")
    endpoint: Mapped[str] = mapped_column(String(200), default="", index=True)
    status_code: Mapped[int] = mapped_column(Integer, default=200)
    user_agent: Mapped[str] = mapped_column(String(200), default="")
    duracion_ms: Mapped[int] = mapped_column(Integer, default=0)
    detalle: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class TokenBlacklist(Base):
    __tablename__ = "token_blacklist"

    id: Mapped[int] = mapped_column(primary_key=True)
    token: Mapped[str] = mapped_column(String(500), unique=True, index=True)
    user_id: Mapped[str] = mapped_column(String(100))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    revoked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PasswordHistory(Base):
    __tablename__ = "password_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(String(100), index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ActiveSession(Base):
    __tablename__ = "active_session"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(100), index=True)
    token: Mapped[str] = mapped_column(String(500), index=True)
    ip: Mapped[str | None] = mapped_column(String(50), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(200), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    ultima_actividad: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
