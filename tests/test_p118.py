"""P118 — el prompt dice de que sesion son los datos y no induce a escribir «abre»."""
import inspect

import scanner


def test_cierre_lleva_la_fecha_de_la_sesion():
    t = scanner._texto_sesion('2026-12-30', '31/12/2026 09:00')        # caso real del 31/12
    assert t.startswith('DATOS DEL CIERRE DEL 30/12/2026')
    assert 'cierre del 30/12.' in t and 'YA TERMINADA' in t and 'ultima de la semana, del mes o del año' in t


def test_provisional_no_se_presenta_como_cierre():
    t = scanner._texto_sesion('2026-12-30', '30/12/2026 18:00', True)
    assert 'PROVISIONALES' in t and 'DATOS DEL CIERRE' not in t


def test_sin_fecha_conserva_la_cabecera_antigua():
    for f in (None, 'basura'):
        assert scanner._texto_sesion(f, '31/12/2026 09:00') == 'DATOS — 31/12/2026 09:00\n'


def test_prompt_usa_la_cabecera_y_no_dice_abre():
    src = inspect.getsource(scanner.construir_prompt)
    assert '_texto_sesion(' in src and 'ABRE la seccion' not in src and 'EMPIEZA la seccion MERCADO' in src
