from __future__ import annotations

from datetime import datetime

from chile_public_market_sdk.models.agile import (
    AgileAmounts,
    AgileCall,
    AgileDates,
    AgileInstitution,
    AgileLinks,
    AgilePurchaseStatus,
    AgilePurchaseSummary,
    AgileReasons,
    AgileState,
    AgileSummary,
)
from chile_public_market_sdk.models.tenders import Organization, Tender, TenderDates

from app.services.chilecompra.mapeo import agile_a_oportunidad, tender_a_oportunidad


def test_tender_a_oportunidad_mapea_campos_clave():
    tender = Tender(
        external_code="1509-5-L124",
        name="Desarrollo de portal institucional",
        status="activa",
        currency="CLP",
        estimated_amount=5_000_000,
        buyer=Organization(organization_code="123", organization_name="Municipalidad de Arica", region="15"),
        dates=TenderDates(published_at=datetime(2026, 1, 10), closing_at=datetime(2026, 1, 20)),
    )

    resultado = tender_a_oportunidad(tender)

    assert resultado["codigo_externo_mp"] == "1509-5-L124"
    assert resultado["tipo"] == "licitacion"
    assert resultado["fuente"] == "v1_licitacion"
    assert resultado["organismo_codigo"] == "123"
    assert resultado["organismo_nombre"] == "Municipalidad de Arica"
    assert resultado["region"] == 15
    assert resultado["monto_estimado"] == 5_000_000.0
    assert resultado["moneda"] == "CLP"
    assert resultado["fecha_publicacion"].isoformat() == "2026-01-10"
    assert resultado["fecha_cierre"] == datetime(2026, 1, 20)
    assert resultado["raw_payload"]["external_code"] == "1509-5-L124"


def test_tender_a_oportunidad_sin_comprador_no_falla():
    tender = Tender(external_code="SOLO-CODIGO")
    resultado = tender_a_oportunidad(tender)
    assert resultado["organismo_codigo"] is None
    assert resultado["region"] is None
    assert resultado["monto_estimado"] is None


def _compra_agil_minima(**overrides) -> AgilePurchaseSummary:
    base = {
        "code": "1057539-228-COT26",
        "name": "Guantes de nitrilo talla M",
        "status": AgileState(status_id=1, code=AgilePurchaseStatus.PUBLISHED, label="Publicada"),
        "call": AgileCall(round_status=1, description="Primera ronda"),
        "dates": AgileDates(
            published_at=datetime(2026, 2, 1), closing_at=datetime(2026, 2, 10), last_changed_at=datetime(2026, 2, 1)
        ),
        "amounts": AgileAmounts(currency="CLP", available_amount=3_200_000),
        "institution": AgileInstitution(
            buyer_organization="Hospital del Salvador",
            tax_id="61.000.000-1",
            purchasing_unit="Abastecimiento",
            region=13,
        ),
        "summary": AgileSummary(),
        "reasons": AgileReasons(),
        "links": AgileLinks(details="https://www.mercadopublico.cl/compra-agil/1057539-228-COT26"),
    }
    base.update(overrides)
    return AgilePurchaseSummary(**base)


def test_agile_a_oportunidad_mapea_campos_clave():
    resumen = _compra_agil_minima()
    resultado = agile_a_oportunidad(resumen)

    assert resultado["codigo_externo_mp"] == "1057539-228-COT26"
    assert resultado["tipo"] == "compra_agil"
    assert resultado["fuente"] == "v2_compra_agil"
    assert resultado["organismo_nombre"] == "Hospital del Salvador"
    assert resultado["region"] == 13
    assert resultado["monto_estimado"] == 3_200_000.0
    assert resultado["moneda"] == "CLP"
    assert resultado["raw_payload"]["code"] == "1057539-228-COT26"
