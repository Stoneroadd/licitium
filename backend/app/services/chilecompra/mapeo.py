from __future__ import annotations

from chile_public_market_sdk.models import AgilePurchaseSummary, Tender


def _region_a_int(region: str | int | None) -> int | None:
    if region is None:
        return None
    try:
        return int(region)
    except (TypeError, ValueError):
        return None


def tender_a_oportunidad(tender: Tender) -> dict:
    """Traduce un Tender (v1 licitaciones) al modelo unificado Oportunidad.
    Guarda el payload crudo completo en raw_payload para que fases futuras
    (motor de calificación, análisis de bases) puedan reprocesar sin otra llamada."""
    buyer = tender.buyer
    fechas = tender.dates
    return {
        "codigo_externo_mp": tender.external_code,
        "nombre": tender.name or tender.external_code,
        "tipo": "licitacion",
        "fuente": "v1_licitacion",
        "organismo_codigo": buyer.organization_code if buyer else None,
        "organismo_nombre": buyer.organization_name if buyer else None,
        "region": _region_a_int(buyer.region) if buyer else None,
        "monto_estimado": float(tender.estimated_amount) if tender.estimated_amount is not None else None,
        "moneda": tender.currency,
        "fecha_publicacion": fechas.published_at.date() if fechas and fechas.published_at else None,
        "fecha_cierre": fechas.closing_at if fechas else None,
        "estado_origen": tender.status,
        "raw_payload": tender.model_dump(mode="json"),
    }


def agile_a_oportunidad(resumen: AgilePurchaseSummary) -> dict:
    """Traduce un AgilePurchaseSummary (v2 Compra Ágil) al modelo unificado Oportunidad."""
    institucion = resumen.institution
    fechas = resumen.dates
    montos = resumen.amounts
    return {
        "codigo_externo_mp": resumen.code,
        "nombre": resumen.name or resumen.code,
        "tipo": "compra_agil",
        "fuente": "v2_compra_agil",
        "organismo_codigo": institucion.tax_id if institucion else None,
        "organismo_nombre": institucion.buyer_organization if institucion else None,
        "region": institucion.region if institucion else None,
        "monto_estimado": float(montos.available_amount) if montos and montos.available_amount is not None else None,
        "moneda": montos.currency if montos else None,
        "fecha_publicacion": fechas.published_at.date() if fechas and fechas.published_at else None,
        "fecha_cierre": fechas.closing_at if fechas else None,
        "estado_origen": resumen.status,
        "raw_payload": resumen.model_dump(mode="json"),
    }
