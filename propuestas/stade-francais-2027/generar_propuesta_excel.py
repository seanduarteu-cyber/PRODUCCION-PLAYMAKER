"""Propuesta comercial 2027 para Stade Français en Excel, con el formato de la propuesta de Los Leones.

Uso:
    python3 propuestas/stade-francais-2027/generar_propuesta_excel.py

Crea Propuesta_Comercial_Stade_Francais_2027.xlsm con los productos de la propuesta gráfica (18 fichas):
  - RESUMEN: por línea y sección, canje y compras del 1° y del 2° semestre, total del convenio (neto e IVA), canje
    futuro del seven, resumen del canje por volumen y valor por producto. Vínculo GENERAR PDF PARA EL CLUB (macro):
    exporta a PDF todas las hojas visibles menos COSTOS y SIMULACIÓN NEGOCIO.
  - CONFIGURACIÓN (uso interno, no va en el PDF): todos los porcentajes del convenio en un solo lugar (IVA, descuentos,
    royalty de la tienda, tramos de canje y supuestos de la simulación); las demás hojas los toman de aquí.
  - CANJE POR VOLUMEN: el canje se gana con las compras de las categorías (no con las ventas de la tienda), con tramos
    de % de canje según el volumen (meta: 1 de canje por cada 4 de compras). Compara el canje ganado con el del primer equipo masculino, calcula las compras
    necesarias y el saldo que queda para el canje futuro del seven.
  - PRECIOS: tres precios por producto (con IVA): público (socios e hinchas, preventa web), primer equipo (compras de
    los jugadores del primer equipo fuera del canje) y categorías (compra única por categoría). Los dos últimos salen
    del público con su descuento, terminados en 900.
  - PRIMER EQUIPO 2027: canje del primer equipo masculino (jugadores y cuerpo técnico), por producto, con el semestre
    de entrega y el valor a precio público.
  - SEVEN 2027: canje futuro de la indumentaria de seven del primer equipo; se entrega en la medida en que el saldo
    del canje por volumen lo cubre.
  - CATEGORÍAS 2027: compra de galos, femenino y menores a precio categorías: jugadores, producto, unidades por
    jugador y semestre de compra.
  - TIENDA OFICIAL 2027: venta a socios e hinchas a precio público, con unidades por semestre. No cuenta para el canje:
    genera un royalty para el club sobre la venta neta, válido solo para la temporada 2027, que se restituye en dinero
    o en compras (con un adicional). La camiseta primer equipo (estándar superior) va destacada como producto para
    todo el club; las categorías compran la camiseta de categorías.
  - SIMULACIÓN NEGOCIO y COSTOS (uso interno, no van en el PDF).
Las cantidades por defecto son supuestos a confirmar con el club (minuta del 19 de noviembre). Si la planilla ya
existe, se conservan los valores de las celdas editables (amarillas).
"""

import sys
from pathlib import Path

import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink

DIR = Path(__file__).parent
sys.path.insert(0, str(DIR.parent))
from vba_proyecto import agregar_vba  # noqa: E402

SALIDA = DIR / "Propuesta_Comercial_Stade_Francais_2027.xlsm"
LOGO = DIR.parent / "_recursos" / "playmaker_logo_horizontal_navy.png"
IVA = 0.19
DESCUENTOS = {"primer": 0.20, "categorias": 0.15}
S1, S2 = "1° SEMESTRE", "2° SEMESTRE"

# clave: (nombre, línea, precio público con IVA, costo unitario neto de referencia o None)
# Precios de la lista de rugby 2027 (Gauchos) para los productos equivalentes; costos de referencia de Los Leones.
PRODUCTOS = {
    "cam_pe_local": ("Camiseta de juego primer equipo local", "Juego", 29900, 14653),
    "cam_pe_visita": ("Camiseta de juego primer equipo visita", "Juego", 29900, 14653),
    "cam_cat": ("Camiseta de juego local categorías", "Juego", 26900, 14653),
    "cam_alt": ("Camiseta de juego alternativa", "Juego", 29900, 14653),
    "cam_galos": ("Camiseta edición especial Galos", "Juego", 29900, 14653),
    "cam_seven": ("Camiseta de seven sin mangas", "Juego", 27900, 14653),
    "short": ("Short de juego", "Juego", 19900, 11600),
    "medias": ("Medias de juego", "Juego", 10900, 5000),
    "pol_ent": ("Polera de entrenamiento", "Entrenamiento", 22900, 10531),
    "pol_medio": ("Polerón medio cierre", "Entrenamiento", 34900, 15000),
    "sudadera": ("Sudadera sin mangas", "Entrenamiento", 21900, 10008),
    "peto": ("Peto de entrenamiento", "Entrenamiento", 12900, None),
    "buzo": ("Buzo de presentación (polerón y pantalón)", "Presentación y abrigo", 59900, 25000),
    "pant_buzo": ("Pantalón de buzo", "Presentación y abrigo", 25900, 13000),
    "polo": ("Polo piqué", "Presentación y abrigo", 23900, 13000),
    "clasica": ("Polera rugby clásica manga larga", "Presentación y abrigo", 28900, None),
    "casaca": ("Casaca con capucha", "Presentación y abrigo", 40900, 16000),
    "parka": ("Parka larga", "Presentación y abrigo", 79900, 35000),
    "retro": ("Polera retro", "Socios e hinchas", 24900, None),
    "hoodie": ("Polerón hoodie retro", "Socios e hinchas", 31900, 15000),
    "basic": ("Polerón algodón basic", "Socios e hinchas", 22900, 12000),
}
LINEAS = ["Juego", "Entrenamiento", "Presentación y abrigo", "Socios e hinchas"]
# Camiseta primer equipo: estándar superior, producto destacado para todo el club
DESTACADOS = {"cam_pe_local", "cam_pe_visita"}
OBS_PRECIO = {
    "cam_pe_local": "Estándar primer equipo: insignia estampada texturizada, franja antideslizante en la basta y elástico "
                    "antideslizante. Producto destacado para todo el club.",
    "cam_pe_visita": "Estándar primer equipo: insignia estampada texturizada, franja antideslizante en la basta y elástico "
                     "antideslizante. Producto destacado para todo el club.",
    "cam_cat": "Camiseta de jugador para las categorías.",
}

# hojas de canje: (hoja, título, bajada, [(sección, personas, [(producto, unidades por persona, semestre)])])
CANJE_PE = ("PRIMER EQUIPO 2027", "PRIMER EQUIPO MASCULINO 2027: CANJE",
            "Jugadores y cuerpo técnico. Canje (100% de descuento) a precio público, ganado con el volumen de compras "
            "(hoja CANJE POR VOLUMEN). Celdas amarillas editables.",
            [("JUGADORES", 25, [("cam_pe_local", 1, S1), ("cam_pe_visita", 1, S1), ("short", 1, S1), ("medias", 2, S1),
                                ("pol_ent", 1, S1), ("pol_medio", 1, S1), ("polo", 1, S1)]),
             ("CUERPO TÉCNICO", 6, [("polo", 1, S1), ("pol_ent", 1, S1), ("pol_medio", 1, S1)])])
CANJE_SEVEN = ("SEVEN 2027", "SEVEN DEL PRIMER EQUIPO 2027: CANJE FUTURO",
               "Canje futuro: se entrega en la medida en que el saldo del canje por volumen lo cubre (hoja CANJE POR "
               "VOLUMEN). Celdas amarillas editables.",
               [("JUGADORES DE SEVEN", 20, [("cam_seven", 1, S2), ("short", 0, S2), ("medias", 0, S2)])])
# categorías que compran: (grupo, [(categoría, jugadores) o (categoría, jugadores, kit propio)], kit del grupo)
# kit: [(producto, unidades por jugador)]. Cantidades según la planilla revisada por Sean el 1 de diciembre.
KIT_JUEGO = [("cam_cat", 1), ("short", 1), ("medias", 1)]
CATEGORIAS = [
    ("GALOS +45", [("Galos +45", 35)], [("cam_galos", 1), ("short", 1), ("medias", 1)]),
    ("GALAS (FEMENINO)", [("Galas equipo 1", 30),
                          ("Galas equipo 2", 30, [("cam_cat", 1), ("short", 0), ("medias", 0)]),
                          ("Galas equipo 3", 0)], KIT_JUEGO),
    ("MENORES", [(f"M{n}", j) for n, j in ((5, 15), (6, 15), (7, 15), (8, 15), (9, 15), (10, 15), (11, 15), (12, 20),
                                            (13, 20), (14, 20), (16, 30), (18, 30))] + [("Galas menores", 20)], KIT_JUEGO),
    ("ADULTOS (INTERMEDIA Y PREINTERMEDIA)", [("Intermedia", 25), ("Preintermedia", 25)], KIT_JUEGO),
]
FILAS_LIBRES = 1
TIENDA_INICIAL = {k: (20, 0) for k in PRODUCTOS}  # unidades 1° y 2° semestre (planilla de Sean del 1 de diciembre)
TRAMOS = [(0, 0.15), (15_000_000, 0.20), (25_000_000, 0.25)]  # compras desde (con IVA), % de canje sobre las compras
ROYALTY = 0.12  # royalty para el club sobre la venta neta de la tienda oficial (planilla de Sean del 1 de diciembre)
BONO_ROYALTY = 0.20  # adicional sobre el royalty si el club lo restituye en compras
HOJA_CONF = "CONFIGURACIÓN"  # todos los porcentajes del convenio (uso interno, no va en el PDF)
SUPUESTOS_SIM = [("venta_tienda", "Venta efectiva de la tienda oficial (% de las unidades proyectadas)", 1.0),
                 ("otros", "Otros costos del negocio (% de las ventas netas: despacho, comisiones, etc.)", 0.0)]
