from __future__ import annotations

from datetime import date
from typing import Self

from chile_public_market_sdk import AuthenticationError, SyncChilePublicMarketSDK
from chile_public_market_sdk.core.enums import AgilePurchaseStatus, TenderStatus
from chile_public_market_sdk.models import AgilePurchasePage, TenderResponse

from app.core.config import get_settings

settings = get_settings()

# La API v1 de ChileCompra señala errores (ticket inválido, cuota agotada, parámetros
# incorrectos) con un cuerpo {"Codigo": N, "Mensaje": "..."} incluso con HTTP 200/203,
# no con un status HTTP de error. chile_public_market_sdk no lo modela como campo ni
# lanza excepción: lo deja en model_extra y devuelve count=0/items=[] como si fuera una
# respuesta vacía válida. Verificado contra la API real: con un ticket inválido,
# TenderResponse.model_extra == {"code": 203, "Mensaje": "Ticket no válido."}.
_CODIGO_TICKET_INVALIDO = 203


def _asegurar_sin_error_v1(respuesta: TenderResponse) -> TenderResponse:
    codigo = respuesta.model_extra.get("code") if respuesta.model_extra else None
    if codigo == _CODIGO_TICKET_INVALIDO:
        mensaje = respuesta.model_extra.get("Mensaje", "Ticket no válido.")
        raise AuthenticationError(mensaje, status_code=203, code=str(codigo))
    if codigo is not None:
        # Otros códigos de error documentados (cuota agotada, parámetros) no deben
        # interpretarse como "cero licitaciones hoy".
        from chile_public_market_sdk import APIError

        mensaje = respuesta.model_extra.get("Mensaje", "Error no identificado de la API v1")
        raise APIError(mensaje, status_code=200, code=str(codigo))
    return respuesta


class ChileCompraClient:
    """Wrapper delgado sobre chile_public_market_sdk. Sin lógica de negocio: solo
    tipado y acceso directo a las dos APIs oficiales (v1 licitaciones, v2 Compra Ágil).

    La resiliencia (cuota, reintentos, circuit breaker) vive en resiliencia.py,
    como decoradores alrededor de estos métodos — no aquí.
    """

    def __init__(self, ticket: str | None = None) -> None:
        self._sdk = SyncChilePublicMarketSDK(ticket=ticket or settings.mp_ticket)

    def licitaciones_por_fecha(self, fecha: date, estado: TenderStatus | str = TenderStatus.ACTIVE) -> TenderResponse:
        return _asegurar_sin_error_v1(self._sdk.client.get_tenders(date=fecha, status=estado))

    def licitacion_por_codigo(self, codigo: str) -> TenderResponse:
        return _asegurar_sin_error_v1(self._sdk.client.get_tenders(code=codigo))

    def compra_agil_publicadas(
        self,
        *,
        regiones: list[int] | None = None,
        estado: AgilePurchaseStatus | str = AgilePurchaseStatus.PUBLISHED,
        pagina: int = 1,
        tamano_pagina: int = 50,
    ) -> AgilePurchasePage:
        return self._sdk.client.get_agile_purchases(
            regions=regiones,
            statuses=[estado],
            page_number=pagina,
            page_size=tamano_pagina,
        )

    def compra_agil_detalle(self, codigo: str):
        return self._sdk.client.get_agile_purchase(code=codigo)

    def close(self) -> None:
        self._sdk.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc) -> None:
        self.close()
