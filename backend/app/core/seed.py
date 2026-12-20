from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.models.empresa import Empresa
from app.models.usuario import Usuario
from app.services.maquina_estados import sembrar_catalogo_estados

logger = logging.getLogger("licitium.seed")
settings = get_settings()


def sembrar_datos_iniciales(db: Session) -> None:
    sembrar_catalogo_estados(db)

    empresa = db.query(Empresa).first()
    if empresa is None:
        empresa = Empresa(
            razon_social="NORTHMINE HUB INTELLIGENCE SpA",
            rut="SIN-RUT-CONFIGURADO",
            giro="Consultoría informática, servicios TI, portales web",
        )
        db.add(empresa)
        db.commit()
        db.refresh(empresa)
        logger.info("Empresa inicial creada: %s", empresa.razon_social)

    if settings.allow_local_bootstrap_admin and settings.bootstrap_admin_email and settings.bootstrap_admin_password:
        existe = db.query(Usuario).filter_by(email=settings.bootstrap_admin_email).one_or_none()
        if existe is None:
            admin = Usuario(
                empresa_id=empresa.id,
                email=settings.bootstrap_admin_email,
                password_hash=hash_password(settings.bootstrap_admin_password),
                nombre_completo=settings.bootstrap_admin_full_name,
                rol="admin",
            )
            db.add(admin)
            db.commit()
            logger.info("Usuario admin de arranque creado: %s", admin.email)
