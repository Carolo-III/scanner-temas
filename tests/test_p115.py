"""P115 — direccion de la amplitud rapida resuelta en Python y aviso de autocorrecciones."""
import inspect

import scanner


def test_direccion_mm20():
    baja = scanner._texto_direccion_mm20(44.4, 43.1)      # caso real del 22/12
    assert 'BAJA 1.3 puntos (44.4 -> 43.1)' in baja and 'se enfria' in baja
    assert 'SUBE 0.6 puntos' in scanner._texto_direccion_mm20(43.8, 44.4)
    assert 'SIN CAMBIO' in scanner._texto_direccion_mm20(44.4, 44.4)
    assert scanner._texto_direccion_mm20(None, 43.1) == ''


def test_bloque_amplitud_incluye_direccion():
    b = {'pct_sobre_mm20': 43.1, 'pct_sobre_mm50': 42.1, 'pct_sobre_mm200': 54.6,
         'previa': {'fecha': '2026-12-21', 'pct_sobre_mm20': 44.4}}
    assert 'DIRECCION DE LA AMPLITUD RAPIDA' in scanner.bloque_amplitud({'breadth': b})
    b.pop('previa')
    assert 'DIRECCION DE LA AMPLITUD RAPIDA' not in scanner.bloque_amplitud({'breadth': b})


def test_prompt_sin_la_definicion_antigua_y_con_regla():
    src = inspect.getsource(scanner.construir_prompt)
    assert 'inferior al % sobre MM50, la participacion' not in src
    assert '+ _REGLA_TEXTO_FINAL +' in src


def test_autocorreccion_detectada():
    real = 'En betas, $ORCL destaca con 1.08... corrijo: $ORCL tiene beta 2.16'
    assert len(scanner.avisos_autocorreccion(real)) == 1
    assert len(scanner.avisos_autocorreccion('beta 1.1, perdón, 2.1')) == 1


def test_autocorreccion_sin_falsos_positivos():
    ok = ('Howmet corrige hacia su MM200. Valores que han corregido poco; tras una corrección '
          'superior al 20% el precio corrige sin perdonar a nadie.')
    assert scanner.avisos_autocorreccion(ok) == []
    assert scanner.avisos_autocorreccion(None) == []
