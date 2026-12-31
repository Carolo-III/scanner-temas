"""P117 — tope de 5R sin «recorrido adicional», BTC sin variacion de dos sesiones, 10 años en pb
y fecha de comparacion del put/call."""
import inspect

import pytest

import scanner


@pytest.fixture(autouse=True)
def cache_limpia():
    antes, pc = dict(scanner._BREADTH_CACHE), dict(scanner._PUTCALL_CACHE)
    yield
    scanner._BREADTH_CACHE.clear(); scanner._BREADTH_CACHE.update(antes)
    scanner._PUTCALL_CACHE.clear(); scanner._PUTCALL_CACHE.update(pc)


def _macro(multisesion, chg=6.7, post=-2.0):
    return {'breadth': {'variacion_multisesion': multisesion},
            'macro': {'^VIX': {'current': 15.68, 'chg_pct': -7.8}, 'DX-Y.NYB': {'current': 106.35, 'chg_pct': 0.2},
                      '^TNX': {'current': 5.03, 'prev': 5.01, 'chg': 0.02, 'chg_pct': 0.4},
                      'regimen': {'btc': {'nivel': 47040.0, 'nivel_sesion': 47984.0, 'fecha_sesion': '2026-12-23',
                                          'chg_sesion_pct': chg, 'chg_7d_pct': 9.1, 'chg_post_pct': post,
                                          'chg_1d_pct': chg, 'alerta': abs(chg) >= 5 or abs(post) >= 5}}}}


def _linea(txt, clave):
    return next(l for l in txt.splitlines() if clave in l)


def test_btc_sin_variacion_si_falta_la_sesion():
    l = _linea(scanner.bloque_macro(_macro(True)), 'BITCOIN')          # caso real del 23/12
    assert '6.7' not in l and 'NO DISPONIBLE' in l and 'ALERTA' not in l and 'NO lo menciones' in l


def test_btc_normal_no_cambia():
    l = _linea(scanner.bloque_macro(_macro(False)), 'BITCOIN')
    assert 'ALERTA' in l and '+6.7% frente a la sesion de bolsa anterior' in l


def test_btc_alerta_posterior_a_la_sesion_se_conserva():
    l = _linea(scanner.bloque_macro(_macro(True, post=-6.0)), 'BITCOIN')
    assert 'ALERTA' in l and '-6.0% desde la sesion' in l and 'NO DISPONIBLE' in l


def test_us10y_en_puntos_basicos():
    assert '5.03% (cambio: +2 pb)' in _linea(scanner.bloque_macro(_macro(False)), 'US10Y')
    assert scanner._cambio_pb(-0.05) == '-5 pb' and scanner._cambio_pb(None) == '? pb'


def test_regla_sin_recorrido_en_la_etiqueta_5r():
    assert 'recorrido adicional' in scanner._REGLA_SIN_RECORRIDO
    assert '+ _REGLA_SIN_RECORRIDO)' in inspect.getsource(scanner)


PANEL = ['2026-12-21', '2026-12-22', '2026-12-23', '2026-12-24', '2026-12-28']


def _putcall(hist, eq, fecha):
    scanner._BREADTH_CACHE['fechas_panel'] = PANEL
    scanner._PUTCALL_CACHE.update(actual={'equity': eq, '_fecha_cboe': fecha},
                                  historial=[{'fecha': f, 'equity': v} for f, v in hist])
    return scanner._texto_putcall()


def test_putcall_dice_con_que_fecha_compara():
    t = _putcall([('2026-12-21', .57), ('2026-12-22', .57)], .44, '2026-12-24')   # caso real del 25/12
    assert '«desde el 22/12»' in t and '-0.13' in t


def test_putcall_sin_hueco_ni_festivo():
    assert 'OJO' not in _putcall([('2026-12-22', .57), ('2026-12-24', .44)], .62, '2026-12-28')
    scanner._BREADTH_CACHE.pop('fechas_panel')
    assert scanner._aviso_hueco_putcall([{'fecha': '2026-12-22', 'equity': .5}], '2026-12-24') == ''
