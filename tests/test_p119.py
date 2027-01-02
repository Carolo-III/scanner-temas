"""P119 — saltos diarios del 10 años y del WTI, y fin del «de menor magnitud»."""
import inspect

import scanner


def _m(chg=0.14, wti=5.9, alerta=False):
    return {'^TNX': {'current': 5.2, 'prev': 5.06, 'chg': chg},
            'regimen': {'wti': {'nivel': 80.87, 'chg_1d_pct': wti, 'chg_20s_pct': -7.0, 'alerta': alerta}}}


def test_caso_real_31_12():
    t = scanner._texto_saltos_del_dia(_m())
    assert '+14 pb, hasta el 5.2%' in t and 'WTI +5.9%, hasta $80.87' in t and 'OBLIGATORIO' in t


def test_umbrales_simetricos_y_silencio():
    assert '-19 pb' in scanner._texto_saltos_del_dia(_m(-0.193, 0.1))
    assert '-8.3%' in scanner._texto_saltos_del_dia(_m(0.0, -8.3))
    assert '+10 pb' in scanner._texto_saltos_del_dia(_m(0.1, 0.0))
    assert scanner._texto_saltos_del_dia(_m(0.09, 4.9)) == ''


def test_wti_no_se_duplica_con_la_alerta_de_regimen():
    assert scanner._texto_saltos_del_dia(_m(0.0, -6.1, True)) == ''


def test_datos_ausentes_y_hueco():
    for m in (None, {}, {'^TNX': {'chg': None}, 'regimen': {'wti': {}}}):
        assert scanner._texto_saltos_del_dia(m) == ''
    assert 'puede abarcar dos sesiones' in scanner._texto_saltos_del_dia(_m(), {'variacion_multisesion': True})


def test_llega_al_prompt_y_levanta_la_prohibicion():
    assert 'SALTO DEL DIA' in scanner.bloque_macro({'macro': {**_m(), '^VIX': {'current': 17}}, 'breadth': {}})
    src = inspect.getsource(scanner)
    assert 'ni de SALTO DEL DIA, tienes PROHIBIDO mencionar' in src
    assert 'ya reportadas antes o de menor magnitud' not in src
