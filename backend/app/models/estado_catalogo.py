from __future__ import annotations

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class EstadoCatalogo(Base):
    """Catálogo de estados posibles de una Oportunidad/Postulación.

    Se modela como tabla (no ENUM nativo de Postgres) para poder agregar estados
    nuevos en fases futuras con un INSERT en vez de ALTER TYPE.
    """

    __tablename__ = "estado_catalogo"

    codigo: Mapped[str] = mapped_column(String(40), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    es_terminal: Mapped[bool] = mapped_column(Boolean, default=False)
    orden: Mapped[int] = mapped_column(default=0)
