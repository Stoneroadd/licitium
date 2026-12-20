from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.usuario import Usuario
from app.schemas.dashboard import ResumenDashboard
from app.services.kpi_service import calcular_resumen

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/resumen", response_model=ResumenDashboard)
def resumen(
    db: Session = Depends(get_db),
    _usuario: Usuario = Depends(get_current_user),
) -> ResumenDashboard:
    return calcular_resumen(db)
