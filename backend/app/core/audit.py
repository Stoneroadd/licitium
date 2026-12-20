from __future__ import annotations

import logging
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog, PasswordHistory

logger = logging.getLogger("licitium.audit")

# Nota de alcance: a diferencia de NORTHMINE2, Fase 1 de Licitium no implementa
# revocación de tokens (token_blacklist) ni sesiones activas en vivo — el access
# token simplemente expira en ACCESS_TOKEN_EXPIRE_MINUTES. Las tablas quedan
# definidas en app/models/audit_log.py para no requerir migración si se necesita
# revocación explícita más adelante.


def log_event(
    db: Session,
    *,
    usuario: str = "anon",
    ip: str = "unknown",
    accion: str | None = None,
    resultado: str | None = None,
    metodo: str = "",
    endpoint: str = "",
    status_code: int = 200,
    user_agent: str = "",
    duracion_ms: int = 0,
    detalle: dict | None = None,
) -> None:
    try:
        resolved_action = accion or f"{metodo} {endpoint}".strip()
        resolved_result = resultado or ("ok" if 200 <= int(status_code) < 400 else "error")
        entry = AuditLog(
            timestamp=datetime.now(UTC),
            usuario=usuario[:100],
            ip=ip[:50],
            accion=resolved_action[:120],
            resultado=resolved_result[:40],
            metodo=metodo[:10],
            endpoint=endpoint[:200],
            status_code=status_code,
            user_agent=(user_agent or "")[:200],
            duracion_ms=duracion_ms,
            detalle=detalle or {},
        )
        db.add(entry)
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Fallo al escribir audit log")  # el audit log nunca debe romper la app


def query_audit_log(
    db: Session,
    *,
    limit: int = 100,
    usuario: str | None = None,
    endpoint: str | None = None,
) -> list[AuditLog]:
    query = db.query(AuditLog)
    if usuario:
        query = query.filter(AuditLog.usuario.ilike(f"%{usuario}%"))
    if endpoint:
        query = query.filter(AuditLog.endpoint.ilike(f"%{endpoint}%"))
    return query.order_by(AuditLog.id.desc()).limit(limit).all()


def save_password_history(db: Session, user_id: str, password_hash: str, keep_last: int = 5) -> None:
    db.add(PasswordHistory(user_id=user_id, password_hash=password_hash))
    db.commit()
    ids_a_conservar = (
        db.query(PasswordHistory.id)
        .filter(PasswordHistory.user_id == user_id)
        .order_by(PasswordHistory.id.desc())
        .limit(keep_last)
        .subquery()
    )
    db.query(PasswordHistory).filter(
        PasswordHistory.user_id == user_id,
        PasswordHistory.id.notin_(ids_a_conservar),
    ).delete(synchronize_session=False)
    db.commit()


def check_password_in_history(db: Session, user_id: str, new_password: str) -> bool:
    import bcrypt

    history = (
        db.query(PasswordHistory.password_hash)
        .filter(PasswordHistory.user_id == user_id)
        .order_by(PasswordHistory.id.desc())
        .limit(5)
        .all()
    )
    return any(bcrypt.checkpw(new_password.encode("utf-8"), h.encode("utf-8")) for (h,) in history)
