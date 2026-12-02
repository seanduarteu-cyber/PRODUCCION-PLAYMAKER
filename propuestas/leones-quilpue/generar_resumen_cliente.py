"""Resumen para el club Los Leones de Quilpué: confirmar cantidades, ver precios y proyectar el convenio 2027.

Uso:
    python3 propuestas/leones-quilpue/generar_resumen_cliente.py

Lee Propuesta_Comercial_Los_Leones_2027.xlsm (precios, kit de las formativas, canje de LNB y LNF y proyección de la tienda)
y crea Resumen_Confirmacion_Los_Leones_2027.xlsx, un archivo corto para el club:
  - CONFIRMACIÓN: resumen del convenio arriba, y debajo las celdas que completa el club: jugadores por categoría (varones y
    damas), prendas del kit de cada jugador, unidades proyectadas de la tienda oficial. Muestra el canje de LNB y LNF.
  - PRECIOS: lista de precios 2027 (público y formativas).
Sin costos ni márgenes. Valores con IVA.
"""

from pathlib import Path

import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

DIR = Path(__file__).parent
FUENTE = DIR / "Propuesta_Comercial_Los_Leones_2027.xlsm"
SALIDA = DIR / "Resumen_Confirmacion_Los_Leones_2027.xlsx"
LOGO = DIR.parent / "_recursos" / "playmaker_logo_horizontal_navy.png"
TIENDA_PRODUCTOS = ["Camiseta de juego primer equipo", "Short de juego primer equipo", "Polera de calentamiento",
                    "Polerón de buzo con cierre", "Polerón hoodie", "Polerón algodón basic", "Polera de algodón",
                    "Cortaviento", "Parka larga impermeable"]

src = openpyxl.load_workbook(FUENTE, data_only=True)

# precios
pr = src["PRECIOS"]
precios, linea = [], None
for r in range(9, pr.max_row + 1):
    nom, pub = pr.cell(r, 2).value, pr.cell(r, 3).value
    if not nom:
        break
    if pub is None:
        linea = nom
        continue
    precios.append((linea, nom, pub, pr.cell(r, 7).value))
precio = {n: (p, f) for _, n, p, f in precios}

# kit de las formativas (primera categoría) y categorías
fo = src["FORMATIVAS 2027"]
kit, categorias, jug = [], [], {}
rama = None
for r in range(6, fo.max_row + 1):
    b, c = fo.cell(r, 2).value, fo.cell(r, 3).value
    if isinstance(b, str) and b.startswith("FORMATIVAS"):
        rama = "damas" if "DAMAS" in b else "varones"
    elif isinstance(b, str) and b.startswith("Sub-") and c:
        if b not in categorias:
            categorias.append(b)
        jug[(b, rama)] = fo.cell(r, 4).value or 0
        cat_actual = b
    if c and rama == "varones" and categorias and categorias[0] == (b or cat_actual) and (fo.cell(r, 5).value or 0) > 0:
        kit.append((c, fo.cell(r, 5).value))
    if b and not str(b).startswith(("Sub-", "Total", "FORMATIVAS")):
        cat_actual = None

# canje de los primeros equipos
canje = []
for hoja, equipo in (("LNB 2027", "LNB, primer equipo masculino"), ("LNF 2027", "LNF, primer equipo femenino")):
    ws = src[hoja]
    t = next(r for r in range(1, ws.max_row + 1) if str(ws.cell(r, 2).value or "").startswith("TOTAL CANJE"))
    canje.append((equipo, ws.cell(t, 5).value, (ws.cell(t, 8).value or 0) + (ws.cell(t, 9).value or 0)))

# proyección de la tienda
ti = src["TIENDA OFICIAL 2027"]
tienda_u = {ti.cell(r, 2).value: (ti.cell(r, 5).value or 0) + (ti.cell(r, 6).value or 0) for r in range(6, 26)}

