from __future__ import annotations

from datetime import date

import pytest

from app.models.oportunidad import Oportunidad
from app.models.postulacion import Postulacion
from app.services.maquina_estados import (
    AutorizacionRequeridaError,
    TransicionInvalidaError,
    autorizar_postulacion,
    es_transicion_valida,
    fase_postulacion,
    transicionar_oportunidad,
)


def _crear_oportunidad(db_session, estado: str = "DETECTADA") -> Oportunidad:
    oportunidad = Oportunidad(
        codigo_externo_mp=f"TEST-{estado}-{date.today()}",
        nombre="Servicio de desarrollo de software",
        tipo="licitacion",
        fuente="v1_licitacion",
        estado=estado,
    )
    db_session.add(oportunidad)
    db_session.commit()
    db_session.refresh(oportunidad)
    return oportunidad


def test_transiciones_validas_permiten_el_flujo_feliz(db_session, usuario_admin):
    oportunidad = _crear_oportunidad(db_session)

    for estado_nuevo in ["EN_EVALUACION", "SELECCIONADA", "PREPARACION_DOCUMENTAL"]:
        resultado = transicionar_oportunidad(db_session, oportunidad, estado_nuevo, usuario_id=usuario_admin.id)
        assert resultado.oportunidad.estado == estado_nuevo
        assert resultado.historial.estado_nuevo == estado_nuevo


def test_transicion_invalida_lanza_error(db_session, usuario_admin):
    oportunidad = _crear_oportunidad(db_session, estado="DETECTADA")
    with pytest.raises(TransicionInvalidaError):
        transicionar_oportunidad(db_session, oportunidad, "ADJUDICADA", usuario_id=usuario_admin.id)


def test_estados_terminales_no_tienen_salida():
    assert es_transicion_valida("PAGO", "DETECTADA") is False
    assert es_transicion_valida("DESCARTADA", "EN_EVALUACION") is False


def test_presentar_sin_autorizacion_falla(db_session, usuario_admin, empresa):
    oportunidad = _crear_oportunidad(db_session, estado="REVISION_FINAL")
    postulacion = Postulacion(oportunidad_id=oportunidad.id, empresa_id=empresa.id, estado="REVISION_FINAL")
    db_session.add(postulacion)
    db_session.commit()

    with pytest.raises(AutorizacionRequeridaError):
        transicionar_oportunidad(db_session, oportunidad, "PRESENTADA", usuario_id=usuario_admin.id)


def test_presentar_con_autorizacion_funciona(db_session, usuario_admin, empresa):
    oportunidad = _crear_oportunidad(db_session, estado="REVISION_FINAL")
    postulacion = Postulacion(oportunidad_id=oportunidad.id, empresa_id=empresa.id, estado="REVISION_FINAL")
    db_session.add(postulacion)
    db_session.commit()
    db_session.refresh(postulacion)

    autorizar_postulacion(db_session, postulacion, usuario_admin.id)
    assert postulacion.autorizada is True

    resultado = transicionar_oportunidad(db_session, oportunidad, "PRESENTADA", usuario_id=usuario_admin.id)
    assert resultado.oportunidad.estado == "PRESENTADA"
    db_session.refresh(postulacion)
    assert postulacion.estado == "PRESENTADA"
    assert postulacion.fecha_presentacion is not None


def test_fase_postulacion_distingue_pre_y_post():
    assert fase_postulacion(None) == "pre_postulacion"

    postulacion_sin_presentar = Postulacion(oportunidad_id=1, empresa_id=1, estado="SELECCIONADA")
    assert fase_postulacion(postulacion_sin_presentar) == "pre_postulacion"