HOJA_CANJE, HOJA_PRECIOS, HOJA_CAT, HOJA_TIENDA = "CANJE POR VOLUMEN", "PRECIOS", "CATEGORÍAS 2027", "TIENDA OFICIAL 2027"
HOJA_SIM, HOJA_COSTOS = "SIMULACIÓN NEGOCIO", "COSTOS"

MACRO_PDF = """' Genera el PDF de la propuesta para el club: todas las hojas visibles menos las internas (COSTOS,
' SIMULACION NEGOCIO y CONFIGURACION).
Sub GenerarPDFClub()
    Dim hojas() As Variant, n As Integer, ws As Worksheet, ruta As String, activa As Worksheet
    Set activa = ActiveSheet
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name <> "COSTOS" And InStr(1, ws.Name, "NEGOCIO", vbTextCompare) = 0 And _
           InStr(1, ws.Name, "CONFIGURACI", vbTextCompare) = 0 And ws.Visible = xlSheetVisible Then
            n = n + 1
            ReDim Preserve hojas(1 To n)
            hojas(n) = ws.Name
        End If
    Next ws
    ruta = ThisWorkbook.Path & Application.PathSeparator & "Propuesta_Comercial_Stade_Francais_2027.pdf"
    ThisWorkbook.Worksheets(hojas).Select
    ActiveSheet.ExportAsFixedFormat Type:=xlTypePDF, Filename:=ruta, Quality:=xlQualityStandard, _
        IncludeDocProperties:=True, IgnorePrintAreas:=False, OpenAfterPublish:=True
    activa.Select
    MsgBox "PDF guardado en: " & ruta, vbInformation, "PDF para el club"
End Sub
"""
EVENTO_VINCULO = """' El vinculo GENERAR PDF de la hoja RESUMEN (su texto de ayuda dice PDF) corre la macro.
Private Sub Workbook_SheetFollowHyperlink(ByVal Sh As Object, ByVal Target As Hyperlink)
    If InStr(1, Target.ScreenTip, "PDF", vbTextCompare) > 0 Then GenerarPDFClub
End Sub
"""

NAVY = "002060"
f_tit = Font(name="Calibri", size=14, bold=True, color=NAVY)
f_sec = Font(name="Calibri", size=12, bold=True, color=NAVY)
f_cab = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
f_norm = Font(name="Calibri", size=11)
f_input = Font(name="Calibri", size=11, color="0000FF")
f_tot = Font(name="Calibri", size=11, bold=True)
f_gran = Font(name="Calibri", size=12, bold=True, color="FFFFFF")
f_nota = Font(name="Calibri", size=10, italic=True, color="595959")
f_linea = Font(name="Calibri", size=10, bold=True, color=NAVY)
r_cab = PatternFill("solid", fgColor=NAVY)
r_input = PatternFill("solid", fgColor="FFF2CC")
r_sub = PatternFill("solid", fgColor="D9E1F2")
r_gran = PatternFill("solid", fgColor=NAVY)
r_rojo = PatternFill("solid", fgColor="F8CBAD")
r_verde = PatternFill("solid", fgColor="C6EFCE")
fino = Side(style="thin", color="A6A6A6")
caja = Border(left=fino, right=fino, top=fino, bottom=fino)
PESOS = '"$"#,##0;-"$"#,##0;"-"'
NUM = '#,##0;-#,##0;"-"'
PCT = '0.0%;-0.0%;"-"'
PROP = '"1 a "0.0'
centro = Alignment(horizontal="center", vertical="center", wrap_text=True)
izq = Alignment(horizontal="left", vertical="center", wrap_text=True)
nota = Alignment(vertical="center")


def nombre(k):
    return PRODUCTOS[k][0]


def q(hoja):
    return f"'{hoja}'"


def leer_previo():
    """Valores de las celdas editables (fuente azul) de la planilla anterior, por hoja y celda."""
    if not SALIDA.exists():
        return {}
    wb = openpyxl.load_workbook(SALIDA)
    previo = {}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                col = c.font.color.rgb if c.font is not None and c.font.color is not None else None
                if isinstance(col, str) and col[-6:] == "0000FF" and c.value is not None:
                    previo[(ws.title, c.coordinate)] = c.value
    return previo


PREVIO = leer_previo()


def celda(ws, ref, valor, fuente=f_norm, formato=None, relleno=None, alinear=centro, borde=True):
    c = ws[ref]
    c.value, c.font, c.alignment = valor, fuente, alinear
    if formato:
        c.number_format = formato
    if relleno:
        c.fill = relleno
    if borde:
        c.border = caja
    return c


def entrada(ws, ref, valor, formato=None, alinear=centro):
    return celda(ws, ref, PREVIO.get((ws.title, ref), valor), f_input, formato, r_input, alinear)


def cabecera(ws, fila, col0, textos, alto=34):
    for k, t in enumerate(textos):
        celda(ws, ws.cell(fila, col0 + k).coordinate, t, f_cab, relleno=r_cab)
    ws.row_dimensions[fila].height = alto


def encabezado(ws, titulo, bajada):
    if LOGO.exists():
        im = XLImage(str(LOGO))
        im.height, im.width = 20, int(20 * im.width / im.height)
        ws.add_image(im, "B1")
    celda(ws, "B2", titulo, f_tit, alinear=nota, borde=False)
    celda(ws, "B3", bajada, f_nota, alinear=nota, borde=False)
    ws.row_dimensions[1].height = 20
    ws.column_dimensions["A"].width = 3


def subtitulo(ws, fila, texto, col_ini, col_fin):
    celda(ws, f"{col_ini}{fila}", texto, f_linea, relleno=r_sub, alinear=izq)
    for k in range(ord(col_ini) + 1, ord(col_fin) + 1):
        celda(ws, f"{chr(k)}{fila}", None, relleno=r_sub)


def anchos(ws, cols, valores):
    for col, ancho in zip(cols, valores):
        ws.column_dimensions[col].width = ancho


