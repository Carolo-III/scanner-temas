"""P110 — vocabulario de seguimiento, eco de instrucciones y titulo fijo."""
import inspect
import scanner


def test_titulo_seguimiento_normalizado():
    txt = '## 4. EXTENDIDOS\nx\n\n## SEGUIMIENTO DE SETUPS DEL SYSTEMA\n\nEsta seccion...\n## 5. CONCLUSION'
    out = scanner.normalizar_titulos_informe(txt)
    assert '## SEGUIMIENTO DE SETUPS DEL SISTEMA\n' in out
    assert 'SYSTEMA' not in out
    assert '## 4. EXTENDIDOS' in out and '## 5. CONCLUSION' in out


def test_titulo_viejo_y_numerado():
    for t in ('## SEGUIMIENTO DE POSICIONES ABIERTAS', '### 4b. Seguimiento de setups'):
        assert scanner.normalizar_titulos_informe(t + '\nx') == scanner.TITULO_SEGUIMIENTO + '\nx'


def test_no_toca_menciones_en_el_cuerpo():
    txt = 'Texto con la palabra seguimiento dentro.\n## RIESGOS'
    assert scanner.normalizar_titulos_informe(txt) == txt
    assert scanner.normalizar_titulos_informe(None) is None


def test_prompt_sin_vocabulario_de_posiciones_en_seguimiento():
    src = inspect.getsource(scanner)
    assert 'ANTES de las alertas de posiciones abiertas' not in src
    assert 'NO a los hiperescaladores en particular' not in src
    assert 'siguen dentro de la ventana de' not in src
    assert 'CONTEXTO DE CARTERA' not in src
    assert 'ECO DE INSTRUCCIONES (P110)' in src
    assert 'Alertas sobre setups en seguimiento' in src
