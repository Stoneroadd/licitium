from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import hash_password
from app.models.empresa import Empresa
from app.models.usuario import Usuario
from app.services.maquina_estados import sembrar_catalogo_estados


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = TestingSessionLocal()
    sembrar_catalogo_estados(session)
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def empresa(db_session):
    empresa = Empresa(razon_social="NORTHMINE HUB INTELLIGENCE SpA", rut="76.000.000-0")
    db_session.add(empresa)
    db_session.commit()
    db_session.refresh(empresa)
    return empresa


@pytest.fixture()
def usuario_admin(db_session, empresa):
    usuario = Usuario(
        empresa_id=empresa.id,
        email="admin@test.licitium.cl",
        password_hash=hash_password("password-de-prueba"),
        nombre_completo="Admin de Prueba",
        rol="admin",
    )
    db_session.add(usuario)
    db_session.commit()
    db_session.refresh(usuario)
    return usuario


@pytest.fixture()
def client(db_session, monkeypatch):
    from fastapi.testclient import TestClient

    import app.main as main_module

    # La app real sembraría datos iniciales contra la base de datos configurada en
    # .env (DATABASE_URL) al arrancar el lifespan. En tests eso ensuciaría esa base
    # real en vez de la sesión en memoria de arriba, así que se anula aquí.
    monkeypatch.setattr(main_module, "sembrar_datos_iniciales", lambda db: None)

    def _override_get_db():
        yield db_session

    main_module.app.dependency_overrides[get_db] = _override_get_db
    with TestClient(main_module.app) as test_client:
        yield test_client
    main_module.app.dependency_overrides.clear()
