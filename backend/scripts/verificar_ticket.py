"""Verifica en vivo que MP_TICKET sea válido contra la API real de ChileCompra.

No simula ni da por buena la conexión: si la API responde con un ticket inválido
(código 203) u otro error, este script falla explícitamente con ese mensaje.

Uso: uv run python scripts/verificar_ticket.py
"""

from __future__ import annotations

import sys
from datetime import date

from chile_public_market_sdk import AuthenticationError, ChilePublicMarketError

sys.path.insert(0, "..")  # permite ejecutar desde backend/ sin instalar el paquete

from app.core.config import get_settings
from app.services.chilecompra.client import ChileCompraClient


def main() -> int:
    settings = get_settings()
    if not settings.mp_ticket_configurado:
        print("FALLO: MP_TICKET no está configurado (o sigue con el valor de ejemplo) en backend/.env")
        return 2

    print(f"Probando conexión con ChileCompra usando el ticket configurado (fecha {date.today()})...")
    try:
        with ChileCompraClient() as client:
            respuesta = client.licitaciones_por_fecha(date.today())
    except AuthenticationError as exc:
        print(f"FALLO: ticket inválido según la API de ChileCompra -> {exc}")
        return 1
    except ChilePublicMarketError as exc:
        print(f"FALLO: la API de ChileCompra devolvió un error -> {exc}")
        return 1

    print(f"OK: la API respondió {respuesta.count} licitaciones activas para hoy.")
    if respuesta.items:
        primero = respuesta.items[0]
        print(f"Ejemplo: {primero.external_code} — {primero.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
