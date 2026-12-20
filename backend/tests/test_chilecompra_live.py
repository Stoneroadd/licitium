from __future__ import annotations

from datetime import date

import pytest

from app.core.config import get_settings

settings = get_settings()


@pytest.mark.live
@pytest.mark.skipif(
    not settings.mp_ticket_configurado,
    reason="Requiere un MP_TICKET válido en backend/.env para probar contra la API real de ChileCompra",
)
def test_licitaciones_por_fecha_responde_con_ticket_real():
    from app.services.chilecompra.client import ChileCompraClient

    with ChileCompraClient() as client:
        respuesta = client.licitaciones_por_fecha(date.today())

    assert respuesta.count >= 0
