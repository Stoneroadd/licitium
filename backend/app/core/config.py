from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dotenv es opcional al importar
    load_dotenv = None

if load_dotenv:
    load_dotenv()


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def _looks_like_placeholder(value: str) -> bool:
    normalized = value.strip().upper()
    return normalized.startswith(("REEMPLAZAR", "CAMBIAR", "ADD_VALID")) or "PLACEHOLDER" in normalized


@dataclass(frozen=True)
class Settings:
    app_name: str
    service_name: str
    version: str
    environment: str
    api_prefix: str
    cors_origins: list[str]

    # Base de datos
    database_url: str

    # ChileCompra
    mp_ticket: str
    mp_sync_interval_horas: int

    # Despliegue serverless (Vercel): sin proceso persistente, el scheduler
    # interno se reemplaza por un Cron de Vercel que llama a un endpoint HTTP.
    is_serverless: bool
    cron_secret: str

    # Seguridad
    secret_key: str
    refresh_secret_key: str
    bcrypt_rounds: int
    password_history_count: int
    access_token_expire_minutes: int
    refresh_token_expire_days: int

    log_level: str

    # Bootstrap del primer usuario admin (solo desarrollo)
    bootstrap_admin_email: str
    bootstrap_admin_password: str
    bootstrap_admin_full_name: str
    allow_local_bootstrap_admin: bool

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def mp_ticket_configurado(self) -> bool:
        return bool(self.mp_ticket) and not _looks_like_placeholder(self.mp_ticket)

    @property
    def production_errors(self) -> list[str]:
        errors: list[str] = []
        if not self.is_production:
            return errors
        demo_values = {
            "SECRET_KEY": "licitium-dev-access-secret",
            "REFRESH_SECRET_KEY": "licitium-dev-refresh-secret",
        }
        if self.secret_key == demo_values["SECRET_KEY"] or _looks_like_placeholder(self.secret_key):
            errors.append("SECRET_KEY usa un valor de desarrollo o placeholder")
        if self.refresh_secret_key == demo_values["REFRESH_SECRET_KEY"] or _looks_like_placeholder(self.refresh_secret_key):
            errors.append("REFRESH_SECRET_KEY usa un valor de desarrollo o placeholder")
        if self.allow_local_bootstrap_admin:
            errors.append("ALLOW_LOCAL_BOOTSTRAP_ADMIN debe ser false en producción")
        if any(o.startswith(("http://localhost", "http://127.0.0.1")) for o in self.cors_origins):
            errors.append("CORS_ORIGINS no debe incluir localhost en producción")
        if self.is_serverless and (not self.cron_secret or _looks_like_placeholder(self.cron_secret)):
            errors.append("CRON_SECRET no está configurado (requerido para proteger /api/sync/cron en Vercel)")
        return errors

    def require_production_safe(self) -> None:
        errors = self.production_errors
        if errors:
            raise RuntimeError("Configuración insegura para producción: " + "; ".join(errors))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    default_cors = "http://localhost:5173,http://127.0.0.1:5173"
    return Settings(
        app_name=os.getenv("LICITIUM_APP_NAME", "Licitium API"),
        service_name=os.getenv("LICITIUM_SERVICE_NAME", "licitium-api"),
        version=os.getenv("LICITIUM_VERSION", "0.1.0"),
        environment=os.getenv("ENVIRONMENT", "development").strip().lower(),
        api_prefix=os.getenv("LICITIUM_API_PREFIX", "/api"),
        cors_origins=_split_csv(os.getenv("CORS_ORIGINS", default_cors)),
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://licitium:licitium@localhost:5432/licitium",
        ),
        mp_ticket=os.getenv("MP_TICKET", ""),
        mp_sync_interval_horas=int(os.getenv("MP_SYNC_INTERVAL_HORAS", "6")),
        is_serverless=os.getenv("VERCEL") == "1",
        cron_secret=os.getenv("CRON_SECRET", ""),
        secret_key=os.getenv("SECRET_KEY", "licitium-dev-access-secret"),
        refresh_secret_key=os.getenv("REFRESH_SECRET_KEY", "licitium-dev-refresh-secret"),
        bcrypt_rounds=int(os.getenv("BCRYPT_ROUNDS", "12")),
        password_history_count=int(os.getenv("PASSWORD_HISTORY_COUNT", "5")),
        access_token_expire_minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")),
        refresh_token_expire_days=int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        bootstrap_admin_email=os.getenv("BOOTSTRAP_ADMIN_EMAIL", ""),
        bootstrap_admin_password=os.getenv("BOOTSTRAP_ADMIN_PASSWORD", ""),
        bootstrap_admin_full_name=os.getenv("BOOTSTRAP_ADMIN_FULL_NAME", "Administrador"),
        allow_local_bootstrap_admin=os.getenv("ALLOW_LOCAL_BOOTSTRAP_ADMIN", "false").lower() == "true",
    )
