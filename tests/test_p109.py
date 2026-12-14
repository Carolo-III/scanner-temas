"""P109 (14/12/2026) — coherencia de las frases sobre el indice y seccion de seguimiento renombrada."""
import inspect

import scanner as s

SRC = inspect.getsource(s)


def test_seccion_de_seguimiento_renombrada():
    assert 'titulada exactamente "SEGUIMIENTO DE SETUPS DEL SISTEMA"' in SRC
    assert 'titulada exactamente "SEGUIMIENTO DE POSICIONES ABIERTAS"' not in SRC
    assert 'PROHIBIDO hablar de «tu cartera»' in SRC


def test_reglas_de_coherencia_con_el_indice():
    assert 'aunque el indice general suba' not in SRC
    assert 'mientras el SPY esta alcista indica un "rally estrecho"' not in SRC
    assert 'PROHIBIDO escribir «a solo X%»' in SRC
    assert 'no calcules complementarios ni totales' in SRC
