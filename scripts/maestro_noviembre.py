"""Noviembre 2026 en el Maestro (edición XML): registros WA en Datos, motivo principal y metros del Control de Ploteo.
Uso: python3 -I maestro_noviembre.py <carpeta_xlsx_descomprimido>"""
import re, sys
from xml.sax.saxutils import escape

D = sys.argv[1]
MES = 'Noviembre 2026'
A, DE = 'Antes de sublimar', 'Después de sublimar'
NOV = [
    ('02-11-26', 'TAC CHILE', '2192', 'Paño para 3 patas — pendiente de taller', 'Pendiente sub.', 3, 'Cristina', A),
    ('02-11-26', 'COLEGIO SAN FCO. JAVIER', '3149', 'Cuellos y puños para 8 camisetas (local) — error de mesa: salieron más azules que rojos', 'Mesa / Rollo', 8, 'Cristina', DE),
    ('02-11-26', 'AFTERSOCCER', '3245', '9 camisetas completas — falla de calandra, no salió con el color correspondiente', 'Sublimación', 9, 'Cristina', DE),
    ('02-11-26', 'MUNICIPALIDAD DE RENCA - VÓLEY', '3312', '10 espaldas femeninas (verdes) — error de mesa: diseño al revés', 'Mesa / Rollo', 10, 'Cristina', DE),
    ('03-11-26', 'ATLÉTICO TOMEIRAS', '3309', 'TM — camiseta completa N°33 — se dañó con un resorte en el estampado', 'Sublimación', 1, 'Cristina', DE),
    ('03-11-26', 'RUGBY UDD', '2810', 'Paño para un cuello — pendiente de taller (error de confección)', 'Confección', 1, 'Cristina', DE),
    ('04-11-26', 'MUNICIPALIDAD DE RENCA', '3312', 'S FEM par de mangas naranjas + M FEM 1 manga verde sponsor — pendiente de taller', 'Pendiente sub.', 3, 'Cristina', DE),
    ('04-11-26', 'GRUPO DRAGÓN', '3266', 'Frentes y pares de mangas de 200 camisetas — error en confirmación de prenda (pasó a producción sin OK del cliente); 170 antes de sublimar y 30 ya sublimadas', 'Diseño / Ficha', 200, 'Cristina', A),
    ('05-11-26', 'CLUB CORDILLERA VÓLEY', '2372', 'T16 — camiseta completa N°29 — pendiente de sublimación/taller, no está', 'Pendiente sub.', 1, 'Cristina', DE),
    ('09-11-26', 'GRUPO DRAGÓN', '3266', 'L mangas (2 izq. + 1 der.), XL 1 manga der. + paño para puños de 18 mangas — mangas pendientes (ya sublimadas); puños antes de sublimar', 'Pendiente sub.', 22, 'Cristina', DE),
    ('09-11-26', 'ATLÉTICO TOMEIRAS', '3309', 'TM — frente y espalda N°33 — el pendiente salió manchado', 'Sublimación', 2, 'Cristina', DE),
    ('09-11-26', 'ÑUÑOA RUNNERS', 'Reposición', 'FEM: 1 M→S, 2 L→M y 1 3XL→XL completas — error en guía de tallas', 'Diseño / Ficha', 4, 'Cristina', DE),
    ('09-11-26', 'THE ENGLISH INSTITUTE', '3413', 'Paño Novak 50 cm para puños y cuello 2XL cortaviento — error de molde', 'Diseño', 1, 'Cristina', DE),
    ('10-11-26', 'CENTURY BASKET', '2673', 'Paño piezas pretina Novak — no salió', 'Faltó impresión', 1, 'Cristina', A),
    ('10-11-26', 'COLEGIO ORIONE', '3423', 'Cuello camiseta — no salió', 'Faltó impresión', 1, 'Cristina', A),
    ('10-11-26', 'BLAVITGUL', '2214', 'XS FEM — 1 manga — pendiente de taller', 'Pendiente sub.', 1, 'Cristina', DE),
    ('16-11-26', 'CDP SFJH', '2608', 'XL — 9 lados derechos — error de mesa', 'Mesa / Rollo', 9, 'Cristina', DE),
    ('17-11-26', 'SOTAVENTO', '3564', 'L — 1 manga — pendiente de confección', 'Pendiente sub.', 1, 'Cristina', DE),
    ('18-11-26', 'G11 SSCC', '3430', 'L — cuello — pendiente de confección', 'Pendiente sub.', 1, 'Cristina', DE),
    ('18-11-26', 'TORQUE F.C.', 'S/R', '1 manga de arquero — pintitas en la tela', 'Sublimación', 1, 'Sebas', DE),
    ('19-11-26', 'CDP SFJH', '2608', 'Paño para cuellos y puños de 15 camisetas — faltó paño', 'Faltó impresión', 15, 'Cristina', A),
    ('23-11-26', 'ANGELO BARRÍA', '3705', 'T14 — camiseta completa arquero — faltó en stock', 'Faltó impresión', 1, 'Cristina', A),
    ('23-11-26', 'OLD NAWEL', 'S/R', 'Costados: 8 L, 5 XL, 2 XXL y 2 XXXL — mancha en la sublimación', 'Sublimación', 17, 'Sebas', DE),
    ('24-11-26', 'CDP SFJH', '2608', 'TL 1 delantero arquero cuello V + TM FEM 1 delantero ajedrez — pendiente de taller', 'Pendiente sub.', 2, 'Cristina', DE),
    ('27-11-26', 'OLD NAWEL', '3553', 'TL par de costados + TXL 1 costado — pendiente de taller', 'Pendiente sub.', 3, 'Cristina', DE),
    ('27-11-26', 'BOSTON', '3710', 'TS — camiseta de entrenamiento masculina completa — pendiente de ficha (no la ingresaron)', 'Diseño / Ficha', 1, 'Cristina', A),
    ('30-11-26', 'COIPINA UNIDA (SHORT PRIMERA)', 'S/R', '2 shorts T-XL N°6 y 7 — faltó corte', 'Corte', 2, 'Sebas', DE),
    ('30-11-26', 'G18 VIÑA', '3640', 'Par de patas jugador verde azulado + par de patas arquero amarillo — pendiente de sublimación/taller', 'Pendiente sub.', 4, 'Cristina', DE),
]
assert len(NOV) == 28 and sum(r[5] for r in NOV) == 325 and sum(r[7] == A for r in NOV) == 7
# metros del Control de Ploteo (noviembre): producción, reproceso, moldes+muestras+pruebas de color, frenados antes de sublimar
METROS = dict(C=2182.46, D=253.61, E=152.75, J=94.81)
MOTIVO_PRINCIPAL = ('Pendiente sub.', sum(r[4] == 'Pendiente sub.' for r in NOV))
assert MOTIVO_PRINCIPAL[1] == 10

