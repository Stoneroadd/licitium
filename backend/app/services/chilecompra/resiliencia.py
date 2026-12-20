from __future__ import annotations

import logging
import time
from collections.abc import Callable
from datetime import date

from chile_public_market_sdk import (
    AuthenticationError,
    NetworkError,
    RateLimitError,
    RequestTimeoutError,
)
from sqlalchemy.orm import Session
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

from app.models.sincronizacion import CuotaApiUso

logger = logging.getLogger("licitium.chilecompra")

MAX_INTENTOS = 5
ESPERA_BASE_SEGUNDOS = 2
UMBRAL_CIRCUITO = 10  # fallas consecutivas antes de abrir el circuito
ENFRIAMIENTO_CIRCUITO_SEGUNDOS = 60


class CircuitoAbiertoError(Exception):
    """El circuito está abierto: se evita golpear una API que viene fallando seguido."""


class _EstadoCircuito:
    """Estado del circuit breaker en memoria del proceso (simple, un solo cliente activo por Fase 1)."""

    def __init__(self) -> None:
        self.fallas_consecutivas = 0
        self.abierto_hasta: float | None = None

    def registrar_falla(self) -> None:
        self.fallas_consecutivas += 1
        if self.fallas_consecutivas >= UMBRAL_CIRCUITO:
            self.abierto_hasta = time.monotonic() + ENFRIAMIENTO_CIRCUITO_SEGUNDOS
            logger.warning(
                "Circuito abierto tras %s fallas consecutivas, hasta %.0fs",
                self.fallas_consecutivas,
                ENFRIAMIENTO_CIRCUITO_SEGUNDOS,
            )

    def registrar_exito(self) -> None:
        self.fallas_consecutivas = 0
        self.abierto_hasta = None

    def esta_abierto(self) -> bool:
        if self.abierto_hasta is None:
            return False
        if time.monotonic() >= self.abierto_hasta:
            # semiabierto: deja pasar la siguiente consulta como sonda
            self.abierto_hasta = None
            return False
        return True


_circuito = _EstadoCircuito()


def _es_error_reintentable(exc: BaseException) -> bool:
    # Nunca reintenta ante ticket inválido (AuthenticationError) ni ante errores
    # de parámetros (otros APIError no cubiertos por RateLimitError).
    return isinstance(exc, (RateLimitError, NetworkError, RequestTimeoutError))


def incrementar_cuota(db: Session, llamadas: int = 1) -> int:
    hoy = date.today()
    registro = db.get(CuotaApiUso, hoy)
    if registro is None:
        registro = CuotaApiUso(fecha=hoy, llamadas_realizadas=0)
        db.add(registro)
    registro.llamadas_realizadas += llamadas
    db.commit()
    return registro.llamadas_realizadas


def cuota_usada_hoy(db: Session) -> int:
    registro = db.get(CuotaApiUso, date.today())
    return registro.llamadas_realizadas if registro else 0


def llamar_con_resiliencia[T](fn: Callable[[], T], *, db: Session | None = None) -> T:
    """Envuelve una llamada al SDK de ChileCompra con circuit breaker, cuota y
    reintentos con backoff exponencial + jitter. No reintenta ante ticket inválido
    (AuthenticationError, código 203) ni ante errores de parámetros."""

    if _circuito.esta_abierto():
        raise CircuitoAbiertoError(
            f"Circuito abierto tras {UMBRAL_CIRCUITO} fallas consecutivas; "
            f"se reintentará automáticamente tras el enfriamiento."
        )

    @retry(
        reraise=True,
        stop=stop_after_attempt(MAX_INTENTOS),
        wait=wait_exponential_jitter(multiplier=ESPERA_BASE_SEGUNDOS, max=ESPERA_BASE_SEGUNDOS * 16),
        retry=retry_if_exception_type((RateLimitError, NetworkError, RequestTimeoutError)),
    )
    def _ejecutar() -> T:
        return fn()

    try:
        resultado = _ejecutar()
    except AuthenticationError:
        _circuito.registrar_exito()  # la API respondió (aunque con ticket inválido): no es una caída de servicio
        raise
    except Exception as exc:
        if _es_error_reintentable(exc):
            _circuito.registrar_falla()
        raise
    else:
        _circuito.registrar_exito()
        if db is not None:
            incrementar_cuota(db)
        return resultado
