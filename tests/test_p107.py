"""P107 (01/12/2026) — guarda de la programada y aviso de informe provisional.
La guarda solo puede QUITAR ejecuciones: ante cualquier duda, no ejecuta."""
import pandas as pd

import scanner as s

NY = 'America/New_York'


def _ny(txt):
    return pd.Timestamp(txt, tz=NY)


def test_ejecuta_si_hay_sesion_pendiente_fuera_de_horario():
    # Martes 01/12 a las 03:30 NY: la del lunes 30/11 esta cerrada y data.json va por el 27/11
    ok, motivo = s.guarda_programada(_ny('2026-12-01 03:30'), '2026-11-30', '2026-11-27')
    assert ok and 'pendiente' in motivo


def test_omite_con_mercado_abierto():
    # El caso real del 01/12: llego a las 12:29 NY
    ok, motivo = s.guarda_programada(_ny('2026-12-01 12:29'), '2026-12-01', '2026-11-30')
    assert not ok and 'abierto' in motivo


def test_omite_si_la_sesion_ya_esta_procesada():
    # El caso real del 24/11: la manual ya habia procesado la sesion
    # (manual del 24/11 a las 11:55 Madrid = 05:55 NY: sesion del 23/11 ya cerrada)
    ok, motivo = s.guarda_programada(_ny('2026-11-24 06:05'), '2026-11-23', '2026-11-23',
                                     '24/11/2026 11:55')
    assert not ok and 'ya procesada al cierre' in motivo


def test_festivo_no_reprocesa():
    # 27/11 tras Accion de Gracias: la ultima barra del SPY sigue siendo la del 25/11
    ok, _ = s.guarda_programada(_ny('2026-11-27 04:00'), '2026-11-25', '2026-11-25',
                                '26/11/2026 10:39')
    assert not ok


def test_ante_la_duda_no_ejecuta():
    assert not s.guarda_programada(None, '2026-11-30', '2026-11-27')[0]
    assert not s.guarda_programada(_ny('2026-12-01 03:30'), None, '2026-11-27')[0]
    assert not s.guarda_programada(_ny('2026-12-01 03:30'), '2026-11-30', None)[0]
    assert not s.guarda_programada(_ny('2026-12-01 03:30'), '2026-11-30', 'rara')[0]


def test_tras_el_cierre_procesa_la_sesion_del_dia():
    # Si GitHub la retrasa hasta despues de las 16:00 NY, procesa la sesion recien cerrada
    ok, _ = s.guarda_programada(_ny('2026-12-01 16:30'), '2026-12-01', '2026-11-30')
    assert ok


def test_fin_de_semana_no_cuenta_como_abierto():
    ok, _ = s.guarda_programada(_ny('2026-11-28 12:00'), '2026-11-27', '2026-11-25')
    assert ok


def test_la_guarda_no_actua_fuera_de_la_programada(monkeypatch):
    monkeypatch.setenv('GITHUB_EVENT_NAME', 'workflow_dispatch')
    monkeypatch.delenv('SCANNER_FORZAR_GUARDA', raising=False)
    assert s._ejecutar_guarda_programada() is True


def test_telegram_lleva_aviso_si_es_provisional(monkeypatch, capsys):
    monkeypatch.setattr(s, 'DRY_RUN', True)
    monkeypatch.setattr(s, '_INFORME_PROVISIONAL', True)
    s.send_telegram('hola')
    salida = capsys.readouterr().out
    largo_esperado = len(s._AVISO_PROVISIONAL + '\n\n' + 'hola')
    assert f'({largo_esperado} caracteres)' in salida


def test_sesion_procesada_solo_a_media_sesion_se_rehace():
    # P107b — el caso real del 02/12: data.json tenia el 01/12 de las 18:29 Madrid (12:29 NY)
    ok, motivo = s.guarda_programada(_ny('2026-12-02 04:00'), '2026-12-01', '2026-12-01',
                                     '01/12/2026 18:29')
    assert ok and 'media sesion' in motivo


def test_misma_sesion_procesada_tras_el_cierre_de_ny_no_se_rehace():
    # 22:30 Madrid = 16:30 NY: ya era cierre
    ok, _ = s.guarda_programada(_ny('2026-12-02 04:00'), '2026-12-01', '2026-12-01',
                                '01/12/2026 22:30')
    assert not ok


def test_misma_sesion_sin_timestamp_legible_no_ejecuta():
    assert not s.guarda_programada(_ny('2026-12-02 04:00'), '2026-12-01', '2026-12-01', None)[0]
    assert not s.guarda_programada(_ny('2026-12-02 04:00'), '2026-12-01', '2026-12-01', 'raro')[0]


def test_data_por_delante_no_ejecuta():
    assert not s.guarda_programada(_ny('2026-12-02 04:00'), '2026-11-30', '2026-12-01',
                                   '02/12/2026 09:00')[0]
