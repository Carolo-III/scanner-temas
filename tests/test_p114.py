"""P114 — fecha del dato del OAS: persistida, visible en el log y citada en la alerta."""
import inspect

import scanner


def _pares(n=30, base=3.6):
    return [(f'2026-11-{i + 1:02d}', base + i / 100) for i in range(n)]


def test_oas_guarda_fecha_de_cada_serie(monkeypatch):
    series = {scanner.FRED_OAS_HY: _pares(30), scanner.FRED_OAS_IG: _pares(29, 0.9)}
    monkeypatch.setattr(scanner, '_serie_fred_fechada', lambda s, dias=200: series[s])
    o = scanner._calc_credito_oas()
    assert (o['fecha'], o['ig_fecha']) == ('2026-11-30', '2026-11-29')
    assert o['nivel_pb'] == 389.0 and o['chg_1d_pb'] == 1.0 and o['chg_20s_pb'] == 20.0


def test_fred_caido_degrada(monkeypatch):
    monkeypatch.setattr(scanner, '_serie_fred_fechada', lambda s, dias=200: [])
    assert scanner._calc_credito_oas() == {}


def test_lee_csv_con_fecha_y_descarta_festivos(monkeypatch):
    class R:
        status_code = 200
        text = 'observation_date,X\n2026-12-16,3.89\n2026-12-17,3.71\n2026-12-18,.\n'
    monkeypatch.setattr(scanner.requests, 'get', lambda *a, **k: R())
    assert scanner._serie_fred_fechada('X') == [('2026-12-16', 3.89), ('2026-12-17', 3.71)]


def test_texto_fecha():
    t = scanner._texto_fecha_oas('2026-12-16', '2026-12-17')
    assert '«OAS del cierre del 16/12»' in t and 'NO de la sesion procesada (17/12)' in t
    assert 'OBLIGATORIO' not in scanner._texto_fecha_oas('2026-12-17', '2026-12-17')
    for a, b in ((None, '2026-12-17'), ('2026-12-16', None), ('basura', '2026-12-17')):
        assert '1-2 dias de retraso' in scanner._texto_fecha_oas(a, b)


def test_log_y_alerta_usan_la_fecha():
    assert 'dato del {_o.get(' in inspect.getsource(scanner._calc_macro_regimen)
    assert "_texto_fecha_oas(oas.get('fecha')" in inspect.getsource(scanner)
