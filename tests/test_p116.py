"""P116 — sesiones que la fuente no sirve, y put/call anterior elegido por fecha."""
import numpy as np
import pandas as pd
import pytest

import scanner


@pytest.fixture(autouse=True)
def cache_limpia():
    antes, pc = dict(scanner._BREADTH_CACHE), dict(scanner._PUTCALL_CACHE)
    yield
    scanner._BREADTH_CACHE.clear(); scanner._BREADTH_CACHE.update(antes)
    scanner._PUTCALL_CACHE.clear(); scanner._PUTCALL_CACHE.update(pc)


def _panel(n=260, k=100):
    rng = np.random.default_rng(7)
    idx = pd.bdate_range(end='2026-12-23', periods=n)
    r = rng.normal(0.0005, 0.01, (n, k))
    r[-6:] += 0.006                      # ultimas sesiones con sesgo comprador
    return pd.DataFrame(100 * np.exp(np.cumsum(r, axis=0)), index=idx, columns=[f'T{i}' for i in range(k)])


def _romper(p):
    """22/12 casi vacia: solo 4 valores, todos cayendo (lo del 23/12/2026)."""
    q = p.copy()
    q.iloc[-2, 4:] = np.nan
    q.iloc[-2, :4] = q.iloc[-3, :4] * 0.98
    return q


def test_mcclellan_no_se_contamina():
    p = _panel(); bench = p.mean(axis=1)
    bueno = scanner.calc_market_breadth(p, bench)['mcclellan']
    roto = scanner.calc_market_breadth(_romper(p), bench)['mcclellan']
    sin_fila = scanner.calc_market_breadth(p.drop(p.index[-2]), bench)['mcclellan']
    assert roto == sin_fila
    assert abs(roto - bueno) < 25
    assert scanner._BREADTH_CACHE['sesiones_incompletas'] == []   # la ultima llamada no tenia huecos


def test_deteccion_fila_vacia_y_panel_sano():
    p = _panel()
    assert scanner._sesiones_incompletas(p) == []
    assert scanner._sesiones_incompletas(_romper(p)) == ['2026-12-22']
    ult = p.copy(); ult.iloc[-1] = np.nan                         # la ultima es cosa del P22/P65
    assert scanner._sesiones_incompletas(ult) == []
    assert scanner._sesiones_incompletas(None) == []


def _hist(*fechas):
    return [{'fecha': f, 'es_cierre': True} for f in fechas]


def _detectar(panel, macro, previas):
    b = {'fecha_sesion': '2026-12-23'}
    scanner.calc_market_breadth(panel, panel.mean(axis=1))
    scanner._detectar_huecos(b, macro, previas)
    return b


def test_hueco_real_del_23_12():
    b = _detectar(_romper(_panel()), {'^VIX': {'fecha_prev': '2026-12-21'}}, _hist('2026-12-21', '2026-12-22'))
    assert b['huecos'] == ['2026-12-22'] and b['series_desfasadas'] == ['VIX']
    assert 'sesion del 22/12' in scanner.texto_aviso_huecos(b)


def test_fila_ausente_del_todo():
    p = _panel(); p = p.drop(p.index[-2])
    b = _detectar(p, {}, _hist('2026-12-21', '2026-12-22'))
    assert b['huecos'] == ['2026-12-22'] and b['variacion_multisesion']


def test_festivo_no_es_hueco():
    p = _panel(); p = p.drop(p.index[-2])                          # 22/12 festivo: no esta en el historial
    b = _detectar(p, {'^VIX': {'fecha_prev': '2026-12-21'}}, _hist('2026-12-18', '2026-12-21'))
    assert 'huecos' not in b and scanner.texto_aviso_huecos(b) == ''


def test_dia_normal_sin_aviso():
    b = _detectar(_panel(), {'^VIX': {'fecha_prev': '2026-12-22'}}, _hist('2026-12-21', '2026-12-22'))
    assert scanner.texto_aviso_huecos(b) == '' and scanner.texto_aviso_huecos(None) == ''


HIST_PC = [{'fecha': '2026-12-18', 'equity': 0.52}, {'fecha': '2026-12-21', 'equity': 0.57}]


def test_putcall_anterior_por_fecha():
    f = scanner._equity_anterior
    assert f(HIST_PC, 0.57, '2026-12-22') == 0.57                  # caso real: no cambia
    con_hoy = HIST_PC + [{'fecha': '2026-12-22', 'equity': 0.57}]  # reejecucion
    assert f(con_hoy, 0.57, '2026-12-22') == 0.57
    assert f(HIST_PC, 0.57, '2026-12-21') == 0.52
    assert f(HIST_PC, 0.57, None) == 0.52                          # sin fecha: regla antigua


def test_texto_putcall_no_inventa_subida():
    scanner._PUTCALL_CACHE.update(actual={'equity': 0.57, '_fecha_cboe': '2026-12-22'}, historial=HIST_PC)
    t = scanner._texto_putcall()
    assert '(0.57): +0.0. El ratio no cambia' in t and 'hacia el MIEDO' not in t
