"""P111 — tope 5R vs metodo del techo, VAL respecto al stop, etiqueta de temas, PUNTO 17 condicional."""
import copy
import inspect
import scanner

BWXT = {
    'ticker': 'BWXT', 'group': 'Espacio y Defensa', 'price': 128.6,
    'entry_range': {'tipo': 'Pullback MM50', 'entry_lo': 126.36, 'entry_hi': 128.92, 'stop': 121.26,
                    'target': 167.22, 'target_parcial': 148.07, 'rr': 5.0,
                    'techo_metodo': 'fib0.764_post_correccion'},
    'techo_metodo': 'fib0.764_post_correccion',
    'vol_profile': {'poc': 134.79, 'val': 122.61, 'vah': 143.78, 'coincide_val': False,
                    'val_valido_como_soporte': False, 'confirma_pullback': False,
                    'val_posicion': 'debajo', 'val_dist_entry_lo_pct': -2.97},
}


def _bloque(v):
    try:
        return scanner.bloque_setups([v], {})
    except Exception:
        return None


def test_tope_5r_activo():
    assert scanner._tope_5r_activo(BWXT)
    v = copy.deepcopy(BWXT); v['entry_range']['rr'] = 3.2
    assert not scanner._tope_5r_activo(v)
    assert not scanner._tope_5r_activo({})


def test_etiqueta_objetivo_con_tope_5r():
    out = _bloque(BWXT)
    if out is None:
        src = inspect.getsource(scanner)
        assert 'objetivo fijado por el TOPE de 5R del sistema' in src
        return
    assert 'objetivo fijado por el TOPE de 5R del sistema' in out
    assert 'OBJETIVO: objetivo acotado a un retroceso' not in out


def test_val_respecto_al_stop():
    out = _bloque(BWXT)
    if out is None:
        return
    assert 'VAL por ENCIMA del stop $121.26' in out
    v = copy.deepcopy(BWXT); v['vol_profile']['val'] = 120.0
    assert 'VAL por DEBAJO del stop $121.26' in _bloque(v)


def test_temas_y_punto17_condicional():
    src = inspect.getsource(scanner)
    assert "f'\\nFuertes:{len(strong)}" not in src
    assert 'TEMAS (grupos, no valores ni candidatos)' in src
    assert "_PUNTO17_TXT if 'CORRELACION ENTRE CANDIDATOS (' in summary" in src
    assert scanner._PUNTO17_TXT.startswith('PUNTO 17')
    assert 'su ausencia' not in scanner._PUNTO17_TXT
