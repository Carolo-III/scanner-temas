"""P112 — grupo y recuento por grupo en las resoluciones, fecha del put/call, calendario 2027."""
import scanner


def _res(ticker, group, resultado='stop', ret=-6.0):
    return {'ticker': ticker, 'group': group, 'resultado': resultado, 'fecha_setup': '2026-12-01',
            'dias': 5, 'precio_entrada': 100.0, 'precio_resolucion': 94.0, 'ret_pct': ret,
            'fecha_deteccion': '2026-12-06', 'reciente': True}


# Reparto real de la ventana del 17/12: 27 stops, Industriales 6, Discrecional 5, Utilities 3...
VENTANA_17_12 = (['Industriales'] * 6 + ['Consumo Discrecional'] * 5 + ['Utilities'] * 3
                 + ['Consumo Basico'] * 3 + ['Salud'] * 3 + ['Nasdaq 100'] * 2 + ['Materiales'] * 2
                 + ['Comunicacion'] * 2 + ['Finanzas'])


def test_ventana_real_sin_concentracion():
    res = [_res(f'T{i}', g) for i, g in enumerate(VENTANA_17_12)]
    txt = scanner._texto_concentracion_stops(res)
    assert 'RECUENTO POR GRUPO DE TODOS LOS STOPS DE LA VENTANA (27): Industriales 6, Consumo Discrecional 5' in txt
    assert 'SIN CONCENTRACION SECTORIAL DE STOPS' in txt
    assert 'CONCENTRACION DE STOPS:' not in txt


def test_concentracion_real_se_declara():
    res = [_res(f'U{i}', 'Utilities') for i in range(5)] + [_res('I1', 'Industriales'), _res('S1', 'Salud')]
    txt = scanner._texto_concentracion_stops(res)
    assert 'CONCENTRACION DE STOPS: Utilities reune 5 de 7 stops (71%)' in txt


def test_muestra_pequena_o_empate_sin_concentracion():
    pocos = [_res('A', 'Utilities'), _res('B', 'Utilities'), _res('C', 'Salud')]
    assert 'SIN CONCENTRACION' in scanner._texto_concentracion_stops(pocos)
    empate = [_res(f'U{i}', 'Utilities') for i in range(4)] + [_res(f'I{i}', 'Industriales') for i in range(4)]
    assert 'SIN CONCENTRACION' in scanner._texto_concentracion_stops(empate)


def test_solo_cuentan_stops():
    res = [_res('A', 'Utilities', 'caducado', -2.0), _res('B', 'Utilities', 'target', 30.0)]
    assert scanner._texto_concentracion_stops(res) == ''


def test_bloque_seguimiento_lleva_grupo_y_recuento():
    res = [_res(f'T{i}', g) for i, g in enumerate(VENTANA_17_12)]
    txt = scanner.bloque_seguimiento({'resoluciones': res, 'evaluaciones': []})
    assert '- T0 [Industriales]: setup del' in txt
    assert 'RECUENTO POR GRUPO DE TODOS LOS STOPS' in txt
    sin_grupo = dict(res[0]); sin_grupo.pop('group')
    txt2 = scanner.bloque_seguimiento({'resoluciones': [sin_grupo], 'evaluaciones': []})
    assert '[sector desconocido]' in txt2


def test_aviso_fecha_putcall():
    a = scanner._aviso_fecha_putcall('2026-12-17', '2026-12-18')
    assert 'cierre del 17/12' in a and 'sesion procesada (18/12)' in a
    assert scanner._aviso_fecha_putcall('2026-12-18', '2026-12-18') == ''
    assert scanner._aviso_fecha_putcall(None, '2026-12-18') == ''
    assert scanner._aviso_fecha_putcall('2026-12-17', None) == ''


def test_calendario_2027():
    cal = scanner.get_calendario_macro()
    fomc = next(v for k, v in cal.items() if k.startswith('FOMC'))
    ipc = next(v for k, v in cal.items() if k.startswith('IPC'))
    nfp = next(v for k, v in cal.items() if k.startswith('NFP'))
    assert '2027-01-27' in fomc and '2027-11-17' in fomc
    assert '2027-01-13' in ipc and '2027-12-10' in ipc
    assert '2027-01-08' in nfp and '2027-12-03' in nfp
    evs = scanner.check_eventos_macro(umbral_dias=2, hoy='2027-01-06')
    assert any(e['evento'].startswith('NFP') and e['fecha'] == '2027-01-08' for e in evs)
