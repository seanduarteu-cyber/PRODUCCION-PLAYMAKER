"""Maestro: las piezas que nunca salieron (nunca se imprimieron ni armaron) dejan de ser reproceso.
- Datos: esos registros quedan con Etapa = "No salió (no es reproceso)" y las fórmulas que cuentan Datos los excluyen.
- Datos_Maestro: metros may–nov sin esas piezas (se suman a producción) y motivo principal de oct/nov.
Uso: python3 -I maestro_no_salieron.py <carpeta_xlsx_descomprimido> <nuevos_metros.json>"""
import json, re, sys
from xml.sax.saxutils import escape

D, NUEVOS = sys.argv[1], json.load(open(sys.argv[2]))
FLAG = 'No salió (no es reproceso)'
FLAG_X = escape(FLAG)
NO_SALIERON = [4, 7, 8, 10, 13,                      # mayo
               37, 47, 52, 57,                       # junio
               96, 112, 117, 124,                    # julio
               130, 131, 138, 145, 173, 174, 179, 184,   # agosto
               191, 209, 211, 215, 229,              # septiembre
               244, 246, 248, 253, 255, 257,         # octubre
               266, 279, 280, 286, 287, 291]         # noviembre
assert len(NO_SALIERON) == 38


def istr(ref, s, text):
    return f'<c r="{ref}" s="{s}" t="inlineStr"><is><t xml:space="preserve">{escape(text)}</t></is></c>'


def put(s, ref, new_fn):
    pat = r'<c r="%s"(?: [^>]*?)?(?:/>|>.*?</c>)' % ref
    m = re.search(pat, s)
    assert m, ref
    return s[:m.start()] + new_fn(m.group(0)) + s[m.end():]


def estilo(cell):
    return re.search(r' s="(\d+)"', cell).group(1)


# ---------------------------------------------------------------- Datos (sheet3): marcar los registros
p = f'{D}/xl/worksheets/sheet3.xml'
s = open(p, encoding='utf-8').read()
for r in NO_SALIERON:
    s = put(s, f'K{r}', lambda c, r=r: istr(f'K{r}', estilo(c), FLAG))
open(p, 'w', encoding='utf-8').write(s)

# ---------------------------------------------------------------- fórmulas que cuentan Datos: excluir los marcados
NOT = f'Datos!K2:K1000,&quot;&lt;&gt;{FLAG_X}&quot;'
def countif(m):   # COUNTIF(Datos!X2:X1000,crit) -> COUNTIFS(..., K <> flag)
    return f'COUNTIFS({m.group(1)},{m.group(2)},{NOT})'
def sumif(m):     # SUMIF(Datos!X2:X1000,crit,Datos!Y2:Y1000) -> SUMIFS(Y, X, crit, K <> flag)
    return f'SUMIFS({m.group(3)},{m.group(1)},{m.group(2)},{NOT})'
RNG = r'(Datos!\$?[A-Z]\$?2:\$?[A-Z]\$?1000)'
CRIT = r'(&quot;[^&]*?&quot;)'
for sheet in ('sheet5.xml', 'sheet6.xml'):          # Resumen_Motivos, Resumen_Mensual
    p = f'{D}/xl/worksheets/{sheet}'
    s = open(p, encoding='utf-8').read()
    n0 = len(re.findall(r'COUNTIF\(|SUMIF\(', s))
    s = re.sub(r'(?<![A-Z])COUNTIF\(' + RNG + ',' + CRIT + r'\)', countif, s)
    s = re.sub(r'(?<![A-Z])SUMIF\(' + RNG + ',' + CRIT + ',' + RNG + r'\)', sumif, s)
    assert not re.search(r'(?<![A-Z])(COUNTIF|SUMIF)\(Datos', s), sheet
    open(p, 'w', encoding='utf-8').write(s)
    print(sheet, 'fórmulas convertidas:', n0)
p = f'{D}/xl/worksheets/sheet2.xml'                    # Dashboard
s = open(p, encoding='utf-8').read()
for a, b in ((f'COUNTA(Datos!B2:B1000)', f'COUNTA(Datos!B2:B1000)-COUNTIF(Datos!K2:K1000,&quot;{FLAG_X}&quot;)'),
             (f'SUM(Datos!G2:G1000)', f'SUMIF(Datos!K2:K1000,&quot;&lt;&gt;{FLAG_X}&quot;,Datos!G2:G1000)')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)

# ---------------------------------------------------------------- Datos_Maestro (sheet1): metros y motivo principal
p = f'{D}/xl/worksheets/sheet1.xml'
s = open(p, encoding='utf-8').read()
FILA = {'2026-05': 8, '2026-06': 9, '2026-07': 10, '2026-08': 11, '2026-09': 12, '2026-10': 13, '2026-11': 14}
for k, r in FILA.items():
    n = NUEVOS[k]
    for col, v in (('C', n['prod']), ('D', n['rep']), ('J', n['antes'])):
        s = put(s, f'{col}{r}', lambda c, v=v, ref=f'{col}{r}': f'<c r="{ref}" s="{estilo(c)}" t="n"><v>{v}</v></c>')
for ref, val in (('G25', 'Sublimación'), ('H25', 7), ('G26', 'Pendiente sub.'), ('H26', 9)):
    s = put(s, ref, lambda c, ref=ref, val=val: istr(ref, estilo(c), val) if isinstance(val, str)
            else f'<c r="{ref}" s="{estilo(c)}" t="n"><v>{val}</v></c>')
GUIA = ('Ingresa Mts Producción, Mts Reproceso, Mts Moldes/Muestra y Mts solo reimpresión (bloque "Costo de reproceso por etapa" '
        'del Dashboard del Control de Ploteo). El % y el costo se calculan solos. Las piezas que nunca salieron (no venían en la mesa '
        'o la impresión, falta de paño, no ingresadas en la ficha) no son reproceso: sus metros van en Producción y en la hoja Datos '
        f'quedan con Etapa "{FLAG}".')
s = put(s, 'C43', lambda c: istr('C43', estilo(c), GUIA))
open(p, 'w', encoding='utf-8').write(s)
print('ok: registros marcados', len(NO_SALIERON))