# ---------------------------------------------------------------- estilos
NAVY = "002060"
f_tit = Font(name="Calibri", size=15, bold=True, color=NAVY)
f_sec = Font(name="Calibri", size=12, bold=True, color=NAVY)
f_cab = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
f_norm = Font(name="Calibri", size=11)
f_bold = Font(name="Calibri", size=11, bold=True)
f_in = Font(name="Calibri", size=12, bold=True, color="0000FF")
f_nota = Font(name="Calibri", size=10, italic=True, color="595959")
f_gran = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
r_cab = PatternFill("solid", fgColor=NAVY)
r_in = PatternFill("solid", fgColor="FFF2CC")
r_sub = PatternFill("solid", fgColor="D9E1F2")
fino = Side(style="thin", color="A6A6A6")
caja = Border(left=fino, right=fino, top=fino, bottom=fino)
PESOS = '"$"#,##0;-"$"#,##0;"-"'
NUM = '#,##0;-#,##0;"-"'
centro = Alignment(horizontal="center", vertical="center", wrap_text=True)
izq = Alignment(horizontal="left", vertical="center", wrap_text=True)


def celda(ws, ref, v, fuente=f_norm, fmt=None, relleno=None, alinear=centro, borde=True):
    c = ws[ref]
    c.value, c.font, c.alignment = v, fuente, alinear
    if fmt:
        c.number_format = fmt
    if relleno:
        c.fill = relleno
    if borde:
        c.border = caja
    return c


def cab(ws, fila, textos, col0=2):
    for i, t in enumerate(textos):
        celda(ws, ws.cell(fila, col0 + i).coordinate, t, f_cab, relleno=r_cab)
    ws.row_dimensions[fila].height = 32


def seccion(ws, fila, texto):
    celda(ws, f"B{fila}", texto, f_sec, alinear=Alignment(vertical="center"), borde=False)
    ws.row_dimensions[fila].height = 22


def encabezado(ws, titulo, bajada):
    im = XLImage(str(LOGO))
    im.height, im.width = 22, int(22 * im.width / im.height)
    ws.add_image(im, "B1")
    ws.row_dimensions[1].height = 24
    celda(ws, "B2", titulo, f_tit, alinear=Alignment(vertical="center"), borde=False)
    celda(ws, "B3", bajada, f_nota, alinear=Alignment(vertical="center"), borde=False)
    ws.column_dimensions["A"].width = 3
    ws.sheet_view.showGridLines = False


wb = openpyxl.Workbook()
ws = wb.active
ws.title = "CONFIRMACIÓN"
encabezado(ws, "LOS LEONES DE QUILPUÉ 2027: CONFIRMACIÓN DE CANTIDADES",
           "Completa las celdas amarillas con las cantidades del club. Todos los valores incluyen IVA y se calculan solos.")

# filas de cada bloque (se calculan antes para que el resumen de arriba las referencie)
R_RES = 5
R_CAT = R_RES + 10
R_KIT = R_CAT + len(categorias) + 4
R_TI = R_KIT + len(kit) + 5
R_CJ = R_TI + len(TIENDA_PRODUCTOS) + 4

# 1. categorías
seccion(ws, R_CAT, "1. JUGADORES POR CATEGORÍA (SERIES FORMATIVAS)")
cab(ws, R_CAT + 1, ["CATEGORÍA", "VARONES", "DAMAS", "TOTAL JUGADORES", "VALOR A PAGAR"])
f0 = R_CAT + 2
KIT_FORM, KIT_PUB = f"$F${R_KIT + 2 + len(kit)}", f"$D${R_KIT + 2 + len(kit)}"
for i, cat in enumerate(categorias):
    f = f0 + i
    celda(ws, f"B{f}", cat, f_bold, alinear=izq)
    celda(ws, f"C{f}", jug.get((cat, "varones"), 0), f_in, NUM, r_in)
    celda(ws, f"D{f}", jug.get((cat, "damas"), 0), f_in, NUM, r_in)
    celda(ws, f"E{f}", f"=N(C{f})+N(D{f})", fmt=NUM)
    celda(ws, f"F{f}", f"=E{f}*{KIT_FORM}", fmt=PESOS)
f1 = f0 + len(categorias) - 1
T_CAT = f1 + 1
celda(ws, f"B{T_CAT}", "TOTAL FORMATIVAS", f_bold, relleno=r_sub, alinear=izq)
for col, fmt in (("C", NUM), ("D", NUM), ("E", NUM), ("F", PESOS)):
    celda(ws, f"{col}{T_CAT}", f"=SUM({col}{f0}:{col}{f1})", f_bold, fmt, r_sub)