def validar_lista(ws, rango, formula):
    dv = DataValidation(type="list", formula1=formula, allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(rango)


wb = openpyxl.Workbook()
rs = wb.active
rs.title = "RESUMEN"
cf = wb.create_sheet(HOJA_CONF)
sn = wb.create_sheet(HOJA_SIM)
cj = wb.create_sheet(HOJA_CANJE)
pr = wb.create_sheet(HOJA_PRECIOS)
hojas_canje = {CANJE_PE[0]: wb.create_sheet(CANJE_PE[0]), CANJE_SEVEN[0]: wb.create_sheet(CANJE_SEVEN[0])}
ct = wb.create_sheet(HOJA_CAT)
ti = wb.create_sheet(HOJA_TIENDA)
co = wb.create_sheet(HOJA_COSTOS)

# ---------------------------------------------------------------- COSTOS (primero: su lista de productos alimenta las listas)
PRIMERA_CO = 6
FILA_CO = {k: PRIMERA_CO + i for i, k in enumerate(PRODUCTOS)}
ULTIMA_CO = PRIMERA_CO + len(PRODUCTOS) - 1
LISTA_PRODUCTOS = f"{HOJA_COSTOS}!$B${PRIMERA_CO}:$B${ULTIMA_CO}"
COSTO = lambda ref: f"IFERROR(VLOOKUP({ref},{HOJA_COSTOS}!$B${PRIMERA_CO}:$D${ULTIMA_CO},3,0),0)"  # noqa: E731

# ---------------------------------------------------------------- CONFIGURACIÓN (todos los porcentajes del convenio)
encabezado(cf, "CONFIGURACIÓN: PORCENTAJES DEL CONVENIO (USO INTERNO, NO VA EN EL PDF)",
           "Todos los porcentajes en un solo lugar: las demás hojas los toman de aquí. Celdas amarillas editables.")
cabecera(cf, 5, 2, ["PARÁMETRO", "VALOR", "DÓNDE SE USA"], alto=26)
CONF = {}
r = 6
for clave_c, txt, v, uso in [
    ("PRECIOS", None, None, None),
    ("iva", "IVA", IVA, "Precios, resumen, costos y simulación"),
    ("d_pe", "Descuento general primer equipo (sobre el precio público)", DESCUENTOS["primer"], "PRECIOS: precio primer equipo"),
    ("d_cat", "Descuento general categorías (sobre el precio público)", DESCUENTOS["categorias"], "PRECIOS: precio categorías"),
    ("TIENDA OFICIAL", None, None, None),
    ("royalty", "Royalty para el club sobre la venta neta (sin IVA) de la tienda oficial, válido solo para la temporada 2027",
     ROYALTY, "TIENDA OFICIAL, RESUMEN y SIMULACIÓN NEGOCIO"),
    ("bono_roy", "Adicional sobre el royalty si el club lo restituye en compras", BONO_ROYALTY,
     "TIENDA OFICIAL, RESUMEN y SIMULACIÓN NEGOCIO"),
    ("forma_roy", "Forma de restitución del royalty considerada en la simulación (DINERO o COMPRAS)", "DINERO",
     "SIMULACIÓN NEGOCIO"),
    ("SIMULACIÓN DEL NEGOCIO", None, None, None),
    ("venta_tienda", "Venta efectiva de la tienda oficial (% de las unidades proyectadas)", 1.0, "SIMULACIÓN NEGOCIO"),
    ("otros", "Otros costos del negocio (% de las ventas netas: despacho, comisiones, etc.)", 0.0, "SIMULACIÓN NEGOCIO"),
]:
    if txt is None:
        subtitulo(cf, r, clave_c, "B", "D")
    else:
        celda(cf, f"B{r}", txt, alinear=izq)
        entrada(cf, f"C{r}", v, None if isinstance(v, str) else "0%")
        if isinstance(v, str):
            validar_lista(cf, f"C{r}", '"DINERO,COMPRAS"')
        celda(cf, f"D{r}", uso, f_nota, alinear=izq)
        CONF[clave_c] = f"{q(HOJA_CONF)}!$C${r}"
    r += 1
r += 1
subtitulo(cf, r, "CANJE POR VOLUMEN (SOLO COMPRAS DE LAS CATEGORÍAS)", "B", "D")
r += 1
cabecera(cf, r, 2, ["TRAMO", "COMPRAS DESDE (CON IVA)", "% DE CANJE SOBRE LAS COMPRAS"], alto=30)
r += 1
CONF_TRAMOS = []
for i, (desde, pct) in enumerate(TRAMOS):
    celda(cf, f"B{r}", f"Tramo {i + 1}", f_tot)
    if i == 0:
        celda(cf, f"C{r}", 0, formato='"$"#,##0')
    else:
        entrada(cf, f"C{r}", desde, PESOS)
    entrada(cf, f"D{r}", pct, "0%")
    CONF_TRAMOS.append((f"{q(HOJA_CONF)}!$C${r}", f"{q(HOJA_CONF)}!$D${r}"))
    r += 1
celda(cf, f"B{r}", "Meta del convenio: 1 de canje por cada 4 de compras (25%). Las ventas de la tienda oficial no cuentan "
                   "para el canje: generan el royalty para el club.", f_nota, alinear=nota, borde=False)
anchos(cf, "BCD", (66, 18, 42))

# ---------------------------------------------------------------- PRECIOS
encabezado(pr, "PRECIOS POR PRODUCTO 2027", "Tres precios con IVA: público (socios e hinchas, preventa web), primer equipo "
                                            "(compras de los jugadores del primer equipo fuera del canje) y categorías "
                                            "(compra única por categoría). Los dos últimos se calculan con su descuento y "
                                            "terminan en 900.")
celda(pr, "B4", "IVA", f_tot, alinear=izq)
celda(pr, "C4", f"={CONF['iva']}", formato="0%")
celda(pr, "B5", "Descuento general primer equipo", f_tot, alinear=izq)
celda(pr, "C5", f"={CONF['d_pe']}", formato="0%")
celda(pr, "B6", "Descuento general categorías", f_tot, alinear=izq)
celda(pr, "C6", f"={CONF['d_cat']}", formato="0%")
celda(pr, "D5", "Se aplica a los productos que no tienen un descuento propio en su columna de descuento.", f_nota,
      alinear=nota, borde=False)
IVA_REF = f"{HOJA_PRECIOS}!$C$4"
ROY, BONO, FORMA_ROY = CONF["royalty"], CONF["bono_roy"], CONF["forma_roy"]
r_dest = PatternFill("solid", fgColor="FFE699")
f_dest = Font(name="Calibri", size=11, bold=True, color=NAVY)
cabecera(pr, 8, 2, ["PRODUCTO", "PRECIO PÚBLICO (SOCIOS E HINCHAS)", "DESCUENTO PRIMER EQUIPO", "PRECIO PRIMER EQUIPO",
                    "DESCUENTO CATEGORÍAS", "PRECIO CATEGORÍAS", "OBSERVACIONES"], alto=40)


def con_descuento(fila, col_desc, general):
    neto = f'N(C{fila})*(1-IF({col_desc}{fila}="",{general},{col_desc}{fila}))'
    return f"=IF({neto}<=0,0,MAX(0,ROUND(({neto}-900)/1000,0)*1000+900))"


FILA_PRECIO, r = {}, 9
for linea in LINEAS:
    subtitulo(pr, r, linea.upper(), "B", "H")
    r += 1
    for k, (nom, lin, publico, _c) in PRODUCTOS.items():
        if lin != linea:
            continue
        FILA_PRECIO[k] = r
        celda(pr, f"B{r}", nom, f_dest if k in DESTACADOS else f_norm, relleno=r_dest if k in DESTACADOS else None, alinear=izq)
        entrada(pr, f"C{r}", publico, PESOS)
        entrada(pr, f"D{r}", None, "0%")
        celda(pr, f"E{r}", con_descuento(r, "D", "$C$5"), formato=PESOS)
        entrada(pr, f"F{r}", None, "0%")
        celda(pr, f"G{r}", con_descuento(r, "F", "$C$6"), formato=PESOS)
        entrada(pr, f"H{r}", OBS_PRECIO.get(k), alinear=izq)
        if k in DESTACADOS:
            pr.row_dimensions[r].height = 45
        r += 1
ULTIMA_PRECIO = r - 1
celda(pr, f"B{r + 1}", "Precio público: socios e hinchas que compran en la tienda oficial (preventa web). Precio primer "
                       "equipo: precio de entrada para los jugadores del primer equipo. Precio categorías: compra única de "
                       "cada categoría.", f_nota, alinear=nota, borde=False)
anchos(pr, "BCDEFGH", (42, 18, 14, 16, 14, 16, 60))
pr.freeze_panes = "C9"
TABLA_PRECIOS = f"{HOJA_PRECIOS}!$B$9:$G${ULTIMA_PRECIO}"
P_PUB = lambda ref: f"IFERROR(VLOOKUP({ref},{TABLA_PRECIOS},2,0),0)"  # noqa: E731
P_CAT = lambda ref: f"IFERROR(VLOOKUP({ref},{TABLA_PRECIOS},6,0),0)"  # noqa: E731

# ---------------------------------------------------------------- hojas de canje (primer equipo y seven)
# columnas: B producto, C personas, D unidades por persona, E total, F canje en, G precio público,
#           H valor canje 1°, I valor canje 2°, J costo unitario, K costo 1°, L costo 2°
RANGOS_CANJE = {}  # hoja -> {"secciones": [(sección, f0, f1)], "total": fila}
for hoja, titulo, bajada, secciones in (CANJE_PE, CANJE_SEVEN):
    ws = hojas_canje[hoja]
    encabezado(ws, titulo, bajada)
    cabecera(ws, 5, 2, ["PRODUCTO PLAYMAKER", "PERSONAS", "UNIDADES POR PERSONA", "TOTAL UNIDADES", "CANJE EN",
                        "PRECIO PÚBLICO", "VALOR CANJE 1° SEMESTRE", "VALOR CANJE 2° SEMESTRE",
                        "COSTO UNITARIO (INTERNO)", "COSTO 1° SEMESTRE (INTERNO)", "COSTO 2° SEMESTRE (INTERNO)"], alto=40)
    r, info = 6, {"secciones": []}
    for seccion, personas, filas in secciones:
        subtitulo(ws, r, seccion, "B", "L")
        r += 1
        f0 = r
        for k, unidades, sem in filas + [(None, 0, S1)] * FILAS_LIBRES:
            entrada(ws, f"B{r}", nombre(k) if k else None, alinear=izq)
            if r == f0:
                entrada(ws, f"C{r}", personas, NUM)
            else:
                celda(ws, f"C{r}", f"=C{f0}", formato=NUM)
            entrada(ws, f"D{r}", unidades if k else None, NUM)
            celda(ws, f"E{r}", f"=N(C{r})*N(D{r})", formato=NUM)
            entrada(ws, f"F{r}", sem)
            celda(ws, f"G{r}", f'=IF(B{r}="",0,{P_PUB(f"B{r}")})', formato=PESOS)
            celda(ws, f"H{r}", f'=IF(F{r}="{S1}",E{r}*G{r},0)', formato=PESOS)
            celda(ws, f"I{r}", f'=IF(F{r}="{S2}",E{r}*G{r},0)', formato=PESOS)
            celda(ws, f"J{r}", f'=IF(B{r}="",0,{COSTO(f"B{r}")})', formato=PESOS)
            celda(ws, f"K{r}", f'=IF(F{r}="{S1}",E{r}*J{r},0)', formato=PESOS)
            celda(ws, f"L{r}", f'=IF(F{r}="{S2}",E{r}*J{r},0)', formato=PESOS)
            r += 1
        f1 = r - 1
        celda(ws, f"B{r}", f"Total {seccion.lower()}", f_tot, relleno=r_sub, alinear=izq)
        celda(ws, f"C{r}", None, relleno=r_sub)
        celda(ws, f"D{r}", None, relleno=r_sub)
        celda(ws, f"E{r}", f"=SUM(E{f0}:E{f1})", f_tot, NUM, r_sub)
        celda(ws, f"F{r}", None, relleno=r_sub)
        celda(ws, f"G{r}", None, relleno=r_sub)
        for col in "HIKL":
            celda(ws, f"{col}{r}", f"=SUM({col}{f0}:{col}{f1})", f_tot, PESOS, r_sub)
        celda(ws, f"J{r}", None, relleno=r_sub)
        info["secciones"].append((seccion, f0, f1, r))
        validar_lista(ws, f"B{f0}:B{f1}", f"={LISTA_PRODUCTOS}")
        validar_lista(ws, f"F{f0}:F{f1}", f'"{S1},{S2}"')
        r += 2
    tot = r
    filas_tot = [s[3] for s in info["secciones"]]
    celda(ws, f"B{tot}", "TOTAL CANJE (PRECIO PÚBLICO, CON IVA)", f_gran, relleno=r_gran, alinear=izq)
    for col in "CDFGJ":
        celda(ws, f"{col}{tot}", None, relleno=r_gran)
    celda(ws, f"E{tot}", "=" + "+".join(f"E{x}" for x in filas_tot), f_gran, NUM, r_gran)
    for col in "HIKL":
        celda(ws, f"{col}{tot}", "=" + "+".join(f"{col}{x}" for x in filas_tot), f_gran, PESOS, r_gran)
    ws.row_dimensions[tot].height = 22
    celda(ws, f"B{tot + 1}", "Canje total", f_tot, alinear=izq)
    celda(ws, f"C{tot + 1}", f"=H{tot}+I{tot}", f_tot, PESOS)
    info["total"] = tot
    RANGOS_CANJE[hoja] = info
    anchos(ws, "BCDEFGHIJKL", (42, 11, 13, 12, 15, 14, 16, 16, 14, 15, 15))
    ws.freeze_panes = "C6"
    ws.print_area = f"A1:I{tot + 1}"
PE, SV = RANGOS_CANJE[CANJE_PE[0]], RANGOS_CANJE[CANJE_SEVEN[0]]
HPE, HSV = q(CANJE_PE[0]), q(CANJE_SEVEN[0])
CANJE_PE_TOTAL = f"({HPE}!H{PE['total']}+{HPE}!I{PE['total']})"
CANJE_SV_TOTAL = f"({HSV}!H{SV['total']}+{HSV}!I{SV['total']})"

# ---------------------------------------------------------------- CATEGORÍAS
# columnas: B categoría, C producto, D jugadores, E unidades por jugador, F total, G compra en, H precio público,
#           I precio categorías, J valor a pagar, K costo unitario, L costo 1°, M costo 2°
encabezado(ct, "CATEGORÍAS 2027: COMPRA A PRECIO CATEGORÍAS",
           "Compra única de cada categoría: galos, galas, menores y adultos. Celdas amarillas: jugadores, producto (lista "
           "desplegable), unidades por jugador y semestre de compra. El precio viene de la hoja PRECIOS.")
cabecera(ct, 5, 2, ["CATEGORÍA", "PRODUCTO PLAYMAKER", "JUGADORES", "UNIDADES POR JUGADOR", "TOTAL UNIDADES", "COMPRA EN",
                    "PRECIO PÚBLICO", "PRECIO CATEGORÍAS", "VALOR A PAGAR", "COSTO UNITARIO (INTERNO)",
                    "COSTO 1° SEMESTRE (INTERNO)", "COSTO 2° SEMESTRE (INTERNO)"], alto=40)
r, CAT_INFO = 6, []  # [(grupo, [(categoría, f0, f1, fila total)], fila total grupo)]
for grupo, cats, kit in CATEGORIAS:
    subtitulo(ct, r, grupo, "B", "M")
    r += 1
    filas_grupo = []
    for cat, jugadores, *kit_propio in cats:
        f0 = r
        for i, (k, u) in enumerate((kit_propio[0] if kit_propio else kit) + [(None, 0)] * FILAS_LIBRES):
            celda(ct, f"B{r}", cat if i == 0 else None, f_tot if i == 0 else f_norm, alinear=izq)
            entrada(ct, f"C{r}", nombre(k) if k else None, alinear=izq)
            if i == 0:
                entrada(ct, f"D{r}", jugadores, NUM)
            else:
                celda(ct, f"D{r}", f"=D{f0}", formato=NUM)
            entrada(ct, f"E{r}", u if k else None, NUM)
            celda(ct, f"F{r}", f"=N(D{r})*N(E{r})", formato=NUM)
            entrada(ct, f"G{r}", S1)
            celda(ct, f"H{r}", f'=IF(C{r}="",0,{P_PUB(f"C{r}")})', formato=PESOS)
            celda(ct, f"I{r}", f'=IF(C{r}="",0,{P_CAT(f"C{r}")})', formato=PESOS)
            celda(ct, f"J{r}", f"=F{r}*I{r}", formato=PESOS)
            celda(ct, f"K{r}", f'=IF(C{r}="",0,{COSTO(f"C{r}")})', formato=PESOS)
            celda(ct, f"L{r}", f'=IF(G{r}="{S1}",F{r}*K{r},0)', formato=PESOS)
            celda(ct, f"M{r}", f'=IF(G{r}="{S2}",F{r}*K{r},0)', formato=PESOS)
            r += 1
        f1 = r - 1
        validar_lista(ct, f"C{f0}:C{f1}", f"={LISTA_PRODUCTOS}")
        validar_lista(ct, f"G{f0}:G{f1}", f'"{S1},{S2}"')
        celda(ct, f"B{r}", f"Total {cat}", f_tot, relleno=r_sub, alinear=izq)
        celda(ct, f"C{r}", None, relleno=r_sub)
        celda(ct, f"D{r}", f"=D{f0}", f_tot, NUM, r_sub)
        celda(ct, f"E{r}", None, relleno=r_sub)
        celda(ct, f"F{r}", f"=SUM(F{f0}:F{f1})", f_tot, NUM, r_sub)
        for col in "GHIK":
            celda(ct, f"{col}{r}", None, relleno=r_sub)
        for col in "JLM":
            celda(ct, f"{col}{r}", f"=SUM({col}{f0}:{col}{f1})", f_tot, PESOS, r_sub)
        filas_grupo.append((cat, f0, f1, r))
        r += 1
    if len(filas_grupo) == 1:  # una sola categoría: su total es el del grupo
        CAT_INFO.append((grupo, filas_grupo, filas_grupo[0][3]))
        r += 1
        continue
    celda(ct, f"B{r}", f"Total {grupo.split(' (')[0].lower()}", f_tot, relleno=r_sub, alinear=izq)
    for col in "CEGHIK":
        celda(ct, f"{col}{r}", None, relleno=r_sub)
    celda(ct, f"D{r}", "=" + "+".join(f"D{x[3]}" for x in filas_grupo), f_tot, NUM, r_sub)
    celda(ct, f"F{r}", "=" + "+".join(f"F{x[3]}" for x in filas_grupo), f_tot, NUM, r_sub)
    for col in "JLM":
        celda(ct, f"{col}{r}", "=" + "+".join(f"{col}{x[3]}" for x in filas_grupo), f_tot, PESOS, r_sub)
    CAT_INFO.append((grupo, filas_grupo, r))
    r += 2
CAT_TOT = r
celda(ct, f"B{r}", "TOTAL CATEGORÍAS (CON IVA)", f_gran, relleno=r_gran, alinear=izq)
for col in "CEGHIK":
    celda(ct, f"{col}{r}", None, relleno=r_gran)
celda(ct, f"D{r}", "=" + "+".join(f"D{g[2]}" for g in CAT_INFO), f_gran, NUM, r_gran)
celda(ct, f"F{r}", "=" + "+".join(f"F{g[2]}" for g in CAT_INFO), f_gran, NUM, r_gran)
for col in "JLM":
    celda(ct, f"{col}{r}", "=" + "+".join(f"{col}{g[2]}" for g in CAT_INFO), f_gran, PESOS, r_gran)
ct.row_dimensions[r].height = 22
anchos(ct, "BCDEFGHIJKLM", (24, 38, 11, 12, 11, 15, 13, 14, 15, 14, 15, 15))
ct.freeze_panes = "C6"
ct.print_area = f"A1:J{CAT_TOT}"
HCT = q(HOJA_CAT)
CAT_F0 = CAT_INFO[0][1][0][1]
CAT_F1 = CAT_INFO[-1][1][-1][2]

# ---------------------------------------------------------------- TIENDA OFICIAL
# columnas: B producto, C línea, D precio público, E unid 1°, F unid 2°, G total, H venta 1°, I venta 2°, J venta total,
#           K royalty para el club, L costo unitario, M costo 1°, N costo 2°
encabezado(ti, "TIENDA OFICIAL 2027: VENTA A SOCIOS E HINCHAS",
           "Venta a precio público, en preventa por la tienda web. No cuenta para el canje: el club recibe un royalty "
           "sobre la venta neta. Celdas amarillas: unidades que se proyecta vender en cada semestre.")
cabecera(ti, 5, 2, ["PRODUCTO", "LÍNEA", "PRECIO PÚBLICO", "UNIDADES 1° SEMESTRE", "UNIDADES 2° SEMESTRE",
                    "TOTAL UNIDADES", "VENTA 1° SEMESTRE", "VENTA 2° SEMESTRE", "VENTA TOTAL", "ROYALTY PARA EL CLUB",
                    "COSTO UNITARIO (INTERNO)", "COSTO 1° SEMESTRE (INTERNO)", "COSTO 2° SEMESTRE (INTERNO)"], alto=40)
r = 6
TI_F0 = r
for k, (nom, lin, _p, _c) in PRODUCTOS.items():
    u1, u2 = TIENDA_INICIAL.get(k, (0, 0))
    celda(ti, f"B{r}", nom, f_dest if k in DESTACADOS else f_norm, relleno=r_dest if k in DESTACADOS else None, alinear=izq)
    celda(ti, f"C{r}", f"{lin}: producto destacado" if k in DESTACADOS else lin,
          f_dest if k in DESTACADOS else f_norm, relleno=r_dest if k in DESTACADOS else None, alinear=izq)
    celda(ti, f"D{r}", f"={HOJA_PRECIOS}!C{FILA_PRECIO[k]}", formato=PESOS)
    entrada(ti, f"E{r}", u1, NUM)
    entrada(ti, f"F{r}", u2, NUM)
    celda(ti, f"G{r}", f"=N(E{r})+N(F{r})", formato=NUM)
    celda(ti, f"H{r}", f"=N(E{r})*D{r}", formato=PESOS)
    celda(ti, f"I{r}", f"=N(F{r})*D{r}", formato=PESOS)
    celda(ti, f"J{r}", f"=H{r}+I{r}", formato=PESOS)
    celda(ti, f"K{r}", f"=J{r}/(1+{IVA_REF})*{ROY}", formato=PESOS)
    celda(ti, f"L{r}", f"={HOJA_COSTOS}!D{FILA_CO[k]}", formato=PESOS)
    celda(ti, f"M{r}", f"=N(E{r})*L{r}", formato=PESOS)
    celda(ti, f"N{r}", f"=N(F{r})*L{r}", formato=PESOS)
    r += 1
TI_F1 = r - 1
TI_TOT = r
celda(ti, f"B{r}", "TOTAL", f_gran, relleno=r_gran, alinear=izq)
for col in "CDL":
    celda(ti, f"{col}{r}", None, relleno=r_gran)
for col in "EFG":
    celda(ti, f"{col}{r}", f"=SUM({col}{TI_F0}:{col}{TI_F1})", f_gran, NUM, r_gran)
for col in "HIJMN":
    celda(ti, f"{col}{r}", f"=SUM({col}{TI_F0}:{col}{TI_F1})", f_gran, PESOS, r_gran)
celda(ti, f"K{r}", f"=ROUND(SUM(K{TI_F0}:K{TI_F1}),0)", f_gran, PESOS, r_gran)
ti.row_dimensions[r].height = 22
celda(ti, f"B{r + 2}", "Royalty para el club (% de la venta neta, sin IVA)", f_tot, alinear=izq)
celda(ti, f"C{r + 2}", f"={ROY}", f_tot, "0%")
celda(ti, f"B{r + 3}", "Venta neta de la tienda (sin IVA)", alinear=izq)
celda(ti, f"C{r + 3}", f"=ROUND(J{r}/(1+{IVA_REF}),0)", formato=PESOS)
celda(ti, f"B{r + 4}", "ROYALTY PARA EL CLUB, EN DINERO", f_gran, relleno=r_gran, alinear=izq)
celda(ti, f"C{r + 4}", f"=K{r}", f_gran, PESOS, r_gran)
celda(ti, f"B{r + 5}", f'="ROYALTY PARA EL CLUB, EN COMPRAS ("&TEXT({BONO},"0%")&" ADICIONAL)"', f_gran, relleno=r_gran,
      alinear=izq)
celda(ti, f"C{r + 5}", f"=ROUND(K{r}*(1+{BONO}),0)", f_gran, PESOS, r_gran)
celda(ti, f"B{r + 6}", f'="El royalty es válido solo para la temporada 2027 y se restituye en dinero, o en compras con un "'
                       f'&TEXT({BONO},"0%")&" adicional. Las ventas de la tienda no cuentan para el canje por volumen."',
      f_nota, alinear=nota, borde=False)
anchos(ti, "BCDEFGHIJKLMN", (44, 26, 13, 13, 13, 11, 15, 15, 15, 14, 14, 15, 15))
ti.freeze_panes = "C6"
ti.print_area = f"A1:K{TI_TOT + 6}"
HTI = q(HOJA_TIENDA)

# ---------------------------------------------------------------- CANJE POR VOLUMEN
encabezado(cj, "CANJE POR VOLUMEN DE COMPRAS 2027",
           "El canje del primer equipo se gana con las compras de las categorías: por cada $1 de canje (a precio público), "
           "$4 de compras. El porcentaje de canje sube con el volumen de compras.")
celda(cj, "B5", "TRAMOS DE CANJE", f_sec, alinear=nota, borde=False)
cabecera(cj, 6, 2, ["TRAMO", "COMPRAS DESDE (CON IVA)", "COMPRAS HASTA (CON IVA)", "% DE CANJE SOBRE LAS COMPRAS",
                    "PROPORCIÓN CANJE A COMPRAS"], alto=40)
T0 = 7
T1 = T0 + len(TRAMOS) - 1
for i, (desde, pct) in enumerate(TRAMOS):
    f = T0 + i
    celda(cj, f"B{f}", f"Tramo {i + 1}", f_tot)
    celda(cj, f"C{f}", f"={CONF_TRAMOS[i][0]}", formato='"$"#,##0')
    celda(cj, f"D{f}", f"=C{f + 1}-1" if f < T1 else "o más", formato=PESOS)
    celda(cj, f"E{f}", f"={CONF_TRAMOS[i][1]}", formato="0%")
    celda(cj, f"F{f}", f'=IF(N(E{f})=0,"",1/E{f})', formato=PROP)
celda(cj, f"B{T1 + 1}", "Meta del convenio: 1 de canje por cada 4 de compras (25%). Solo cuentan las compras de las "
                        "categorías, a precio categorías: las ventas de la tienda oficial no cuentan y generan un royalty "
                        "para el club.", f_nota, alinear=nota, borde=False)
r = T1 + 3


def fila_cj(r, texto, formula, formato=PESOS, fuente=f_norm, relleno=None):
    celda(cj, f"B{r}", texto, fuente, relleno=relleno, alinear=izq)
    celda(cj, f"C{r}", formula, fuente, formato, relleno)


def compras_necesarias(canje):
    """Menor volumen de compras (con IVA) cuyo tramo da al menos ese canje."""
    partes = []
    for f in range(T0, T1 + 1):
        cand = f"MAX(C{f},IFERROR({canje}/E{f},9E+15))"
        partes.append(f"IF({cand}<=C{f + 1},{cand},9E+15)" if f < T1 else cand)
    return f'=IF({canje}<=0,0,MIN({",".join(partes)}))'


celda(cj, f"B{r}", "COMPRAS QUE CUENTAN PARA EL CANJE (CON IVA)", f_sec, alinear=nota, borde=False)
r += 1
fila_cj(r, "Compras de las categorías (galos, galas, menores y adultos), a precio categorías", f"={HCT}!J{CAT_TOT}",
        fuente=f_tot, relleno=r_sub)
CJ_COMPRAS = r
r += 1
fila_cj(r, "Tramo alcanzado", f"=MATCH(C{CJ_COMPRAS},$C${T0}:$C${T1},1)", formato='"Tramo "0')
cj_tramo = r
r += 1
fila_cj(r, "% de canje del tramo", f"=INDEX($E${T0}:$E${T1},C{cj_tramo})", formato="0%")
CJ_PCT = r
r += 1
fila_cj(r, "CANJE GANADO (PRECIO PÚBLICO, CON IVA)", f"=ROUND(C{CJ_COMPRAS}*C{CJ_PCT},0)", fuente=f_gran, relleno=r_gran)
CJ_GANADO = r
cj.row_dimensions[r].height = 22
r += 2
celda(cj, f"B{r}", "CANJE DEL PRIMER EQUIPO MASCULINO", f_sec, alinear=nota, borde=False)
r += 1
fila_cj(r, "Canje del primer equipo (precio público, con IVA)", f"={CANJE_PE_TOTAL}")
CJ_PE = r
r += 1
fila_cj(r, "Diferencia: canje ganado menos canje del primer equipo", f"=C{CJ_GANADO}-C{CJ_PE}", fuente=f_tot)
CJ_DIF = r
r += 1
fila_cj(r, "Compras necesarias para cubrir el canje del primer equipo", compras_necesarias(f"C{CJ_PE}"))
CJ_NEC_PE = r
r += 1
fila_cj(r, "Compras adicionales que faltan para cubrirlo", f"=MAX(0,C{CJ_NEC_PE}-C{CJ_COMPRAS})", fuente=f_tot)
CJ_FALTA_PE = r
r += 1
fila_cj(r, "Proporción actual: compras por cada $1 de canje del primer equipo", f'=IF(C{CJ_PE}=0,"",C{CJ_COMPRAS}/C{CJ_PE})',
        formato=PROP)
CJ_PROP = r
r += 2
celda(cj, f"B{r}", "CANJE FUTURO: SEVEN DEL PRIMER EQUIPO", f_sec, alinear=nota, borde=False)
r += 1
fila_cj(r, "Canje del seven (precio público, con IVA)", f"={CANJE_SV_TOTAL}")
CJ_SV = r
r += 1
fila_cj(r, "Saldo de canje disponible para el seven", f"=MAX(0,C{CJ_DIF})")
CJ_SALDO = r
r += 1
fila_cj(r, "Parte del seven cubierta por el saldo", f'=IF(C{CJ_SV}=0,"",MIN(1,C{CJ_SALDO}/C{CJ_SV}))', formato="0%",
        fuente=f_tot)
CJ_COB = r
r += 1
fila_cj(r, "Compras necesarias para cubrir el primer equipo y el seven", compras_necesarias(f"(C{CJ_PE}+C{CJ_SV})"))
CJ_NEC_TOT = r
r += 1
fila_cj(r, "Compras adicionales que faltan para cubrir también el seven", f"=MAX(0,C{CJ_NEC_TOT}-C{CJ_COMPRAS})",
        fuente=f_tot)
CJ_FALTA_TOT = r
r += 2
celda(cj, f"B{r}", "El canje se valoriza a precio público con IVA; las compras, al precio que paga el club o el socio, con "
                   "IVA. El canje del seven se entrega en la medida en que el saldo lo cubre.", f_nota, alinear=nota,
      borde=False)
for ref in (f"C{CJ_DIF}",):
    cj.conditional_formatting.add(ref, CellIsRule(operator="lessThan", formula=["0"], fill=r_rojo))
    cj.conditional_formatting.add(ref, CellIsRule(operator="greaterThanOrEqual", formula=["0"], fill=r_verde))
for ref in (f"C{CJ_FALTA_PE}", f"C{CJ_FALTA_TOT}"):
    cj.conditional_formatting.add(ref, CellIsRule(operator="greaterThan", formula=["0"], fill=r_rojo))
anchos(cj, "BCDEF", (62, 18, 18, 16, 16))
cj.print_area = f"A1:F{r}"
HCJ = q(HOJA_CANJE)

# ---------------------------------------------------------------- COSTOS
encabezado(co, "COSTOS DEL CONVENIO, 1° Y 2° SEMESTRE (USO INTERNO, NO VA EN EL PDF)",
           "Celdas amarillas: código de inventario y costo unitario neto (sin IVA) por producto. Costos de referencia "
           "tomados de productos equivalentes de Los Leones; los productos sin equivalente quedan en blanco.")
cabecera(co, 5, 2, ["PRODUCTO", "CÓDIGO INVENTARIO", "COSTO UNITARIO NETO", "UNIDADES CANJE PRIMER EQUIPO",
                    "UNIDADES CANJE SEVEN (FUTURO)", "UNIDADES VENDIDAS", "TOTAL UNIDADES", "COSTO DEL CANJE",
                    "COSTO DE LO VENDIDO", "COSTO TOTAL (INVENTARIO)", "VENTA NETA", "MARGEN DE LA VENTA", "MARGEN %"],
         alto=48)
RANGO = lambda hoja, col, f0, f1: f"{hoja}!${col}${f0}:${col}${f1}"  # noqa: E731
pe_f0, pe_f1 = PE["secciones"][0][1], PE["secciones"][-1][2]
sv_f0, sv_f1 = SV["secciones"][0][1], SV["secciones"][-1][2]
for k, (nom, _l, _p, costo) in PRODUCTOS.items():
    f = FILA_CO[k]
    celda(co, f"B{f}", nom, alinear=izq)
    entrada(co, f"C{f}", None)
    entrada(co, f"D{f}", costo, PESOS)
    celda(co, f"E{f}", f"=SUMIF({RANGO(HPE, 'B', pe_f0, pe_f1)},B{f},{RANGO(HPE, 'E', pe_f0, pe_f1)})", formato=NUM)
    celda(co, f"F{f}", f"=SUMIF({RANGO(HSV, 'B', sv_f0, sv_f1)},B{f},{RANGO(HSV, 'E', sv_f0, sv_f1)})", formato=NUM)
    celda(co, f"G{f}", f"=SUMIF({RANGO(HCT, 'C', CAT_F0, CAT_F1)},B{f},{RANGO(HCT, 'F', CAT_F0, CAT_F1)})"
                       f"+SUMIF({RANGO(HTI, 'B', TI_F0, TI_F1)},B{f},{RANGO(HTI, 'G', TI_F0, TI_F1)})", formato=NUM)
    celda(co, f"H{f}", f"=E{f}+F{f}+G{f}", formato=NUM)
    celda(co, f"I{f}", f"=(E{f}+F{f})*N(D{f})", formato=PESOS)
    celda(co, f"J{f}", f"=G{f}*N(D{f})", formato=PESOS)
    celda(co, f"K{f}", f"=I{f}+J{f}", formato=PESOS)
    celda(co, f"L{f}", f"=ROUND((SUMIF({RANGO(HCT, 'C', CAT_F0, CAT_F1)},B{f},{RANGO(HCT, 'J', CAT_F0, CAT_F1)})"
                       f"+SUMIF({RANGO(HTI, 'B', TI_F0, TI_F1)},B{f},{RANGO(HTI, 'J', TI_F0, TI_F1)}))/(1+{IVA_REF}),0)",
          formato=PESOS)
    celda(co, f"M{f}", f"=L{f}-J{f}", formato=PESOS)
    celda(co, f"N{f}", f'=IF(L{f}=0,"",M{f}/L{f})', formato=PCT)
f = ULTIMA_CO + 1
celda(co, f"B{f}", "TOTAL", f_gran, relleno=r_gran, alinear=izq)
for col in "CDN":
    celda(co, f"{col}{f}", None, relleno=r_gran)
for col in "EFGH":
    celda(co, f"{col}{f}", f"=SUM({col}{PRIMERA_CO}:{col}{ULTIMA_CO})", f_gran, NUM, r_gran)
for col in "IJKLM":
    celda(co, f"{col}{f}", f"=SUM({col}{PRIMERA_CO}:{col}{ULTIMA_CO})", f_gran, PESOS, r_gran)
celda(co, f"N{f}", f'=IF(L{f}=0,"",M{f}/L{f})', f_gran, PCT, r_gran)
celda(co, f"B{f + 2}", "El costo del canje incluye el seven completo; la SIMULACIÓN NEGOCIO cuenta solo la parte del seven "
                       "cubierta por el saldo de canje. Si falta el costo de un producto, sus costos quedan en cero.",
      f_nota, alinear=nota, borde=False)
anchos(co, "BCDEFGHIJKLMN", (40, 13, 13, 13, 13, 12, 11, 14, 14, 14, 14, 14, 10))
co.freeze_panes = "C6"

# ---------------------------------------------------------------- SIMULACIÓN NEGOCIO
encabezado(sn, "SIMULACIÓN DEL NEGOCIO 2027: VENTAS NETAS, COSTOS Y MARGEN TOTAL (USO INTERNO, NO VA EN EL PDF)",
           "Todo neto, sin IVA. Se actualiza solo con las demás hojas (precios, unidades, canje y costos unitarios de la "
           "hoja COSTOS). Los supuestos y porcentajes se cambian en la hoja CONFIGURACIÓN.")
SUP = {}
for i, (clave_s, txt, v) in enumerate(SUPUESTOS_SIM):
    f = 4 + i
    celda(sn, f"B{f}", txt, f_tot, alinear=izq)
    celda(sn, f"C{f}", f"={CONF[clave_s]}", formato="0%")
    SUP[clave_s] = CONF[clave_s]
celda(sn, "D4", "Lo que la tienda no vende queda en inventario: su costo de producción se cuenta igual.", f_nota,
      alinear=nota, borde=False)
celda(sn, "D7", "1° SEMESTRE", f_cab, relleno=r_cab)
celda(sn, "G7", "2° SEMESTRE", f_cab, relleno=r_cab)
celda(sn, "J7", "TOTAL 2027", f_cab, relleno=r_cab)
sn.merge_cells("D7:F7")
sn.merge_cells("G7:I7")
sn.merge_cells("J7:M7")
cabecera(sn, 8, 2, ["LÍNEA DE NEGOCIO", "UNIDADES", "VENTA NETA", "COSTO", "MARGEN", "VENTA NETA", "COSTO", "MARGEN",
                    "VENTA NETA", "COSTO", "MARGEN", "MARGEN % SOBRE VENTA"], alto=30)
NETO = f"(1+{IVA_REF})"


def fila_sim(r, texto, unidades, v1, c1, v2, c2, fuente=f_norm, relleno=None):
    celda(sn, f"B{r}", texto, fuente, relleno=relleno, alinear=izq)
    celda(sn, f"C{r}", unidades, fuente, NUM, relleno)
    celda(sn, f"D{r}", v1, fuente, PESOS, relleno)
    celda(sn, f"E{r}", c1, fuente, PESOS, relleno)
    celda(sn, f"F{r}", f"=D{r}-E{r}", fuente, PESOS, relleno)
    celda(sn, f"G{r}", v2, fuente, PESOS, relleno)
    celda(sn, f"H{r}", c2, fuente, PESOS, relleno)
    celda(sn, f"I{r}", f"=G{r}-H{r}", fuente, PESOS, relleno)
    celda(sn, f"J{r}", f"=D{r}+G{r}", fuente, PESOS, relleno)
    celda(sn, f"K{r}", f"=E{r}+H{r}", fuente, PESOS, relleno)
    celda(sn, f"L{r}", f"=J{r}-K{r}", fuente, PESOS, relleno)
    celda(sn, f"M{r}", f'=IF(J{r}=0,"",L{r}/J{r})', fuente, PCT, relleno)


def titulo_sim(r, texto):
    subtitulo(sn, r, texto, "B", "M")


r = 9
titulo_sim(r, "VENTAS")
r += 1
cg, cj1 = RANGO(HCT, "G", CAT_F0, CAT_F1), RANGO(HCT, "J", CAT_F0, CAT_F1)
fila_sim(r, "Categorías (compra del club, a precio categorías)", f"={HCT}!F{CAT_TOT}",
         f'=ROUND(SUMIFS({cj1},{cg},"{S1}")/{NETO},0)', f"={HCT}!L{CAT_TOT}",
         f'=ROUND(SUMIFS({cj1},{cg},"{S2}")/{NETO},0)', f"={HCT}!M{CAT_TOT}")
k0 = r
CAT_SIM = r
r += 1
fila_sim(r, "Tienda oficial (socios e hinchas, a precio público)", f"={HTI}!G{TI_TOT}",
         f"=ROUND({HTI}!H{TI_TOT}*{SUP['venta_tienda']}/{NETO},0)", f"={HTI}!M{TI_TOT}",
         f"=ROUND({HTI}!I{TI_TOT}*{SUP['venta_tienda']}/{NETO},0)", f"={HTI}!N{TI_TOT}")
TIENDA_SIM = r
r += 1
fila_sim(r, "Total ventas", *[f"=SUM({c}{k0}:{c}{r - 1})" for c in "CDEGH"], fuente=f_tot, relleno=r_sub)
SUB_V = r
r += 1
titulo_sim(r, "CANJE (INVERSIÓN EN EL CLUB: NO GENERA VENTA)")
r += 1
fila_sim(r, "Canje primer equipo masculino (jugadores y cuerpo técnico)", f"={HPE}!E{PE['total']}", 0,
         f"={HPE}!K{PE['total']}", 0, f"={HPE}!L{PE['total']}")
k0 = r
r += 1
cob = f"N({HCJ}!C{CJ_COB})"
fila_sim(r, "Canje futuro seven (solo la parte cubierta por el saldo de canje)", f"=ROUND({HSV}!E{SV['total']}*{cob},0)", 0,
         f"=ROUND({HSV}!K{SV['total']}*{cob},0)", 0, f"=ROUND({HSV}!L{SV['total']}*{cob},0)")
r += 1
fila_sim(r, "Total canje", *[f"=SUM({c}{k0}:{c}{r - 1})" for c in "CDEGH"], fuente=f_tot, relleno=r_sub)
SUB_C = r
r += 1
titulo_sim(r, "ROYALTY PARA EL CLUB (TIENDA OFICIAL)")
r += 1
costo_cat = f"IF(J{CAT_SIM}=0,0,K{CAT_SIM}/J{CAT_SIM})"  # costo por peso vendido a precio categorías
roy_sim = lambda c: (f'=IF({FORMA_ROY}="COMPRAS",ROUND({c}{TIENDA_SIM}*{ROY}*(1+{BONO})*{costo_cat},0),'  # noqa: E731
                     f'ROUND({c}{TIENDA_SIM}*{ROY},0))')
fila_sim(r, "Royalty sobre la venta neta de la tienda oficial (en dinero, o su costo si se restituye en compras, "
            "según CONFIGURACIÓN)", None, 0, roy_sim("D"), 0, roy_sim("G"))
sn.row_dimensions[r].height = 30
ROY_SIM = r
r += 1
titulo_sim(r, "OTROS COSTOS")
r += 1
fila_sim(r, "Otros costos del negocio (% de las ventas netas)", None, 0, f"=ROUND(D{SUB_V}*{SUP['otros']},0)", 0,
         f"=ROUND(G{SUB_V}*{SUP['otros']},0)")
OTROS = r
r += 1
celda(sn, f"B{r}", "MARGEN TOTAL DEL NEGOCIO", f_gran, relleno=r_gran, alinear=izq)
celda(sn, f"C{r}", f"=C{SUB_V}+C{SUB_C}", f_gran, NUM, r_gran)
for col in "DG":
    celda(sn, f"{col}{r}", f"={col}{SUB_V}", f_gran, PESOS, r_gran)
for col in "EH":
    celda(sn, f"{col}{r}", f"={col}{SUB_V}+{col}{SUB_C}+{col}{ROY_SIM}+{col}{OTROS}", f_gran, PESOS, r_gran)
for col, (a, b) in {"F": ("D", "E"), "I": ("G", "H"), "J": ("D", "G"), "K": ("E", "H")}.items():
    celda(sn, f"{col}{r}", f"={a}{r}-{b}{r}" if col in "FI" else f"={a}{r}+{b}{r}", f_gran, PESOS, r_gran)
celda(sn, f"L{r}", f"=J{r}-K{r}", f_gran, PESOS, r_gran)
celda(sn, f"M{r}", f'=IF(J{r}=0,"",L{r}/J{r})', f_gran, PCT, r_gran)
TOTAL_SIM = r
sn.row_dimensions[r].height = 22
for col in "FILM":
    sn.conditional_formatting.add(f"{col}{TOTAL_SIM}", CellIsRule(operator="lessThan", formula=["0"],
                                                                   fill=PatternFill("solid", fgColor="C00000")))
r += 3
celda(sn, f"B{r}", "RESULTADO DEL NEGOCIO 2027", f_sec, alinear=nota, borde=False)
r += 1
cabecera(sn, r, 2, ["CONCEPTO", None, "MONTO", "% SOBRE VENTA NETA"], alto=24)
sn.merge_cells(f"B{r}:C{r}")
r += 1
m_venta = f"IF(J{SUB_V}=0,0,(L{SUB_V}-K{ROY_SIM})/J{SUB_V})"
kpis = [
    ("Ventas netas (sin IVA)", f"=J{SUB_V}", True, f_norm),
    ("Costo de lo producido para la venta (incluye lo que la tienda no venda)", f"=K{SUB_V}", True, f_norm),
    ("Margen de la venta", f"=L{SUB_V}", True, f_tot),
    ("Costo del canje (inversión en el club)", f"=K{SUB_C}", True, f_norm),
    ("Royalty para el club (tienda oficial)", f"=K{ROY_SIM}", True, f_norm),
    ("Otros costos del negocio", f"=K{OTROS}", True, f_norm),
    ("MARGEN TOTAL DEL NEGOCIO", f"=L{TOTAL_SIM}", True, f_gran),
    None,
    ("Canje del primer equipo, a precio público (con IVA)", f"={HCJ}!C{CJ_PE}", False, f_norm),
    ("Canje ganado con las compras, a precio público (con IVA)", f"={HCJ}!C{CJ_GANADO}", False, f_norm),
    ("Costo total a producir (canje y venta)", f"=K{SUB_V}+K{SUB_C}", False, f_norm),
    ("Ventas netas necesarias para cubrir el canje y los otros costos (punto de equilibrio, con el margen % actual "
     "de la venta después del royalty)", f'=IF({m_venta}-{SUP["otros"]}<=0,"No se cubre",ROUND(K{SUB_C}/({m_venta}-{SUP["otros"]}),0))',
     False, f_norm),
]
for item in kpis:
    if item is None:
        r += 1
        continue
    txt, fml, con_pct, fuente = item
    relleno = r_gran if fuente is f_gran else (r_sub if fuente is f_tot else None)
    celda(sn, f"B{r}", txt, fuente, relleno=relleno, alinear=izq)
    celda(sn, f"C{r}", None, fuente, relleno=relleno)
    sn.merge_cells(f"B{r}:C{r}")
    celda(sn, f"D{r}", fml, fuente, PESOS, relleno)
    celda(sn, f"E{r}", f'=IF(J{SUB_V}=0,"",D{r}/J{SUB_V})' if con_pct else None, fuente, PCT, relleno)
    if len(txt) > 70:
        sn.row_dimensions[r].height = 30
    if fuente is f_gran:
        sn.row_dimensions[r].height = 22
        sn.conditional_formatting.add(f"D{r}:E{r}", CellIsRule(operator="lessThan", formula=["0"],
                                                                fill=PatternFill("solid", fgColor="C00000")))
    r += 1
celda(sn, f"B{r + 1}", "Si falta el costo de un producto (hoja COSTOS), su costo queda en cero y el margen se ve mayor de "
                       "lo real.", f_nota, alinear=nota, borde=False)
anchos(sn, "BCDEFGHIJKLM", (52, 11, 14, 14, 14, 14, 14, 14, 15, 15, 15, 11))
sn.freeze_panes = "C9"

# ---------------------------------------------------------------- RESUMEN
encabezado(rs, "PROPUESTA COMERCIAL 2027: STADE FRANÇAIS",
           "Valores con IVA. Primer equipo masculino: canje a precio público, ganado con las compras de las categorías "
           "(meta 1 a 4). Categorías: compra a precio categorías. Tienda oficial: venta a precio público, con royalty para "
           "el club.")
celda(rs, "D5", S1, f_cab, relleno=r_cab)
celda(rs, "G5", S2, f_cab, relleno=r_cab)
celda(rs, "J5", "TOTAL CONVENIO", f_cab, relleno=r_cab)
rs.merge_cells("D5:F5")
rs.merge_cells("G5:I5")
rs.merge_cells("J5:M5")
cabecera(rs, 6, 2, ["LÍNEA", "SECCIÓN O CATEGORÍA", "UNIDADES", "CANJE (PRECIO PÚBLICO)", "COMPRAS", "UNIDADES",
                    "CANJE (PRECIO PÚBLICO)", "COMPRAS", "CANJE TOTAL", "COMPRAS TOTAL", "NETO COMPRAS", "IVA COMPRAS"])


def fila_rs(r, linea, seccion, u1, c1, v1, u2, c2, v2, fuente=f_norm, relleno=None):
    celda(rs, f"B{r}", linea, f_tot if linea else fuente, relleno=relleno, alinear=izq)
    celda(rs, f"C{r}", seccion, fuente, relleno=relleno, alinear=izq)
    for col, v, fmt in (("D", u1, NUM), ("E", c1, PESOS), ("F", v1, PESOS), ("G", u2, NUM), ("H", c2, PESOS),
                        ("I", v2, PESOS)):
        celda(rs, f"{col}{r}", v, fuente, fmt, relleno)
    celda(rs, f"J{r}", f"=E{r}+H{r}", fuente, PESOS, relleno)
    celda(rs, f"K{r}", f"=F{r}+I{r}", fuente, PESOS, relleno)
    celda(rs, f"L{r}", f"=ROUND(K{r}/(1+{IVA_REF}),0)", fuente, PESOS, relleno)
    celda(rs, f"M{r}", f"=K{r}-L{r}", fuente, PESOS, relleno)


def bloque_canje(r, hoja, info, etiqueta):
    H = q(hoja)
    filas = []
    for i, (sec, f0, f1, _t) in enumerate(info["secciones"]):
        e, fsem = f"{H}!$E${f0}:$E${f1}", f"{H}!$F${f0}:$F${f1}"
        fila_rs(r, etiqueta if i == 0 else None, sec.capitalize(), f'=SUMIFS({e},{fsem},"{S1}")', f"=SUM({H}!H{f0}:H{f1})",
                0, f'=SUMIFS({e},{fsem},"{S2}")', f"=SUM({H}!I{f0}:I{f1})", 0)
        filas.append(r)
        r += 1
    return r, filas


def total_rs(r, texto, filas, fuente=f_tot, relleno=r_sub):
    fila_rs(r, texto, None, *["=" + "+".join(f"{c}{x}" for x in filas) for c in "DEFGHI"], fuente=fuente, relleno=relleno)


r = 7
r, filas_pe = bloque_canje(r, CANJE_PE[0], PE, "Primer equipo masculino (canje)")
total_rs(r, "Total primer equipo", filas_pe)
TOT_PE = r
r += 1
totales_cat = []
for grupo, cats, tot_g in CAT_INFO:
    filas = []
    for i, (cat, f0, f1, _t) in enumerate(cats):
        fcol, gcol, jcol = (f"{HCT}!${c}${f0}:${c}${f1}" for c in "FGJ")
        fila_rs(r, grupo.split(" (")[0].capitalize() if i == 0 else None, cat, f'=SUMIFS({fcol},{gcol},"{S1}")', 0,
                f'=SUMIFS({jcol},{gcol},"{S1}")', f'=SUMIFS({fcol},{gcol},"{S2}")', 0, f'=SUMIFS({jcol},{gcol},"{S2}")')
        filas.append(r)
        r += 1
    if len(filas) > 1:
        total_rs(r, f"Total {grupo.split(' (')[0].lower()}", filas)
        totales_cat.append(r)
        r += 1
    else:
        totales_cat.extend(filas)
total_rs(r, "TOTAL CONVENIO", [TOT_PE] + totales_cat, fuente=f_gran, relleno=r_gran)
TOT_CONV = r
rs.row_dimensions[r].height = 22
r += 2
celda(rs, f"B{r}", "TIENDA OFICIAL: VENTA A SOCIOS E HINCHAS (NO CUENTA PARA EL CANJE)", f_sec, alinear=nota, borde=False)
r += 1
cabecera(rs, r, 2, ["CONCEPTO", None, S1, S2, "TOTAL"], alto=24)
rs.merge_cells(f"B{r}:C{r}")
r += 1
fila_ti0 = r
for txt, f1, f2, fmt, fuente in [
    ("Unidades vendidas", f"={HTI}!E{TI_TOT}", f"={HTI}!F{TI_TOT}", NUM, f_norm),
    ("Venta a precio público (con IVA)", f"={HTI}!H{TI_TOT}", f"={HTI}!I{TI_TOT}", PESOS, f_norm),
    ("Venta neta (sin IVA)", f"=ROUND(D{{v}}/(1+{IVA_REF}),0)", f"=ROUND(E{{v}}/(1+{IVA_REF}),0)", PESOS, f_norm),
    ("Royalty para el club, en dinero", f"=ROUND(D{{n}}*{ROY},0)", f"=ROUND(E{{n}}*{ROY},0)", PESOS, f_tot),
    ("Royalty para el club, en compras (con el adicional)", f"=ROUND(D{{d}}*(1+{BONO}),0)", f"=ROUND(E{{d}}*(1+{BONO}),0)",
     PESOS, f_tot),
]:
    v, n, d = fila_ti0 + 1, fila_ti0 + 2, fila_ti0 + 3
    relleno = r_sub if fuente is f_tot else None
    celda(rs, f"B{r}", txt, fuente, relleno=relleno, alinear=izq)
    celda(rs, f"C{r}", None, relleno=relleno)
    rs.merge_cells(f"B{r}:C{r}")
    celda(rs, f"D{r}", f1.format(v=v, n=n, d=d), fuente, fmt, relleno)
    celda(rs, f"E{r}", f2.format(v=v, n=n, d=d), fuente, fmt, relleno)
    celda(rs, f"F{r}", f"=D{r}+E{r}", fuente, fmt, relleno)
    r += 1
celda(rs, f"B{r}", "% de royalty sobre la venta neta", alinear=izq)
celda(rs, f"C{r}", None)
rs.merge_cells(f"B{r}:C{r}")
celda(rs, f"D{r}", None)
celda(rs, f"E{r}", None)
celda(rs, f"F{r}", f"={ROY}", formato="0%")
r += 1
celda(rs, f"B{r}", "% adicional si el royalty se restituye en compras", alinear=izq)
celda(rs, f"C{r}", None)
rs.merge_cells(f"B{r}:C{r}")
celda(rs, f"D{r}", None)
celda(rs, f"E{r}", None)
celda(rs, f"F{r}", f"={BONO}", formato="0%")
r += 1
celda(rs, f"B{r}", "El royalty es válido solo para la temporada 2027 y se restituye en dinero, o en compras con el "
                   "adicional.", f_nota, alinear=nota, borde=False)
r += 2
r, filas_sv = bloque_canje(r, CANJE_SEVEN[0], SV, "Seven primer equipo (canje futuro)")
total_rs(r, "Total canje futuro seven", filas_sv)
r += 1
celda(rs, f"B{r}", "El canje futuro del seven no suma al total del convenio: se entrega en la medida en que el saldo del "
                   "canje por volumen lo cubre.", f_nota, alinear=nota, borde=False)
r += 2

celda(rs, f"B{r}", "CANJE POR VOLUMEN DE COMPRAS", f_sec, alinear=nota, borde=False)
r += 1
cabecera(rs, r, 2, ["CONCEPTO", None, None, "MONTO"], alto=24)
rs.merge_cells(f"B{r}:D{r}")
r += 1
for txt, ref, fmt, fuente in [
    ("Compras de las categorías que cuentan para el canje (con IVA)", f"={HCJ}!C{CJ_COMPRAS}", PESOS, f_norm),
    ("% de canje del tramo alcanzado", f"={HCJ}!C{CJ_PCT}", "0%", f_norm),
    ("Canje ganado (precio público, con IVA)", f"={HCJ}!C{CJ_GANADO}", PESOS, f_tot),
    ("Canje del primer equipo masculino (precio público, con IVA)", f"={HCJ}!C{CJ_PE}", PESOS, f_norm),
    ("Compras necesarias para cubrir el canje del primer equipo", f"={HCJ}!C{CJ_NEC_PE}", PESOS, f_norm),
    ("Compras adicionales que faltan para cubrirlo", f"={HCJ}!C{CJ_FALTA_PE}", PESOS, f_tot),
    ("Parte del canje futuro del seven cubierta por el saldo", f"={HCJ}!C{CJ_COB}", "0%", f_norm),
    ("Compras necesarias para cubrir el primer equipo y el seven", f"={HCJ}!C{CJ_NEC_TOT}", PESOS, f_norm),
]:
    celda(rs, f"B{r}", txt, fuente, alinear=izq)
    celda(rs, f"C{r}", None)
    celda(rs, f"D{r}", None)
    rs.merge_cells(f"B{r}:D{r}")
    celda(rs, f"E{r}", ref, fuente, fmt)
    r += 1
r += 1

celda(rs, f"B{r}", "VALOR POR PRODUCTO", f_sec, alinear=nota, borde=False)
r += 1
cabecera(rs, r, 2, ["PRODUCTO", None, "PRECIO PÚBLICO", "PRECIO PRIMER EQUIPO", "PRECIO CATEGORÍAS",
                    "UNIDADES EN CANJE (PRIMER EQUIPO)", "VALOR DEL CANJE (PRECIO PÚBLICO)", "UNIDADES CATEGORÍAS",
                    "COMPRAS CATEGORÍAS", "UNIDADES TIENDA", "VENTA TIENDA"], alto=40)
rs.merge_cells(f"B{r}:C{r}")
r += 1
VP0 = r
for k, (nom, _l, _p, _c) in PRODUCTOS.items():
    fp, fc = FILA_PRECIO[k], FILA_CO[k]
    celda(rs, f"B{r}", nom, f_dest if k in DESTACADOS else f_norm, relleno=r_dest if k in DESTACADOS else None, alinear=izq)
    celda(rs, f"C{r}", None, relleno=r_dest if k in DESTACADOS else None)
    rs.merge_cells(f"B{r}:C{r}")
    celda(rs, f"D{r}", f"={HOJA_PRECIOS}!C{fp}", formato=PESOS)
    celda(rs, f"E{r}", f"={HOJA_PRECIOS}!E{fp}", formato=PESOS)
    celda(rs, f"F{r}", f"={HOJA_PRECIOS}!G{fp}", formato=PESOS)
    celda(rs, f"G{r}", f"={HOJA_COSTOS}!E{fc}", formato=NUM)
    celda(rs, f"H{r}", f"=G{r}*D{r}", formato=PESOS)
    celda(rs, f"I{r}", f"=SUMIF({RANGO(HCT, 'C', CAT_F0, CAT_F1)},B{r},{RANGO(HCT, 'F', CAT_F0, CAT_F1)})", formato=NUM)
    celda(rs, f"J{r}", f"=SUMIF({RANGO(HCT, 'C', CAT_F0, CAT_F1)},B{r},{RANGO(HCT, 'J', CAT_F0, CAT_F1)})", formato=PESOS)
    celda(rs, f"K{r}", f"=SUMIF({RANGO(HTI, 'B', TI_F0, TI_F1)},B{r},{RANGO(HTI, 'G', TI_F0, TI_F1)})", formato=NUM)
    celda(rs, f"L{r}", f"=SUMIF({RANGO(HTI, 'B', TI_F0, TI_F1)},B{r},{RANGO(HTI, 'J', TI_F0, TI_F1)})", formato=PESOS)
    r += 1
celda(rs, f"B{r}", "TOTAL", f_tot, relleno=r_sub, alinear=izq)
celda(rs, f"C{r}", None, relleno=r_sub)
rs.merge_cells(f"B{r}:C{r}")
for col in "DEF":
    celda(rs, f"{col}{r}", None, relleno=r_sub)
for col, fmt in (("G", NUM), ("H", PESOS), ("I", NUM), ("J", PESOS), ("K", NUM), ("L", PESOS)):
    celda(rs, f"{col}{r}", f"=SUM({col}{VP0}:{col}{r - 1})", f_tot, fmt, r_sub)
anchos(rs, "BCDEFGHIJKLM", (30, 30, 11, 15, 14, 11, 15, 14, 15, 15, 14, 13))
rs.print_area = f"A1:M{r + 1}"
rs.freeze_panes = "B7"

celda(rs, "O2", "GENERAR PDF PARA EL CLUB", Font(name="Calibri", size=11, bold=True, color="FFFFFF", underline="single"),
      relleno=r_gran)
for col in "OPQ":
    for fila in (2, 3):
        rs[f"{col}{fila}"].fill = r_gran
rs.merge_cells("O2:Q3")
rs["O2"].hyperlink = Hyperlink(ref="O2", location="RESUMEN!O2",
                               tooltip="Generar PDF para el club (todas las hojas menos las de uso interno)")
celda(rs, "O4", "Exporta todas las hojas menos COSTOS, SIMULACIÓN NEGOCIO y CONFIGURACIÓN (uso interno) a un PDF en la "
                "misma carpeta.",
      f_nota, alinear=Alignment(vertical="top", wrap_text=True), borde=False)
rs.merge_cells("O4:Q5")
celda(rs, "O6", "Requiere habilitar macros. Si no funciona: Archivo, Exportar, PDF, con todas las hojas menos COSTOS, "
                "SIMULACIÓN NEGOCIO y CONFIGURACIÓN seleccionadas.", f_nota, alinear=Alignment(vertical="top", wrap_text=True), borde=False)
rs.merge_cells("O6:Q9")
for col in "OPQ":
    rs.column_dimensions[col].width = 14

for k, ws in enumerate(wb.worksheets, start=1):
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.codeName = f"Sheet{k}"
cj.page_setup.fitToHeight = 1
agregar_vba(wb, MACRO_PDF, EVENTO_VINCULO)
wb.save(SALIDA)
print(f"OK  {SALIDA.name}")
