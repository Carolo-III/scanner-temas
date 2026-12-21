"""P113 — regla de metricas fundamentales (sin ROIC inventado) y US10Y en pb en index.html."""
import inspect
import os
import scanner

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_regla_metricas_fund_en_prompt():
    assert 'ROIC' in scanner._REGLA_METRICAS_FUND and 'implicita' in scanner._REGLA_METRICAS_FUND
    src = inspect.getsource(scanner.construir_prompt)
    assert '+ _REGLA_METRICAS_FUND +' in src


def test_index_us10y_en_pb():
    html = open(os.path.join(RAIZ, 'index.html'), encoding='utf-8').read()
    assert 'US10Y <span id="m-usy"></span>%</div>' not in html
    assert "fmMacro(usy.current,usy.chg_pct,false)" not in html
    assert "' pb)'" in html