# 2. kit
seccion(ws, R_KIT, "2. KIT DE CADA JUGADOR DE LAS SERIES FORMATIVAS")
cab(ws, R_KIT + 1, ["PRODUCTO", "UNIDADES POR JUGADOR", "PRECIO PÚBLICO", "PRECIO FORMATIVAS", "VALOR POR JUGADOR"])
k0 = R_KIT + 2
for i, (prod, u) in enumerate(kit):
    f = k0 + i
    pub, form = precio[prod]
    celda(ws, f"B{f}", prod, alinear=izq)
    celda(ws, f"C{f}", u, f_in, NUM, r_in)
    celda(ws, f"D{f}", pub, fmt=PESOS)
    celda(ws, f"E{f}", form, fmt=PESOS)
    celda(ws, f"F{f}", f"=N(C{f})*E{f}", fmt=PESOS)
k1 = k0 + len(kit) - 1
T_KIT = k1 + 1
celda(ws, f"B{T_KIT}", "VALOR DEL KIT POR JUGADOR", f_bold, relleno=r_sub, alinear=izq)
celda(ws, f"C{T_KIT}", f"=SUM(C{k0}:C{k1})", f_bold, NUM, r_sub)
celda(ws, f"D{T_KIT}", f"=SUMPRODUCT(C{k0}:C{k1},D{k0}:D{k1})", f_bold, PESOS, r_sub)
celda(ws, f"E{T_KIT}", None, relleno=r_sub)
celda(ws, f"F{T_KIT}", f"=SUM(F{k0}:F{k1})", f_bold, PESOS, r_sub)
assert T_KIT == R_KIT + 2 + len(kit)
celda(ws, f"B{T_KIT + 1}", "En la fila del total, PRECIO PÚBLICO muestra lo que costaría el mismo kit a precio público.",
      f_nota, alinear=Alignment(vertical="center"), borde=False)

# 3. tienda
seccion(ws, R_TI, "3. TIENDA OFICIAL: PROYECCIÓN DE VENTA A HINCHAS")
cab(ws, R_TI + 1, ["PRODUCTO", "PRECIO PÚBLICO", "UNIDADES PROYECTADAS", "VENTA PROYECTADA"])
t0 = R_TI + 2
for i, prod in enumerate(TIENDA_PRODUCTOS):
    f = t0 + i
    celda(ws, f"B{f}", prod, alinear=izq)
    celda(ws, f"C{f}", precio[prod][0], fmt=PESOS)
    celda(ws, f"D{f}", tienda_u.get(prod, 0), f_in, NUM, r_in)
    celda(ws, f"E{f}", f"=N(D{f})*C{f}", fmt=PESOS)
t1 = t0 + len(TIENDA_PRODUCTOS) - 1
T_TI = t1 + 1
celda(ws, f"B{T_TI}", "TOTAL TIENDA OFICIAL", f_bold, relleno=r_sub, alinear=izq)
celda(ws, f"C{T_TI}", None, relleno=r_sub)
celda(ws, f"D{T_TI}", f"=SUM(D{t0}:D{t1})", f_bold, NUM, r_sub)
celda(ws, f"E{T_TI}", f"=SUM(E{t0}:E{t1})", f_bold, PESOS, r_sub)

# 4. canje
seccion(ws, R_CJ, "4. CANJE PARA LOS PRIMEROS EQUIPOS (SIN COSTO PARA EL CLUB)")
cab(ws, R_CJ + 1, ["EQUIPO", "PRENDAS", "VALOR A PRECIO PÚBLICO"])
c0 = R_CJ + 2
for i, (eq, u, v) in enumerate(canje):
    f = c0 + i
    celda(ws, f"B{f}", eq, alinear=izq)
    celda(ws, f"C{f}", u, fmt=NUM)
    celda(ws, f"D{f}", v, fmt=PESOS)
