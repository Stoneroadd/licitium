from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pytest
from chile_public_market_sdk import APIError, AuthenticationError
from chile_public_market_sdk.models import TenderResponse

from app.services.chilecompra.client import ChileCompraClient


def _tender_response_con_extra(**extra) -> TenderResponse:
    """Replica la forma real en que chile_public_market_sdk parsea un error de la
    API v1 (HTTP 200/203 con cuerpo {"Codigo": N, "Mensaje": "..."}): no lanza,
    solo deja el código y el mensaje como campos extra en una respuesta "vacía"."""
    return TenderResponse.model_construct(count=0, items=[], created_at=None, version=None, **extra)


def test_ticket_invalido_se_detecta_aunque_el_sdk_no_lance_excepcion():
    """Regresión: el SDK no lanza AuthenticationError para el error de v1 (confirmado
    contra la API real); nuestro cliente debe detectarlo igual vía model_extra."""
    respuesta_con_error = _tender_response_con_extra(code=203, Mensaje="Ticket no válido.")

    with patch("app.services.chilecompra.client.SyncChilePublicMarketSDK") as sdk_cls:
        sdk_cls.return_value.client.get_tenders.return_value = respuesta_con_error
        client = ChileCompraClient(ticket="cualquiera")

        with pytest.raises(AuthenticationError):
            client.licitaciones_por_fecha(date.today())


def test_otro_codigo_de_error_v1_tambien_se_detecta():
    respuesta_con_error = _tender_response_con_extra(code=10500, Mensaje="Peticiones simultáneas.")

    with patch("app.services.chilecompra.client.SyncChilePublicMarketSDK") as sdk_cls:
        sdk_cls.return_value.client.get_tenders.return_value = respuesta_con_error
        client = ChileCompraClient(ticket="cualquiera")

        with pytest.raises(APIError):
            client.licitaciones_por_fecha(date.today())


def test_respuesta_sin_codigo_de_error_pasa_normal():
    respuesta_normal = _tender_response_con_extra()

    with patch("app.services.chilecompra.client.SyncChilePublicMarketSDK") as sdk_cls:
        sdk_cls.return_value.client.get_tenders.return_value = respuesta_normal
        client = ChileCompraClient(ticket="cualquiera")

        resultado = client.licitaciones_por_fecha(date.today())
        assert resultado.count == 0
