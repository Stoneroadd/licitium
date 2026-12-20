from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core import brute_force
from app.core.database import get_db
from app.core.rate_limit import limiter
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_password,
    verify_refresh_token,
)
from app.models.usuario import Usuario
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    TokenResponse,
    UsuarioResponse,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def login(request: Request, body: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    ip = request.client.host if request.client else "unknown"
    bloqueado, segundos = brute_force.is_blocked(ip)
    if bloqueado:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Demasiados intentos fallidos. Intenta de nuevo en {segundos}s.",
        )

    usuario = db.query(Usuario).filter_by(email=body.email).one_or_none()
    if usuario is None or not usuario.activo or not verify_password(body.password, usuario.password_hash):
        brute_force.record_failure(ip)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")

    brute_force.record_success(ip)
    claims = {"sub": str(usuario.id), "email": usuario.email, "rol": usuario.rol}
    return TokenResponse(access_token=create_access_token(claims), refresh_token=create_refresh_token(claims))


@router.post("/refresh", response_model=TokenResponse)
@limiter.limit("20/minute")
def refresh(request: Request, body: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    payload = verify_refresh_token(body.refresh_token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token inválido o expirado")
    usuario = db.get(Usuario, int(payload["sub"]))
    if usuario is None or not usuario.activo:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario inválido")
    claims = {"sub": str(usuario.id), "email": usuario.email, "rol": usuario.rol}
    return TokenResponse(access_token=create_access_token(claims), refresh_token=create_refresh_token(claims))


@router.get("/yo", response_model=UsuarioResponse)
def yo(usuario: Usuario = Depends(get_current_user)) -> UsuarioResponse:
    return UsuarioResponse.model_validate(usuario)