T_CJ = c0 + len(canje)
celda(ws, f"B{T_CJ}", "TOTAL CANJE", f_bold, relleno=r_sub, alinear=izq)
celda(ws, f"C{T_CJ}", f"=SUM(C{c0}:C{T_CJ - 1})", f_bold, NUM, r_sub)
celda(ws, f"D{T_CJ}", f"=SUM(D{c0}:D{T_CJ - 1})", f_bold, PESOS, r_sub)
celda(ws, f"B{T_CJ + 1}", "Según la solicitud de indumentaria del club, con su detalle por prenda y talla en la propuesta "
                         "comercial.", f_nota, alinear=Alignment(vertical="center"), borde=False)

# resumen arriba
seccion(ws, R_RES, "RESUMEN DEL CONVENIO 2027")
cab(ws, R_RES + 1, ["CONCEPTO", "VALOR"])
ws.merge_cells(f"C{R_RES + 1}:D{R_RES + 1}")
filas_res = [
    ("Jugadores de las series formativas", f"=E{T_CAT}", NUM, f_norm),
    ("Compra de las series formativas (a precio formativas)", f"=F{T_CAT}", PESOS, f_bold),
    ("Ahorro de las formativas frente al precio público", f"=E{T_CAT}*({KIT_PUB}-{KIT_FORM})", PESOS, f_norm),
    ("Canje para LNB y LNF, sin costo (a precio público)", f"=D{T_CJ}", PESOS, f_bold),
    ("Venta proyectada de la tienda oficial a hinchas", f"=E{T_TI}", PESOS, f_bold),
    ("VALOR TOTAL DE LA INDUMENTARIA DEL CLUB 2027", f"=F{T_CAT}+D{T_CJ}+E{T_TI}", PESOS, f_gran),
]
for i, (txt, fml, fmt, fuente) in enumerate(filas_res):
    f = R_RES + 2 + i
    relleno = r_cab if fuente is f_gran else None
    celda(ws, f"B{f}", txt, fuente, relleno=relleno, alinear=izq)
    celda(ws, f"C{f}", fml, fuente, fmt, relleno)
    celda(ws, f"D{f}", None, relleno=relleno)
    ws.merge_cells(f"C{f}:D{f}")
    ws.row_dimensions[f].height = 20
ws.row_dimensions[R_RES + 7].height = 24
assert R_RES + 2 + len(filas_res) < R_CAT

for col, w in zip("BCDEF", (52, 16, 16, 18, 18)):
    ws.column_dimensions[col].width = w
ws.page_setup.orientation = "portrait"
ws.page_setup.paperSize = ws.PAPERSIZE_A4
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 1
ws.print_area = f"A1:F{T_CJ + 1}"

# ---------------------------------------------------------------- PRECIOS
pw = wb.create_sheet("PRECIOS")
encabezado(pw, "LISTA DE PRECIOS 2027", "Valores con IVA. Precio público: tienda oficial (hinchas). Precio formativas: compra del "
                                        "club para sus series formativas.")
cab(pw, 5, ["PRODUCTO", "PRECIO PÚBLICO", "PRECIO FORMATIVAS"])
r, l_ant = 6, None
for l, nom, pub, form in precios:
    if l != l_ant:
        celda(pw, f"B{r}", l, Font(name="Calibri", size=10, bold=True, color=NAVY), relleno=r_sub, alinear=izq)
        celda(pw, f"C{r}", None, relleno=r_sub)
        celda(pw, f"D{r}", None, relleno=r_sub)
        r += 1
        l_ant = l
    celda(pw, f"B{r}", nom, alinear=izq)
    celda(pw, f"C{r}", pub, fmt=PESOS)
    celda(pw, f"D{r}", form, fmt=PESOS)
    r += 1
for col, w in zip("BCD", (44, 18, 18)):
    pw.column_dimensions[col].width = w
pw.page_setup.paperSize = pw.PAPERSIZE_A4
pw.sheet_properties.pageSetUpPr.fitToPage = True
pw.page_setup.fitToWidth, pw.page_setup.fitToHeight = 1, 1
wb.active = 0
wb.save(SALIDA)
print(f"OK  {SALIDA.name}: {len(categorias)} categorías, kit de {len(kit)} prendas, {len(TIENDA_PRODUCTOS)} productos en tienda")
