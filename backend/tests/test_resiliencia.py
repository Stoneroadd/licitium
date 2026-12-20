from __future__ import annotations

import pytest
from chile_public_market_sdk import AuthenticationError, RateLimitError

from app.services.chilecompra import resiliencia


@pytest.fixture(autouse=True)
def _backoff_rapido(monkeypatch):
    # Evita que los tests esperen segundos reales de backoff exponencial.
    monkeypatch.setattr(resiliencia, "ESPERA_BASE_SEGUNDOS", 0.001)
    monkeypatch.setattr(resiliencia, "_circuito", resiliencia._EstadoCircuito())


def test_reintenta_ante_rate_limit_y_termina_exitoso(db_session):
    intentos = {"n": 0}

    def fn():
        intentos["n"] += 1
        if intentos["n"] < 3:
            raise RateLimitError("10500 peticiones simultáneas", status_code=429)
        return "ok"

    resultado = resiliencia.llamar_con_resiliencia(fn, db=db_session)

    assert resultado == "ok"
    assert intentos["n"] == 3
    assert resiliencia.cuota_usada_hoy(db_session) == 1  # solo cuenta el intento que tuvo éxito


def test_no_reintenta_ante_ticket_invalido():
    intentos = {"n": 0}

    def fn():
        intentos["n"] += 1
        raise AuthenticationError("Ticket no válido.", status_code=200, code="203")

    with pytest.raises(AuthenticationError):
        resiliencia.llamar_con_resiliencia(fn)

    assert intentos["n"] == 1  # nunca reintenta ante un ticket inválido


def test_circuito_se_abre_tras_fallas_consecutivas():
    def fn():
        raise RateLimitError("caída persistente", status_code=429)

    for _ in range(resiliencia.UMBRAL_CIRCUITO):
        with pytest.raises(RateLimitError):
            # MAX_INTENTOS reintentos agotados cuentan como 1 falla para el circuito
            # (la falla se registra una vez por llamada a llamar_con_resiliencia).
            resiliencia.llamar_con_resiliencia(fn)

    with pytest.raises(resiliencia.CircuitoAbiertoError):
        resiliencia.llamar_con_resiliencia(fn)