STY = {0: dict(A=90, B=108, C=92, D=108, E=93, F=109, G=95, H=96, I=108, J=97, K=108),
       1: dict(A=98, B=106, C=100, D=106, E=101, F=107, G=103, H=104, I=106, J=105, K=106)}


def istr(ref, s, text):
    return f'<c r="{ref}" s="{s}" t="inlineStr"><is><t xml:space="preserve">{escape(text)}</t></is></c>'


# ---------------------------------------------------------------- hoja Datos: un registro por pedido del chat
p = f'{D}/xl/worksheets/sheet3.xml'
s = open(p, encoding='utf-8').read()
last = max(int(x) for x in re.findall(r'<row r="(\d+)"', s))
assert last == 265, last
rows = []
for k, (fecha, proy, ref, det, mot, pr, por, et) in enumerate(NOV):
    r = last + 1 + k
    st = STY[r % 2]
    cost = pr * (2700 if et == A else 6750)
    rows.append(
        f'<row r="{r}" customFormat="false" ht="18" hidden="false" customHeight="true" outlineLevel="0" collapsed="false">'
        f'<c r="A{r}" s="{st["A"]}"/>' + istr(f'B{r}', st['B'], fecha) + istr(f'C{r}', st['C'], proy) + istr(f'D{r}', st['D'], ref)
        + istr(f'E{r}', st['E'], det) + istr(f'F{r}', st['F'], mot) + f'<c r="G{r}" s="{st["G"]}" t="n"><v>{pr}</v></c>'
        + f'<c r="H{r}" s="{st["H"]}" t="n"><f aca="false">G{r}*IF(K{r}=&quot;Antes de sublimar&quot;,Supuestos!$B$63*1.125,'
          f'IFERROR(VLOOKUP(F{r},Supuestos!$A$29:$B$56,2,0),Supuestos!$C$17))</f><v>{cost}</v></c>'
        + istr(f'I{r}', st['I'], MES) + istr(f'J{r}', st['J'], por) + istr(f'K{r}', st['K'], et) + '</row>')
s = s.replace('</sheetData>', ''.join(rows) + '</sheetData>', 1)
s = s.replace(f'<dimension ref="A1:K{last}"/>', f'<dimension ref="A1:K{last + len(NOV)}"/>', 1)
open(p, 'w', encoding='utf-8').write(s)

# ---------------------------------------------------------------- Datos_Maestro: metros (fila 14) y motivo principal (fila 26)
p = f'{D}/xl/worksheets/sheet1.xml'
s = open(p, encoding='utf-8').read()
STY_M = dict(C=9, D=9, E=10, J=9)          # mismos estilos que la fila de octubre
for c, v in METROS.items():
    old = f'<c r="{c}14" s="18"/>'
    assert old in s, old
    s = s.replace(old, f'<c r="{c}14" s="{STY_M[c]}" t="n"><v>{v}</v></c>', 1)
for old, new in (('<c r="G26" s="30"/>', istr('G26', 25, MOTIVO_PRINCIPAL[0])),
                 ('<c r="H26" s="31"/>', f'<c r="H26" s="26" t="n"><v>{MOTIVO_PRINCIPAL[1]}</v></c>')):
    assert old in s, old
    s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('Datos filas', last + 1, '-', last + len(NOV), '| metros', METROS, '| motivo', MOTIVO_PRINCIPAL)
