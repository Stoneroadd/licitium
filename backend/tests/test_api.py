from __future__ import annotations


def test_health_no_requiere_auth(client):
    respuesta = client.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json()["status"] == "ok"


def test_radar_requiere_autenticacion(client):
    respuesta = client.get("/api/radar")
    assert respuesta.status_code == 401


def test_sync_cron_sin_secreto_rechaza(client):
    respuesta = client.get("/api/sync/cron")
    assert respuesta.status_code == 401


def test_sync_cron_con_secreto_incorrecto_rechaza(client, monkeypatch):
    import types

    import app.api.routers.sync as sync_router

    # settings es un dataclass frozen; se reemplaza el binding del módulo en vez
    # de mutar la instancia.
    monkeypatch.setattr(sync_router, "settings", types.SimpleNamespace(cron_secret="el-secreto-real"))
    respuesta = client.get("/api/sync/cron", headers={"Authorization": "Bearer secreto-incorrecto"})
    assert respuesta.status_code == 401


def test_login_y_dashboard_flujo_completo(client, usuario_admin):
    respuesta_login = client.post(
        "/api/auth/login",
        json={"email": "admin@test.licitium.cl", "password": "password-de-prueba"},
    )
    assert respuesta_login.status_code == 200
    token = respuesta_login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    respuesta_yo = client.get("/api/auth/yo", headers=headers)
    assert respuesta_yo.status_code == 200
    assert respuesta_yo.json()["email"] == "admin@test.licitium.cl"

    respuesta_dashboard = client.get("/api/dashboard/resumen", headers=headers)
    assert respuesta_dashboard.status_code == 200
    cuerpo = respuesta_dashboard.json()
    assert cuerpo["total_regiones"] == 16

    respuesta_radar = client.get("/api/radar", headers=headers)
    assert respuesta_radar.status_code == 200
    assert respuesta_radar.json() == []


def test_login_con_password_incorrecta_falla(client, usuario_admin):
    respuesta = client.post(
        "/api/auth/login",
        json={"email": "admin@test.licitium.cl", "password": "incorrecta"},
    )
    assert respuesta.status_code == 401


def test_transicion_de_estado_invalida_devuelve_400(client, usuario_admin, db_session):
    from app.models.oportunidad import Oportunidad

    oportunidad = Oportunidad(
        codigo_externo_mp="API-TEST-1",
        nombre="Licitación de prueba",
        tipo="licitacion",
        fuente="v1_licitacion",
        estado="DETECTADA",
    )
    db_session.add(oportunidad)
    db_session.commit()
    db_session.refresh(oportunidad)

    token = client.post(
        "/api/auth/login",
        json={"email": "admin@test.licitium.cl", "password": "password-de-prueba"},
    ).json()["access_token"]

    respuesta = client.patch(
        f"/api/oportunidades/{oportunidad.id}/estado",
        json={"estado_nuevo": "ADJUDICADA"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert respuesta.status_code == 400
