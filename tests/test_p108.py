"""P108 (05/12/2026) — BTC medido sobre la sesion procesada, alerta simetrica y siempre en el prompt."""
import pandas as pd

import scanner as s


def _btc(valores, desde='2026-11-24'):
    idx = pd.date_range(desde, periods=len(valores), freq='D')
    return pd.Series(valores, index=idx, dtype=float)


# Barras diarias del 24/11 al 05/12 (sabado). Jueves 03/12 = 53.505, viernes 04/12 = 45.161,
# sabado 05/12 = 44.980: el caso real que el sensor antiguo medio como -0,4%.
_VALORES = {'2026-11-24': 58000, '2026-11-25': 59580, '2026-11-26': 58871, '2026-11-27': 58800,
            '2026-11-28': 57632, '2026-11-29': 57500, '2026-11-30': 61257, '2026-12-01': 59503,
            '2026-12-02': 58800, '2026-12-03': 53505, '2026-12-04': 45161, '2026-12-05': 44980}
SERIE = pd.Series(list(_VALORES.values()), index=pd.to_datetime(list(_VALORES)), dtype=float)
SESIONES = [pd.Timestamp(d) for d in ['2026-11-24', '2026-11-25', '2026-11-27', '2026-11-30',
                                      '2026-12-01', '2026-12-02', '2026-12-03', '2026-12-04']]


def test_caida_del_viernes_se_ve_desde_la_ejecucion_del_sabado():
    b = s.calc_btc(SERIE, SESIONES, pd.Timestamp('2026-12-04').date())
    assert b['chg_sesion_pct'] == -15.6           # 53.505 -> 45.161
    assert b['chg_post_pct'] == -0.4              # lo que paso el sabado
    assert b['alerta'] is True
    assert b['nivel_sesion'] == 45161 and b['nivel'] == 44980


def test_caida_de_jueves_alerta_aunque_no_sea_fin_de_semana():
    b = s.calc_btc(SERIE.iloc[:10], SESIONES[:7], pd.Timestamp('2026-12-03').date())
    assert b['chg_sesion_pct'] == -9.0            # 58.800 -> 53.505
    assert b['alerta'] is True


def test_subida_fuerte_tambien_alerta():
    serie = _btc([50000] * 10 + [53000])
    ses = [pd.Timestamp('2026-12-03'), pd.Timestamp('2026-12-04')]
    b = s.calc_btc(serie, ses, pd.Timestamp('2026-12-04').date())
    assert b['chg_sesion_pct'] == 6.0 and b['alerta'] is True


def test_lunes_mide_desde_el_viernes_incluido_el_fin_de_semana():
    # sesion procesada lunes 30/11; anterior viernes 27/11 (58.800 -> 61.257, fin de semana incluido)
    b = s.calc_btc(SERIE, SESIONES[:4], pd.Timestamp('2026-11-30').date())
    assert b['chg_sesion_pct'] == round((61257 / 58800 - 1) * 100, 1)


def test_movimiento_pequeno_no_alerta():
    serie = _btc([50000] * 10 + [50500])
    ses = [pd.Timestamp('2026-12-03'), pd.Timestamp('2026-12-04')]
    assert s.calc_btc(serie, ses, pd.Timestamp('2026-12-04').date())['alerta'] is False


def test_sin_datos_suficientes_devuelve_vacio():
    assert s.calc_btc(_btc([1, 2, 3]), SESIONES, pd.Timestamp('2026-12-04').date()) == {}
    assert s.calc_btc(SERIE, [], pd.Timestamp('2026-12-04').date()) == {}
    assert s.calc_btc(SERIE, SESIONES, None) == {}
