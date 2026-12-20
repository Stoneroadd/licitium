# Licitium

Plataforma de inteligencia comercial para licitaciones públicas chilenas (Mercado Público / ChileCompra), construida por NORTHMINE HUB INTELLIGENCE SpA.

**Fase 1** (en curso): conexión real con ChileCompra, radar nacional de oportunidades, modelo de datos completo del flujo de gestión de licitaciones.

Ver `C:\Users\maste\.claude\plans\refactored-mapping-meteor.md` para el plan completo de esta fase.

## Estructura

- `backend/` — FastAPI + SQLAlchemy + Alembic + Postgres.
- `frontend/` — React + TypeScript + Vite + React Router.

## Arrancar en desarrollo

```bash
docker compose up -d postgres
cd backend && uv sync && uv run alembic upgrade head && uv run uvicorn app.main:app --reload
cd frontend && npm install && npm run dev
```

## Estado de verificación

Ver la matriz de "verificado / simulado / pendiente" en el plan. El conector a ChileCompra requiere un `MP_TICKET` válido en `backend/.env` — mientras no exista, el desarrollo avanza con fixtures.
