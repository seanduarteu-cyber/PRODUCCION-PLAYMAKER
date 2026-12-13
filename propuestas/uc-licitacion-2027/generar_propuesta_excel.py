"""Propuesta económica para la licitación privada de indumentaria deportiva de la UC (2027 a 2029), en Excel con macros.

Uso:
    python3 propuestas/uc-licitacion-2027/generar_propuesta_excel.py

Lee la planilla de la UC (Requerimiento_Reposicion_UC_2027-2029.xlsx: disciplina, prenda y cantidades inicial 2027,
reposición 2028 y reposición 2029) y crea Propuesta_Licitacion_UC_2027-2029.xlsm, con el formato de las propuestas de
Stade Français, Los Leones y Colo-Colo:
  - RESUMEN: prendas y valor por año (neto de la canasta, con su 5% fijo incluido, y de las demás prendas, IVA,
    total y las dos opciones), por lote del Anexo 5 y por
    disciplina, con los compromisos de la oferta. Vínculo GENERAR PDF PARA LA UC (macro): exporta todas las hojas
    menos las de uso interno (CONFIGURACIÓN, EVALUACIÓN, SIMULACIÓN NEGOCIO y COSTOS).
  - CANASTA ANEXO 5: el Anexo 5 de las bases tal como lo piden (seis lotes con cantidad referencial anual, precio
    unitario neto y subtotal; total neto, IVA y total; descuento, plazo, stock y reposición), el precio de la canasta
    que se evalúa, las condiciones de la oferta (precio único sin importar el volumen, plazo por tamaño de la orden),
    los descuentos (prendas de la canasta: 5% fijo en cualquier orden, ya incluido en sus precios, sin royalty; prendas fuera de la canasta: 10%
    por compra directa del pedido de la temporada en una sola orden, o royalty acumulable de 7% si se compra en varias
    órdenes, canjeable desde 30 días después de la última orden; no se suman) e incentivos. Al final, las
    prendas de la planilla fuera de la canasta y el detalle de las prendas que forman cada lote.
  - PRECIOS: la única lista de precios, ordenada por deporte como la planilla de la UC (una fila por prenda; los kits
    se separan en sus prendas) y sin cantidades: producto Playmaker (lista desplegable) y su lote, precio de lista con
    IVA (se ingresa a mano) y el neto ofertado que se calcula de él (en la canasta, con el 5% fijo incluido), XXS a XXL y XXXL y XXXXL. Precio único: no cambia con el volumen ni con el tamaño de
    la orden. Al final, el peto y la camiseta de líbero, que piden las bases y no están en la planilla.
  - REQUERIMIENTO 2027-2029: la planilla de la UC línea por línea, con el producto y el precio de PRECIOS, su lote,
    cantidades por año y valor neto. Los kits se separan en sus prendas (polera y short, polera y pantalón).
  - EVALUACIÓN (uso interno): simulador del puntaje de la sección 8 de las bases contra un competidor supuesto, con la
    canasta máxima para empatar.
  - CONFIGURACIÓN (uso interno): todos los porcentajes y compromisos de la oferta en un solo lugar.
  - SIMULACIÓN NEGOCIO y COSTOS (uso interno): costo y margen por prenda y resultado por año, con IPC, garantía de fiel
    cumplimiento, stock en reserva, incentivos y patrocinio.
Los precios parten en blanco y se ingresan uno por uno en PRECIOS. Los costos por defecto son referencias (FEVOCHI
y Los Leones 2027, o estimados por confirmar). Si la planilla ya existe, se conservan los valores de las celdas
editables (amarillas).
"""

import re
import sys
from pathlib import Path

import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink

DIR = Path(__file__).parent
sys.path.insert(0, str(DIR.parent))
from vba_proyecto import agregar_vba  # noqa: E402

REQUERIMIENTO = DIR / "Requerimiento_Reposicion_UC_2027-2029.xlsx"
SALIDA = DIR / "Propuesta_Licitacion_UC_2027-2029.xlsm"
PDF = "Propuesta_Economica_Licitacion_UC_2027-2029.pdf"
LOGO = DIR.parent / "_recursos" / "playmaker_logo_horizontal_navy.png"
ANIOS = ["INICIAL 2027", "REPOSICIÓN 2028", "REPOSICIÓN 2029"]

# lotes de la canasta del Anexo 5 (en su orden) y el grupo de las prendas que no calzan en ninguno
LOTES = ["Buzo institucional (chaqueta y pantalón)", "Polera de competencia sublimada", "Short de competencia",
         "Polera de entrenamiento", "Peto de entrenamiento", "Prendas especiales por disciplina"]
FUERA = "Fuera de la canasta del Anexo 5"
GRUPOS = LOTES + [FUERA]
FEV, LEO, EST = "FEVOCHI 2027", "Los Leones 2027", "Estimado: confirmar"
# clave: (nombre, lote, costo unitario neto de referencia, referencia del costo, nota)
PRODUCTOS = {
    "buzo": ("Buzo institucional (chaqueta y pantalón)", LOTES[0], 22000, FEV, None),
    "cam_juego": ("Camiseta de juego sublimada", LOTES[1], 12372, FEV,
                  "Fútbol, futsal, hockey, vóleibol y cross country"),
    "cam_rugby": ("Camiseta de juego rugby", LOTES[1], 14653, LEO, "Tela de rugby de mayor gramaje"),
    "cam_basquet": ("Camiseta de juego básquetbol", LOTES[1], 11000, EST, "Sin mangas, del kit de básquetbol"),
    "cam_atletismo": ("Camiseta de competencia atletismo", LOTES[1], 9500, EST, "Atletismo y cross country"),
    "cam_tenis": ("Polera de competencia tenis y tenis de mesa", LOTES[1], 11000, EST, None),
    "cam_playa": ("Camiseta de juego vóleibol playa", LOTES[1], 14382, FEV, None),
    "short_juego": ("Short de juego", LOTES[2], 8811, FEV, None),
    "short_rugby": ("Short de juego rugby", LOTES[2], 11600, LEO, None),
    "short_basquet": ("Short de juego básquetbol", LOTES[2], 10000, EST, "Del kit de básquetbol"),
    "short_tenis": ("Short de juego tenis con bolsillos", LOTES[2], 9800, EST, None),
    "short_playa": ("Short de juego vóleibol playa", LOTES[2], 11605, FEV, None),
    "pol_entr": ("Polera de entrenamiento", LOTES[3], 9089, FEV, None),
    "peto": ("Peto de entrenamiento", LOTES[4], 3800, EST, "Está en la canasta, no en la planilla de la UC"),
    "cam_balonmano": ("Camiseta de juego balonmano reforzada", LOTES[5], 13500, EST,
                      "Prenda especial de las bases: camiseta reforzada"),
    "cam_libero": ("Camiseta de líbero vóleibol", LOTES[5], 12372, FEV,
                   "Prenda especial de las bases; la planilla no la incluye"),
    "pol_arquero": ("Polera de arquero manga larga", LOTES[5], 14000, EST, "De los kits de arquero"),
    "pant_arquero": ("Pantalón largo de arquero", LOTES[5], 13000, EST, "De los kits de arquero"),
    "calza": ("Calza de competencia", LOTES[5], 15322, FEV, None),
    "calzon_playa": ("Calzón de juego vóleibol playa", LOTES[5], 11000, EST, None),
    "falda_calza": ("Falda de juego con calza interior", LOTES[5], 13000, EST, None),
    "falda": ("Falda de juego", LOTES[5], 10500, EST, None),
    "pol_algodon": ("Polera de algodón escalada", LOTES[5], 7500, EST, None),
    "pol_pres": ("Polera de presentación piqué", FUERA, 12195, FEV, "La prenda más pedida de la planilla"),
    "medias": ("Medias de juego", FUERA, 5000, LEO, None),
    "calcetas": ("Calcetas cortas de juego", FUERA, 3000, EST, None),
    "parka": ("Parka de presentación", FUERA, 35000, LEO, None),
    "poleron": ("Polerón canguro", FUERA, 15000, LEO, None),
    "bolso": ("Bolso deportivo", FUERA, 11000, EST, "Accesorio: las bases lo excluyen salvo el Anexo 6"),
    "mochila": ("Mochila", FUERA, 9500, EST, "Accesorio: las bases lo excluyen salvo el Anexo 6"),
}
ORDEN_PRODUCTOS = sorted(PRODUCTOS, key=lambda k: GRUPOS.index(PRODUCTOS[k][1]))
EXTRAS = ["peto", "cam_libero"]  # piden las bases y no están en la planilla de la UC: van al final de PRECIOS
PR0, RQ0, CO0 = 9, 7, 6  # primera fila de datos de PRECIOS, REQUERIMIENTO y COSTOS
CO1 = CO0 + len(ORDEN_PRODUCTOS) - 1  # COSTOS es el catálogo de productos: lista desplegable y lote

HOJA_RS, HOJA_CA, HOJA_PR, HOJA_RQ = "RESUMEN", "CANASTA ANEXO 5", "PRECIOS", "REQUERIMIENTO 2027-2029"
HOJA_EV, HOJA_CONF, HOJA_SIM, HOJA_CO = "EVALUACIÓN", "CONFIGURACIÓN", "SIMULACIÓN NEGOCIO", "COSTOS"

MACRO_PDF = f"""' Genera el PDF de la propuesta para la UC: todas las hojas visibles menos las internas (COSTOS,
' SIMULACION NEGOCIO, CONFIGURACION y EVALUACION).
Sub GenerarPDFUC()
    Dim hojas() As Variant, n As Integer, ws As Worksheet, ruta As String, activa As Worksheet
    Set activa = ActiveSheet
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name <> "COSTOS" And InStr(1, ws.Name, "NEGOCIO", vbTextCompare) = 0 And _
           InStr(1, ws.Name, "CONFIGURACI", vbTextCompare) = 0 And _
           InStr(1, ws.Name, "EVALUACI", vbTextCompare) = 0 And ws.Visible = xlSheetVisible Then
            n = n + 1
            ReDim Preserve hojas(1 To n)
            hojas(n) = ws.Name
        End If
    Next ws
    ruta = ThisWorkbook.Path & Application.PathSeparator & "{PDF}"
    ThisWorkbook.Worksheets(hojas).Select
    ActiveSheet.ExportAsFixedFormat Type:=xlTypePDF, Filename:=ruta, Quality:=xlQualityStandard, _
        IncludeDocProperties:=True, IgnorePrintAreas:=False, OpenAfterPublish:=True
    activa.Select
    MsgBox "PDF guardado en: " & ruta, vbInformation, "PDF para la UC"
End Sub
"""
EVENTO_VINCULO = """' El vinculo GENERAR PDF de la hoja RESUMEN (su texto de ayuda dice PDF) corre la macro.
Private Sub Workbook_SheetFollowHyperlink(ByVal Sh As Object, ByVal Target As Hyperlink)
    If InStr(1, Target.ScreenTip, "PDF", vbTextCompare) > 0 Then GenerarPDFUC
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
DIAS = '0" días hábiles"'
centro = Alignment(horizontal="center", vertical="center", wrap_text=True)
izq = Alignment(horizontal="left", vertical="center", wrap_text=True)
nota = Alignment(vertical="center")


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
                    if ws.title == HOJA_CONF and c.column == 3:  # CONFIGURACIÓN: por nombre del parámetro
                        previo[("CONF", ws.cell(c.row, 2).value)] = c.value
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


def fila_total(ws, fila, texto, cols_suma, f0, f1, col_ini="B", col_fin=None, formatos=None, fuente=f_tot,
               relleno=r_sub):
    """Fila de total: texto en col_ini, SUM de f0:f1 en cols_suma, el resto vacío con el mismo relleno."""
    col_fin = col_fin or max(cols_suma)
    celda(ws, f"{col_ini}{fila}", texto, fuente, relleno=relleno, alinear=izq)
    for k in range(ord(col_ini) + 1, ord(col_fin) + 1):
        col = chr(k)
        if col in cols_suma:
            fmt = (formatos or {}).get(col, PESOS)
            celda(ws, f"{col}{fila}", f"=SUM({col}{f0}:{col}{f1})", fuente, fmt, relleno)
        else:
            celda(ws, f"{col}{fila}", None, relleno=relleno)


# ---------------------------------------------------------------- lectura de la planilla de la UC

DISCIPLINAS = {  # nombre de la planilla (normalizado) -> nombre a mostrar
    "staff profesores - entrenadores -funcionarios": "Staff (profesores, entrenadores y funcionarios)",
    "selecciones": "Selecciones (todas)",
}
ACENTOS = [("futbol", "fútbol"), ("basquetbol", "básquetbol"), ("voleibol", "vóleibol"), ("cesped", "césped"),
           ("artistica", "artística"), ("gym ritmica", "gimnasia rítmica"), ("tenis mesa", "tenis de mesa"),
           ("pantalon", "pantalón"), ("poleron", "polerón"), ("algodon", "algodón"), ("calzon", "calzón")]


def limpiar(s):
    s = " ".join(str(s or "").split())
    t = s.lower()
    for a, b in ACENTOS:
        t = re.sub(rf"\b{a}\b", b, t)
    t = re.sub(r"\b(h|m|tmh|tmm)\b", lambda m: m.group(1).upper(), t)  # H y M (hombre y mujer) como en la planilla
    return t[:1].upper() + t[1:]


def producto_de(disciplina, prenda):
    """Productos Playmaker de una línea de la planilla: [(clave, componente)]; un kit se separa en sus prendas."""
    d, x = disciplina.lower(), prenda.lower()
    if not x:
        return [(None, None)]
    if "kit portero" in x:
        partes = [("pol_arquero", "polera")]
        if "pantal" in x:
            partes.append(("pant_arquero", "pantalón"))
        elif "short" in x:
            partes.append(("short_juego", "short"))
        if "medias" in x:
            partes.append(("medias", "medias"))
        return partes
    if "kit uniforme" in x:
        return [("cam_basquet", "polera"), ("short_basquet", "short")]
    for clave, palabras in (("bolso", ["bolso"]), ("mochila", ["mochila"]), ("buzo", ["buzo"]), ("parka", ["parka"]),
                            ("poleron", ["polerón", "poleron"]), ("pol_pres", ["presentaci"]),
                            ("pol_algodon", ["algod"]), ("pol_entr", ["entrenamiento"]), ("medias", ["media"]),
                            ("calcetas", ["calceta"])):
        if any(p in x for p in palabras):
            return [(clave, None)]
    if "falda" in x:
        return [("falda_calza" if "calza" in x else "falda", None)]
    if "calza" in x:
        return [("calza", None)]
    if "calz" in x:
        return [("calzon_playa", None)]
    if "short" in x:
        if "rugby" in d:
            return [("short_rugby", None)]
        if "playa" in d:
            return [("short_playa", None)]
        if "tenis" in d and "mesa" not in d:
            return [("short_tenis", None)]
        return [("short_juego", None)]
    if "camiseta" in x:
        for clave, palabras in (("cam_rugby", ["rugby"]), ("cam_atletismo", ["atletismo", "cross"]),
                                ("cam_tenis", ["tenis"]), ("cam_playa", ["playa"]), ("cam_balonmano", ["balonmano"])):
            if any(p in d for p in palabras):
                return [(clave, None)]
        return [("cam_juego", None)]
    return [(None, None)]


# Nombres de prendas de la planilla de la UC corregidos por Playmaker; la observación guarda el nombre original
NOMBRE_PRENDA = {("Vóleibol playa mujeres", "Camiseta juego local"): "Top de juego local"}


def leer_requerimiento():
    """[(disciplina, prenda de la planilla, producto, componente, [2027, 2028, 2029], observación)]"""
    ws = openpyxl.load_workbook(REQUERIMIENTO, data_only=True).worksheets[0]
    filas, disciplina = [], None
    for r in range(6, ws.max_row + 1):
        if ws.cell(r, 3).value:
            original = " ".join(str(ws.cell(r, 3).value).split())
            disciplina = DISCIPLINAS.get(original.lower(), limpiar(original))
        prenda = " ".join(str(ws.cell(r, 4).value or "").split())
        cant = [int(ws.cell(r, k).value or 0) for k in (5, 6, 7)]
        if disciplina is None or (not prenda and not any(cant)):
            continue
        partes = producto_de(disciplina, prenda)
        for clave, comp in partes:
            obs = []
            if clave is None:
                obs.append("La planilla no indica la prenda: por confirmar con la UC")
            if comp:
                obs.append(f"Kit separado en prendas: {comp}")
            if "3x3 hombres" in disciplina.lower() and "kit" in prenda.lower() and " m " in f" {prenda.lower()} ":
                obs.append("La planilla dice M (mujer): se asume kit de hombre")
            if clave in ("bolso", "mochila"):
                obs.append("Accesorio: las bases lo excluyen salvo que lo incluya el Anexo 6")
            nombre = limpiar(prenda) if prenda else "(sin descripción)"
            if (disciplina, nombre) in NOMBRE_PRENDA:
                obs.append(f"En la planilla de la UC figura como {nombre}")
                nombre = NOMBRE_PRENDA[(disciplina, nombre)]
            filas.append((disciplina, nombre, clave, comp, cant, ". ".join(obs) or None))
    return filas


REQ = leer_requerimiento()

# ---------------------------------------------------------------- libro y hojas
wb = openpyxl.Workbook()
rs = wb.active
rs.title = HOJA_RS
ca = wb.create_sheet(HOJA_CA)
pr = wb.create_sheet(HOJA_PR)
rq = wb.create_sheet(HOJA_RQ)
ev = wb.create_sheet(HOJA_EV)
cf = wb.create_sheet(HOJA_CONF)
sn = wb.create_sheet(HOJA_SIM)
co = wb.create_sheet(HOJA_CO)

# ---------------------------------------------------------------- CONFIGURACIÓN
encabezado(cf, "CONFIGURACIÓN: COMPROMISOS Y SUPUESTOS DE LA OFERTA (USO INTERNO, NO VA EN EL PDF)",
           "Todos los porcentajes y compromisos en un solo lugar: las demás hojas los toman de aquí. Celdas amarillas "
           "editables.")
cabecera(cf, 5, 2, ["PARÁMETRO", "VALOR", "DÓNDE SE USA Y QUÉ DICEN LAS BASES"], alto=26)
CONF = {}
r = 6
for clave_c, txt, v, fmt, uso in [
    ("OFERTA (ANEXO 5)", None, None, None, None),
    ("iva", "IVA", 0.19, "0%", "Todas las hojas"),
    ("desc_incond", "Descuento fijo en las prendas de la canasta del Anexo 5 (incondicional, en cualquier orden de "
                    "compra)", 0.05, "0.0%",
     "Es el descuento incondicional del Anexo 5 (sección 9) y va incluido en el precio neto de cada prenda de la "
     "canasta (PRECIOS): todos los valores lo traen. Las prendas de la canasta no participan de las opciones 1 y 2 ni "
     "suman royalty"),
    ("desc", "Opción 1, compra directa: descuento en las prendas fuera de la canasta si la UC compra el pedido de la "
             "temporada en una sola orden", 0.10, "0.0%",
     "Solo prendas fuera de la canasta. Condicionado a la compra directa: no cambia el precio evaluado. La UC elige "
     "esta o la opción 2"),
    ("plazo_ini", "Plazo de entrega inicial comprometido (canasta 2027)", 45, DIAS,
     "Puntaje = 100 por el plazo más breve dividido por el ofertado (10%). Multa 0,5% diario por atraso"),
    ("stock", "Stock en reserva local acreditado (% de las cantidades anuales)", 0.15, "0%",
     "100 puntos con 15% o más y reposición en 10 días o menos (15%)"),
    ("plazo_rep", "Plazo de reposición garantizado", 10, DIAS, "Ver la fila anterior"),
    ("incentivo", "Incentivos a deportistas (% del costo anual de la canasta, en prendas garantizadas)", 0.01, "0.0%",
     "100 puntos con 1% o más; 50 si es menos; 0 si no hay (5%)"),
    ("royalty", "Opción 2, compras durante el año en varias órdenes: royalty acumulable a favor de la UC sobre las "
                "prendas fuera de la canasta", 0.07,
     "0.0%", "No se suma a la opción 1. Las prendas de la canasta no suman royalty. Se acumula con cada orden; la UC lo "
     "canjea en cualquier momento desde 30 días después de la última orden de compra realizada. Sección 9: no suma "
     "puntaje"),
    ("PLAZO DE ENTREGA POR TAMAÑO DE LA ORDEN", None, None, None, None),
    ("tramo1", "Tramo 1: órdenes de hasta", 500, '#,##0" prendas"', "Órdenes más chicas, plazo menor. CANASTA ANEXO 5"),
    ("dias1", "Tramo 1: plazo de entrega", 15, DIAS, None),
    ("tramo2", "Tramo 2: órdenes de hasta", 1500, '#,##0" prendas"', None),
    ("dias2", "Tramo 2: plazo de entrega", 25, DIAS, None),
    ("tramo3", "Tramo 3: órdenes de hasta", 3000, '#,##0" prendas"', None),
    ("dias3", "Tramo 3: plazo de entrega", 35, DIAS,
     "Órdenes mayores, como la canasta 2027: el plazo de entrega inicial comprometido"),
    ("PRECIOS POR TALLA", None, None, None, None),
    ("rec_talla", "Recargo tallas XXXL y XXXXL sobre el precio XXS a XXL", 0.10, "0%",
     "Las bases piden precios por categoría y talla. PRECIOS. No hay recargo por volumen: precio único"),
    ("CONTRATO", None, None, None, None),
    ("garantia", "Garantía de fiel cumplimiento (% del valor neto del primer año)", 0.05, "0%",
     "Sección 11: boleta o póliza a primer requerimiento por 36 meses más 90 días"),
    ("costo_gar", "Costo anual de la boleta o póliza (% del monto garantizado)", 0.02, "0.0%", "SIMULACIÓN NEGOCIO"),
    ("ipc", "IPC anual supuesto (reajuste desde el mes 13)", 0.03, "0.0%",
     "Sección 14: precios fijos 12 meses y luego reajuste por IPC. SIMULACIÓN NEGOCIO"),
    ("SIMULACIÓN DEL NEGOCIO", None, None, None, None),
    ("modalidad", "Opción que elige la UC (para la simulación)", "Compra única", None,
     "Compra única o Royalty acumulable (lista desplegable). SIMULACIÓN NEGOCIO"),
    ("compra", "Compra efectiva de la UC (% de las cantidades de la planilla)", 1.0, "0%",
     "No hay compra mínima ni volumen garantizado (sección 3)"),
    ("infl", "Alza anual de costos supuesta", 0.03, "0.0%", "SIMULACIÓN NEGOCIO"),
    ("otros", "Otros costos (% de la venta neta: nombre y número, embalaje por deportista, flete)", 0.05, "0%",
     "SIMULACIÓN NEGOCIO"),
    ("costo_stock", "Costo financiero anual del stock en reserva (% de su costo)", 0.12, "0%", "SIMULACIÓN NEGOCIO"),
    ("margen_obj", "Margen bruto objetivo para el precio sugerido", 0.35, "0%", "COSTOS: precio sugerido"),
]:
    if txt is None:
        subtitulo(cf, r, clave_c, "B", "D")
    else:
        celda(cf, f"B{r}", txt, alinear=izq)
        celda(cf, f"C{r}", PREVIO.get(("CONF", txt), v), f_input, fmt, r_input)
        celda(cf, f"D{r}", uso, f_nota, alinear=izq)
        CONF[clave_c] = f"{q(HOJA_CONF)}!$C${r}"
        if clave_c == "modalidad":
            validar_lista(cf, f"C{r}", '"Compra única,Royalty acumulable"')
    r += 1
anchos(cf, "BCD", (70, 18, 80))

# ---------------------------------------------------------------- PRECIOS
encabezado(pr, "LISTA DE PRECIOS UNITARIOS NETOS POR DEPORTE",
           "Pesos chilenos. Se ingresa el precio de lista con IVA de cada prenda (columna amarilla) y la planilla calcula "
           "el precio neto ofertado: precio con IVA dividido por 1,19 y redondeado al peso; en las prendas de la canasta "
           "del Anexo 5 se le aplica además el descuento fijo (incondicional) y se redondea al peso. Lo que se oferta y "
           "se evalúa es el precio neto ofertado. Las "
           "prendas de la planilla de reposición de la UC en su mismo orden; los kits se separan en sus prendas. Incluyen personalización (escudo y logos UC, nombre y número), embalaje por "
           "disciplina, categoría y talla, flete y seguro hasta Campus San Joaquín. Precios fijos los primeros 12 meses "
           "y luego reajuste anual por IPC.")
for f, (txt, v, fmt) in enumerate([("Recargo tallas XXXL y XXXXL", f"={CONF['rec_talla']}", "0%"),
                                   ("IVA", f"={CONF['iva']}", "0%"),
                                   ("Precio único", "El mismo precio para cualquier cantidad: sin mínimo por orden ni "
                                                    "recargo por reposición de bajo volumen", None)], start=4):
    celda(pr, f"C{f}", txt, f_tot, alinear=izq)
    celda(pr, f"D{f}", v, formato=fmt, alinear=izq)
PR1 = PR0 + len(REQ) + len(EXTRAS) - 1
for f, (txt, v) in enumerate([("Líneas de la planilla de la UC", f"=MAX(B{PR0}:B{PR1})"),
                              ("Prendas con precio", f"=COUNT(I{PR0}:I{PR1})"),
                              ("Prendas sin precio", f"=COUNTBLANK(I{PR0}:I{PR1})")], start=4):
    celda(pr, f"F{f}", txt, f_tot, alinear=izq)
    celda(pr, f"G{f}", v, f_tot, NUM)
cabecera(pr, 8, 2, ["N°", "DISCIPLINA", "PRENDA EN LA PLANILLA DE LA UC", "PRODUCTO PLAYMAKER",
                    "LOTE DE LA CANASTA (ANEXO 5)", "PRECIO NETO OFERTADO TALLAS XXS A XXL (CANASTA CON 5% INCLUIDO)",
                    "PRECIO NETO OFERTADO TALLAS XXXL Y XXXXL", "PRECIO DE LISTA CON IVA TALLAS XXS A XXL (SE INGRESA)",
                    "OBSERVACIONES"], alto=60)
LISTA_PRODUCTOS = f"{q(HOJA_CO)}!$B${CO0}:$B${CO1}"
TABLA_LOTE = f"{q(HOJA_CO)}!$B${CO0}:$C${CO1}"
PRR = lambda col: f"{q(HOJA_PR)}!${col}${PR0}:${col}${PR1}"  # noqa: E731


def fila_precio(r, n, disciplina, prenda, producto, obs):
    celda(pr, f"B{r}", n, formato=NUM)
    celda(pr, f"C{r}", disciplina, alinear=izq)
    celda(pr, f"D{r}", prenda, alinear=izq)
    entrada(pr, f"E{r}", producto, alinear=izq)
    celda(pr, f"F{r}", f'=IF(E{r}="","",IFERROR(VLOOKUP(E{r},{TABLA_LOTE},2,0),""))', alinear=izq)
    celda(pr, f"G{r}", f'=IF(I{r}="","",ROUND(ROUND(I{r}/(1+$D$5),0)*(1-IF(OR(F{r}="",F{r}="{FUERA}"),0,'
                       f'{CONF["desc_incond"]})),0))', formato=PESOS)
    celda(pr, f"H{r}", f'=IF(G{r}="","",ROUND(G{r}*(1+$D$4),0))', formato=PESOS)
    entrada(pr, f"I{r}", None, PESOS)
    entrada(pr, f"J{r}", obs, alinear=izq)


FILA_PR_REQ = []  # fila de PRECIOS de cada línea de REQUERIMIENTO (mismo orden)
r, n = PR0, 0
for k, (disciplina, prenda, clave, comp, _cant, obs) in enumerate(REQ):
    if comp in (None, "polera"):  # cada línea de la planilla; las prendas de un kit comparten el número
        n += 1
    FILA_PR_REQ.append(r)
    obs_pr = ". ".join(o for o in (obs or "").split(". ") if o and not o.startswith("Kit separado")) or None
    fila_precio(r, n, disciplina, f"{prenda}: {comp}" if comp else prenda,
                PREVIO.get((HOJA_RQ, f"D{RQ0 + k}"), PRODUCTOS[clave][0] if clave else None), obs_pr)
    r += 1
for clave in EXTRAS:
    fila_precio(r, None, "Prendas de las bases que no están en la planilla", "No está en la planilla de la UC",
                PRODUCTOS[clave][0], PRODUCTOS[clave][4])
    r += 1
validar_lista(pr, f"E{PR0}:E{PR1}", f"={LISTA_PRODUCTOS}")
pr.conditional_formatting.add(f"I{PR0}:I{PR1}", FormulaRule(formula=[f'ISBLANK($I{PR0})'], fill=r_rojo))
celda(pr, f"B{r + 1}", "Las prendas fuera de la canasta del Anexo 5 son las que pide la planilla de reposición de la UC "
                       "y no calzan en ninguno de sus seis lotes: su lote queda por confirmar con la UC.",
      f_nota, alinear=nota, borde=False)
pr.auto_filter.ref = f"B8:J{PR1}"
anchos(pr, "BCDEFGHIJ", (6, 26, 44, 36, 30, 14, 14, 14, 44))
pr.freeze_panes = f"E{PR0}"
pr.print_title_rows = "8:8"

# ---------------------------------------------------------------- REQUERIMIENTO 2027-2029
encabezado(rq, "REQUERIMIENTO 2027-2029 VALORIZADO",
           "La planilla de reposición de la UC línea por línea, con el producto Playmaker, su lote del Anexo 5 y su precio "
           "neto ofertado de la hoja PRECIOS (en la canasta, con el 5% fijo incluido). Los kits se separan en sus prendas. Valores netos a precios 2027: desde el mes 13 se "
           "reajustan por IPC.")
celda(rq, "B4", "Celdas amarillas editables: cantidades. El producto y el precio se cambian en la hoja PRECIOS. En rojo, "
                "líneas con cantidad y sin precio.", f_nota, alinear=nota, borde=False)
cabecera(rq, 6, 2, ["DISCIPLINA", "PRENDA EN LA PLANILLA DE LA UC", "PRODUCTO PLAYMAKER", "LOTE DEL ANEXO 5",
                    "INICIAL 2027", "REPOSICIÓN 2028", "REPOSICIÓN 2029", "TOTAL 36 MESES", "PRECIO NETO UNITARIO",
                    "VALOR NETO 2027", "VALOR NETO 2028", "VALOR NETO 2029", "VALOR NETO 36 MESES", "OBSERVACIONES"],
         alto=40)
r = RQ0
for k, (disciplina, prenda, _clave, _comp, cant, obs) in enumerate(REQ):
    fp = FILA_PR_REQ[k]
    celda(rq, f"B{r}", disciplina, alinear=izq)
    celda(rq, f"C{r}", prenda, alinear=izq)
    celda(rq, f"D{r}", f'=IF({q(HOJA_PR)}!E{fp}="","",{q(HOJA_PR)}!E{fp})', alinear=izq)
    celda(rq, f"E{r}", f"={q(HOJA_PR)}!F{fp}", alinear=izq)
    for col, v in zip("FGH", cant):
        entrada(rq, f"{col}{r}", v or None, NUM)
    celda(rq, f"I{r}", f"=N(F{r})+N(G{r})+N(H{r})", formato=NUM)
    celda(rq, f"J{r}", f"=N({q(HOJA_PR)}!G{fp})", formato=PESOS)
    for col, cq in zip("KLM", "FGH"):
        celda(rq, f"{col}{r}", f"=N({cq}{r})*J{r}", formato=PESOS)
    celda(rq, f"N{r}", f"=K{r}+L{r}+M{r}", formato=PESOS)
    celda(rq, f"O{r}", obs, f_nota, alinear=izq)
    r += 1
RQ1 = r - 1
RQ_TOT = r
fila_total(rq, RQ_TOT, "TOTAL", "FGHIKLMN", RQ0, RQ1, col_fin="O", formatos={c: NUM for c in "FGHI"}, fuente=f_gran,
           relleno=r_gran)
rq.conditional_formatting.add(f"J{RQ0}:J{RQ1}", FormulaRule(formula=[f'AND($J{RQ0}=0,$I{RQ0}>0)'], fill=r_rojo))
rq.auto_filter.ref = f"B6:O{RQ1}"
anchos(rq, "BCDEFGHIJKLMNO", (30, 40, 36, 30, 10, 11, 11, 10, 12, 14, 14, 14, 15, 44))
rq.freeze_panes = "D7"
RQR = lambda col: f"{q(HOJA_RQ)}!${col}${RQ0}:${col}${RQ1}"  # noqa: E731

# ---------------------------------------------------------------- CANASTA ANEXO 5
encabezado(ca, "ANEXO 5: OFERTA ECONÓMICA, CANJE Y PATROCINIO",
           "Formato del Anexo 5 de las bases. Cantidad referencial anual: compra inicial 2027 de la planilla de reposición "
           "de la UC, mientras el Anexo 6 no fije las cantidades. Precio de lista neto de cada lote (columna F): promedio "
           "ponderado de los precios de lista sin IVA de sus prendas en la hoja PRECIOS, redondeado al peso. Precio "
           "unitario neto ofertado (columna D): el de lista menos el descuento incondicional, redondeado al peso; la "
           "columna G muestra el descuento por unidad. Pesos chilenos.")


def fila_dato(r, txt, v, fmt=None, fuente=f_tot, texto_largo=False):
    """Concepto en B (combinado hasta D) y valor en E; un texto largo va en C:E."""
    celda(ca, f"B{r}", txt, alinear=izq)
    if texto_largo:
        celda(ca, f"C{r}", v, alinear=izq)
        celda(ca, f"D{r}", None)
        celda(ca, f"E{r}", None)
        ca.merge_cells(f"C{r}:E{r}")
    else:
        celda(ca, f"C{r}", None)
        celda(ca, f"D{r}", None)
        ca.merge_cells(f"B{r}:D{r}")
        celda(ca, f"E{r}", v, fuente, fmt)


celda(ca, "B5", "1. CANASTA PRINCIPAL DE EVALUACIÓN, SUMINISTRO ORDINARIO", f_sec, alinear=nota, borde=False)
cabecera(ca, 6, 2, ["LOTE / CATEGORÍA DE PRENDA", "CANTIDAD REFERENCIAL ANUAL",
                    "PRECIO UNITARIO NETO CON DESCUENTO INCONDICIONAL (CLP)", "SUBTOTAL NETO (CLP)",
                    "PRECIO UNITARIO NETO DE LISTA, SIN DESCUENTO (CLP)", "DESCUENTO INCONDICIONAL POR UNIDAD (CLP)"],
         alto=52)
# precio de lista neto de cada línea de la planilla: PRECIOS!I (con IVA) sin IVA, en el mismo orden que REQUERIMIENTO
PR_LISTA_REQ = f"{q(HOJA_PR)}!$I${PR0}:$I${PR0 + len(REQ) - 1}"
CA0 = 7
r = CA0
for lote in LOTES:
    celda(ca, f"B{r}", lote, alinear=izq)
    celda(ca, f"C{r}", f"=SUMIF({RQR('E')},B{r},{RQR('F')})", formato=NUM)
    celda(ca, f"D{r}", f"=ROUND(F{r}*(1-{CONF['desc_incond']}),0)", formato=PESOS)
    celda(ca, f"E{r}", f"=C{r}*D{r}", formato=PESOS)
    celda(ca, f"F{r}", f"=IF(C{r}=0,ROUND(IFERROR(SUMPRODUCT(({PRR('F')}=B{r})*ROUND({PRR('I')}/(1+{CONF['iva']}),0))"
                       f"/COUNTIFS({PRR('F')},B{r},{PRR('I')},\"<>\"),0),0),"
                       f"ROUND(SUMPRODUCT(({RQR('E')}=B{r})*{RQR('F')}*ROUND({PR_LISTA_REQ}/(1+{CONF['iva']}),0))"
                       f"/C{r},0))", formato=PESOS)
    celda(ca, f"G{r}", f"=F{r}-D{r}", formato=PESOS)
    r += 1
CA1 = r - 1
CA_TOT = r
celda(ca, f"B{r}", "TOTAL NETO CANASTA ANUAL", f_tot, relleno=r_sub, alinear=izq)
celda(ca, f"C{r}", f"=SUM(C{CA0}:C{CA1})", f_tot, NUM, r_sub)
celda(ca, f"D{r}", None, relleno=r_sub)
celda(ca, f"E{r}", f"=SUM(E{CA0}:E{CA1})", f_tot, PESOS, r_sub)
r += 1
CA_IVA = r
celda(ca, f"B{r}", "IVA", alinear=izq)
celda(ca, f"C{r}", None)
celda(ca, f"D{r}", f"={CONF['iva']}", formato="0%")
celda(ca, f"E{r}", f"=ROUND(E{CA_TOT}*D{r},0)", formato=PESOS)
r += 1
CA_TOTAL = r
celda(ca, f"B{r}", "TOTAL GENERAL CON IVA (CLP)", f_gran, relleno=r_gran, alinear=izq)
celda(ca, f"C{r}", None, relleno=r_gran)
celda(ca, f"D{r}", None, relleno=r_gran)
celda(ca, f"E{r}", f"=E{CA_TOT}+E{CA_IVA}", f_gran, PESOS, r_gran)
r += 2
fila_dato(r, "Descuento incondicional ofrecido (%)",
          f'=FIXED({CONF["desc_incond"]}*100,0)&"%, ya aplicado en el precio unitario neto con descuento y en el '
          f'total neto de la canasta"',
          texto_largo=True)
r += 1
for txt, v, fmt in [("Plazo de entrega inicial comprometido (días hábiles)", f"={CONF['plazo_ini']}", DIAS),
                    ("Porcentaje de stock en reserva local acreditado (%)", f"={CONF['stock']}", "0%"),
                    ("Plazo de reposición garantizado (días hábiles)", f"={CONF['plazo_rep']}", DIAS)]:
    fila_dato(r, txt, v, fmt)
    r += 1
r += 1
celda(ca, f"B{r}", "PRECIO DE LA CANASTA QUE SE EVALÚA (30% DEL PUNTAJE)", f_sec, alinear=nota, borde=False)
r += 1
fila_dato(r, "Descuento incondicional (incluido en los precios unitarios netos de la canasta)",
          f"={CONF['desc_incond']}", "0.0%", f_norm)
r += 1
CA_NETO = r
celda(ca, f"B{r}", "PRECIO NETO DE LA CANASTA PARA LA EVALUACIÓN", f_gran, relleno=r_gran, alinear=izq)
celda(ca, f"C{r}", None, relleno=r_gran)
celda(ca, f"D{r}", None, relleno=r_gran)
ca.merge_cells(f"B{r}:D{r}")
celda(ca, f"E{r}", f"=E{CA_TOT}", f_gran, PESOS, r_gran)
r += 1
celda(ca, f"B{r}", "Las bases evalúan solo el precio neto de suministro ordinario y el descuento incondicional (sección 9). "
                   "Los precios de la canasta ya incluyen este descuento fijo, válido en cualquier orden de compra; "
                   "estas prendas no participan de las opciones 1 y 2 ni suman royalty.", f_nota, alinear=nota, borde=False)
r += 2
celda(ca, f"B{r}", "OPCIONES DE DESCUENTO PARA LAS PRENDAS FUERA DE LA CANASTA (SE ELIGE UNA; NO SE SUMAN)", f_sec,
      alinear=nota, borde=False)
r += 1
CA_F27 = r
fila_dato(r, "Prendas fuera de la canasta: compra 2027 de la planilla (neto, sin descuento)",
          f'=SUMIF({RQR("E")},"{FUERA}",{RQR("K")})', PESOS, f_norm)
r += 1
fila_dato(r, "Opción 1, compra directa: todo el pedido de la temporada en una sola orden de compra (descuento)",
          f"={CONF['desc']}", "0.0%")
r += 1
fila_dato(r, "Neto de las prendas fuera de la canasta con la opción 1",
          f"=E{CA_F27}-ROUND(E{CA_F27}*{CONF['desc']},0)", PESOS, f_norm)
r += 1
fila_dato(r, "IVA", f"=ROUND(E{r - 1}*{CONF['iva']},0)", PESOS, f_norm)
r += 1
fila_dato(r, "Total con descuento e IVA (CLP)", f"=E{r - 2}+E{r - 1}", PESOS)
r += 1
fila_dato(r, "Opción 2, compras durante el año en varias órdenes: royalty acumulable a favor de la UC",
          f"={CONF['royalty']}", "0.0%")
r += 1
fila_dato(r, "Royalty sobre las prendas fuera de la canasta, compra 2027 (CLP)",
          f"=ROUND(E{CA_F27}*{CONF['royalty']},0)", PESOS, f_norm)
r += 1
fila_dato(r, "Canje del royalty", "En cualquier momento, desde 30 días después de la última orden de compra realizada",
          texto_largo=True)
r += 2
celda(ca, f"B{r}", "CONDICIONES DE LA OFERTA", f_sec, alinear=nota, borde=False)
r += 1
for txt, v, fmt, largo in [
    ("Precio único por prenda", "Igual para cualquier volumen de compra y tamaño de orden: sin mínimo por orden y sin "
                                "recargo por reposición de bajo volumen", None, True),
    ("Recargo tallas XXXL y XXXXL sobre el precio XXS a XXL", f"={CONF['rec_talla']}", "0%", False),
    ("Stock en reserva local: prendas, sobre la cantidad referencial anual de la canasta",
     f"=ROUND(C{CA_TOT}*{CONF['stock']},0)", NUM, False),
    ("Stock en reserva local: prendas, sobre la compra 2027 de toda la planilla de la UC",
     f"=ROUND({q(HOJA_RQ)}!F{RQ_TOT}*{CONF['stock']},0)", NUM, False),
    ("Reposición de prendas rechazadas", 3, DIAS, False),
    ("Garantía técnica por prenda (desde la recepción conforme)", "12 meses", None, False),
    ("Vigencia de la oferta (desde el cierre de recepción)", "90 días corridos", None, False),
]:
    fila_dato(r, txt, v, fmt, texto_largo=largo)
    r += 1
r += 1
celda(ca, f"B{r}", "PLAZO DE ENTREGA SEGÚN EL TAMAÑO DE LA ORDEN DE COMPRA", f_sec, alinear=nota, borde=False)
r += 1
cabecera(ca, r, 2, ["TAMAÑO DE LA ORDEN", "", "", "PLAZO DE ENTREGA"], alto=24)
ca.merge_cells(f"B{r}:D{r}")
r += 1
t1, t2, t3 = CONF["tramo1"], CONF["tramo2"], CONF["tramo3"]
for txt, v in [(f'="Hasta "&FIXED({t1},0)&" prendas"', CONF["dias1"]),
               (f'="De "&FIXED({t1}+1,0)&" a "&FIXED({t2},0)&" prendas"', CONF["dias2"]),
               (f'="De "&FIXED({t2}+1,0)&" a "&FIXED({t3},0)&" prendas"', CONF["dias3"]),
               (f'="Más de "&FIXED({t3},0)&" prendas, como la canasta 2027"', CONF["plazo_ini"])]:
    fila_dato(r, txt, f"={v}", DIAS)
    r += 1
celda(ca, f"B{r}", "Días hábiles desde la orden de compra con los diseños y la muestra patrón aprobados (visto bueno de la UC).",
      f_nota, alinear=nota, borde=False)
r += 2
celda(ca, f"B{r}", "2. PROPUESTA OPCIONAL DE CANJE / PATROCINIO PUBLICITARIO (NO CUENTA PARA EL RANKING)", f_sec,
      alinear=nota, borde=False)
r += 1
CA_ROY = r + 3
for txt, v, fmt, largo in [
    ("Modalidad", f'="Opción 2 de descuento, para las prendas fuera de la canasta compradas en varias órdenes durante '
                  f'el año; las prendas de la canasta no suman royalty. Con la opción 1, compra directa del pedido de '
                  f'la temporada, el descuento es de "&FIXED({CONF["desc"]}*100,0)&"%; no se suman"', None, True),
    ("Royalty acumulable a favor de la UC sobre sus compras netas de prendas fuera de la canasta (%)",
     f"={CONF['royalty']}", "0.0%", False),
    ("Forma de pago del royalty", "Se acumula con cada orden de compra y la UC lo canjea en cualquier momento desde 30 "
                                  "días después de la última orden de compra realizada", None, True),
    ("Valor monetario de prendas aportadas a título de patrocinio anual (CLP), sobre la compra 2027 de prendas fuera "
     "de la canasta", f"=ROUND(E{CA_F27}*{CONF['royalty']},0)", PESOS, False),
    ("Precio total con esquema de patrocinio/canje publicitario (CLP neto): la canasta no suma royalty",
     f"=E{CA_NETO}", PESOS, False),
    ("Contraprestaciones publicitarias solicitadas a la UC", "Por definir con la UC (requiere aprobación escrita)",
     None, True),
    ("Valor asignado a cada espacio o contraprestación solicitada", "Por definir", None, True),
]:
    fila_dato(r, txt, v, fmt, texto_largo=largo)
    r += 1
r += 1
celda(ca, f"B{r}", "PROGRAMA DE INCENTIVOS A DEPORTISTAS DESTACADOS", f_sec, alinear=nota, borde=False)
r += 1
CA_INC = r
fila_dato(r, "Porcentaje del costo anual de la canasta", f"={CONF['incentivo']}", "0.0%")
r += 1
fila_dato(r, "Valor anual garantizado en prendas para seleccionados (neto)", f"=ROUND(E{CA_NETO}*E{CA_INC},-3)", PESOS)
r += 1
fila_dato(r, "Detalle del programa", "Prendas garantizadas, sin condiciones, para seleccionados y campeones nacionales "
                                     "que defina la Dirección de Deportes UC", texto_largo=True)
r += 3

# prendas de la planilla que no forman parte de la canasta
celda(ca, f"B{r}", "PRENDAS DE LA PLANILLA QUE NO FORMAN PARTE DE LA CANASTA (NO SE EVALÚAN; LOTE POR CONFIRMAR CON LA UC)",
      f_sec, alinear=nota, borde=False)
r += 1
cabecera(ca, r, 2, ["PRENDA", "CANTIDAD 2027", "PRECIO UNITARIO NETO (PROMEDIO)", "SUBTOTAL NETO"], alto=30)
r += 1
CF0 = r
for k in ORDEN_PRODUCTOS:
    if PRODUCTOS[k][1] != FUERA:
        continue
    celda(ca, f"B{r}", PRODUCTOS[k][0], alinear=izq)
    celda(ca, f"C{r}", f"=SUMIF({RQR('D')},B{r},{RQR('F')})", formato=NUM)
    celda(ca, f"D{r}", f"=IF(C{r}=0,IFERROR(AVERAGEIF({PRR('E')},B{r},{PRR('G')}),0),E{r}/C{r})", formato=PESOS)
    celda(ca, f"E{r}", f"=SUMIF({RQR('D')},B{r},{RQR('K')})", formato=PESOS)
    r += 1
CF1 = r - 1
CA_FUERA = r
fila_total(ca, r, "Total neto fuera de la canasta", "CE", CF0, CF1, col_fin="E", formatos={"C": NUM})
r += 1
celda(ca, f"B{r}", "TOTAL NETO COMPRA 2027 DE LA PLANILLA (CANASTA CON SU 5% INCLUIDO Y OTRAS PRENDAS)", f_tot,
      relleno=r_sub, alinear=izq)
celda(ca, f"C{r}", f"=C{CA_TOT}+C{CA_FUERA}", f_tot, NUM, r_sub)
celda(ca, f"D{r}", None, relleno=r_sub)
celda(ca, f"E{r}", f"=E{CA_TOT}+E{CA_FUERA}", f_tot, PESOS, r_sub)
r += 3

# detalle: prendas de la planilla que forman cada lote de la canasta
celda(ca, f"B{r}", "DETALLE DE LA CANASTA: PRENDAS DE LA PLANILLA QUE FORMAN CADA LOTE", f_sec, alinear=nota, borde=False)
r += 1
cabecera(ca, r, 2, ["LOTE, DISCIPLINA Y PRENDA", "CANTIDAD 2027", "PRECIO UNITARIO NETO", "SUBTOTAL NETO"], alto=30)
r += 1
SUB_LOTES = []
for lote in LOTES:
    subtitulo(ca, r, lote.upper(), "B", "E")
    r += 1
    d0 = r
    for k, (disciplina, prenda, clave, comp, _cant, _obs) in enumerate(REQ):
        if clave is None or PRODUCTOS[clave][1] != lote:
            continue
        celda(ca, f"B{r}", f"{disciplina}: {prenda}" + (f" ({comp})" if comp else ""), alinear=izq)
        celda(ca, f"C{r}", f"=N({q(HOJA_RQ)}!F{RQ0 + k})", formato=NUM)
        celda(ca, f"D{r}", f"=N({q(HOJA_PR)}!G{FILA_PR_REQ[k]})", formato=PESOS)
        celda(ca, f"E{r}", f"=C{r}*D{r}", formato=PESOS)
        r += 1
    if r == d0:  # lote sin prendas en la planilla (peto): solo su precio de la lista
        celda(ca, f"B{r}", "Sin prendas en la planilla de la UC: precio de la lista de precios", f_nota, alinear=izq)
        celda(ca, f"C{r}", 0, formato=NUM)
        celda(ca, f"D{r}", f"=D{CA0 + LOTES.index(lote)}", formato=PESOS)
        celda(ca, f"E{r}", 0, formato=PESOS)
        r += 1
    SUB_LOTES.append(r)
    celda(ca, f"B{r}", f"Subtotal: precio unitario del lote = subtotal / cantidad", f_tot, relleno=r_sub, alinear=izq)
    celda(ca, f"C{r}", f"=SUM(C{d0}:C{r - 1})", f_tot, NUM, r_sub)
    celda(ca, f"D{r}", f"=IF(C{r}=0,D{r - 1},ROUND(E{r}/C{r},0))", f_tot, PESOS, r_sub)
    celda(ca, f"E{r}", f"=SUM(E{d0}:E{r - 1})", f_tot, PESOS, r_sub)
    r += 1
celda(ca, f"B{r}", "Control: diferencia entre el detalle y la canasta (cero, o unos pesos por el redondeo del precio "
                   "unitario; si es mayor, se cambió el producto de alguna prenda a otro lote)", f_nota, alinear=izq)
celda(ca, f"C{r}", None)
celda(ca, f"D{r}", None)
ca.merge_cells(f"B{r}:D{r}")
celda(ca, f"E{r}", "=" + "+".join(f"E{x}" for x in SUB_LOTES) + f"-E{CA_TOT}", f_tot, PESOS)
anchos(ca, "BCDEFG", (70, 16, 18, 20, 18, 16))
ca.freeze_panes = "B7"

# ---------------------------------------------------------------- COSTOS (uso interno)
encabezado(co, "COSTOS Y MARGEN POR PRENDA (USO INTERNO, NO VA EN EL PDF)",
           "Celdas amarillas: código de inventario y costo unitario neto. Referencias: FEVOCHI y Los Leones 2027; los "
           "estimados se deben confirmar. Unidades según la planilla (sin el % de compra efectiva).")
cabecera(co, 5, 2, ["PRODUCTO", "LOTE DEL ANEXO 5", "CÓDIGO INVENTARIO", "COSTO UNITARIO NETO", "REFERENCIA DEL COSTO",
                    "PRECIO NETO OFERTADO (PROMEDIO)", "MARGEN %", "PRECIO SUGERIDO (MARGEN OBJETIVO)", "UNIDADES 2027",
                    "UNIDADES 2028", "UNIDADES 2029", "COSTO 2027", "COSTO 2028", "COSTO 2029", "VENTA NETA 36 MESES",
                    "COSTO 36 MESES", "MARGEN 36 MESES", "MARGEN % 36 MESES"], alto=48)
r = CO0
for k in ORDEN_PRODUCTOS:
    nom, lote, costo, ref, _o = PRODUCTOS[k]
    celda(co, f"B{r}", nom, alinear=izq)
    celda(co, f"C{r}", lote, f_nota, alinear=izq)
    entrada(co, f"D{r}", None)
    entrada(co, f"E{r}", costo, PESOS)
    entrada(co, f"F{r}", ref, alinear=izq)
    celda(co, f"G{r}", f"=IF(J{r}+K{r}+L{r}=0,IFERROR(AVERAGEIF({PRR('E')},B{r},{PRR('G')}),0),P{r}/(J{r}+K{r}+L{r}))",
          formato=PESOS)
    celda(co, f"H{r}", f'=IF(G{r}=0,"",(G{r}-E{r})/G{r})', formato=PCT)
    celda(co, f"I{r}", f"=IF(N(E{r})=0,0,ROUND(E{r}/(1-{CONF['margen_obj']})/1000,0)*1000-100)", formato=PESOS)
    for col, cq in zip("JKL", "FGH"):
        celda(co, f"{col}{r}", f"=SUMIF({RQR('D')},B{r},{RQR(cq)})", formato=NUM)
    for col, cu in zip("MNO", "JKL"):
        celda(co, f"{col}{r}", f"={cu}{r}*N(E{r})", formato=PESOS)
    celda(co, f"P{r}", f"=SUMIF({RQR('D')},B{r},{RQR('N')})", formato=PESOS)
    celda(co, f"Q{r}", f"=M{r}+N{r}+O{r}", formato=PESOS)
    celda(co, f"R{r}", f"=P{r}-Q{r}", formato=PESOS)
    celda(co, f"S{r}", f'=IF(P{r}=0,"",R{r}/P{r})', formato=PCT)
    r += 1
CO1 = r - 1
CO_TOT = r
fila_total(co, r, "TOTAL", "JKLMNOPQR", CO0, CO1, col_fin="S", formatos={c: NUM for c in "JKL"}, fuente=f_gran,
           relleno=r_gran)
celda(co, f"S{r}", f'=IF(P{r}=0,"",R{r}/P{r})', f_gran, PCT, r_gran)
co.conditional_formatting.add(f"H{CO0}:H{CO1}", CellIsRule(operator="lessThan", formula=["0.25"], fill=r_rojo))
celda(co, f"B{r + 2}", "Margen % en rojo: menos de 25%. El precio sugerido aplica el margen objetivo de la hoja "
                       "CONFIGURACIÓN al costo y termina en 900. Los costos no incluyen nombre y número ni embalaje por "
                       "deportista: van en otros costos de la SIMULACIÓN NEGOCIO.", f_nota, alinear=nota, borde=False)
anchos(co, "BCDEFGHIJKLMNOPQRS", (40, 30, 12, 12, 18, 12, 9, 14, 10, 10, 10, 13, 13, 13, 15, 15, 15, 10))
co.freeze_panes = "C6"

# ---------------------------------------------------------------- RESUMEN
encabezado(rs, "PROPUESTA ECONÓMICA: SUMINISTRO DE INDUMENTARIA DEPORTIVA UC 2027-2029",
           "Playmaker SpA para la Dirección de Deportes de la Pontificia Universidad Católica de Chile. Contrato marco de "
           "36 meses. Pesos chilenos; 2028 y 2029 a precios 2027, reajustables por IPC desde el mes 13.")
celda(rs, "B5", "VALOR DEL REQUERIMIENTO POR AÑO", f_sec, alinear=nota, borde=False)
cabecera(rs, 6, 2, ["CONCEPTO", *ANIOS, "TOTAL 36 MESES"], alto=30)
r = 7
RS_FILAS = {}
FILAS_RS = [("prendas", "Prendas (kits separados en sus prendas)", NUM),
            ("neto", "Valor neto", PESOS),
            ("neto_c", "Prendas de la canasta del Anexo 5 (con el descuento fijo incluido)", PESOS),
            ("neto_f", "Prendas fuera de la canasta", PESOS),
            ("iva", "IVA", PESOS),
            ("total", "TOTAL CON IVA", PESOS),
            ("op1_desc", "Opción 1, compra directa de la temporada: descuento en las prendas fuera de la canasta", PESOS),
            ("op1_neto", "Opción 1: valor neto con descuentos", PESOS),
            ("op1", "Opción 1: total con descuentos e IVA", PESOS),
            ("op2", "Opción 2, compras en varias órdenes: royalty a favor de la UC sobre las prendas fuera de la canasta",
             PESOS)]
for clave_r, _t, _f in FILAS_RS:
    RS_FILAS[clave_r] = r
    r += 1
for clave_r, txt, fmt in FILAS_RS:
    r = RS_FILAS[clave_r]
    F = RS_FILAS
    gran = clave_r == "total"
    sub = clave_r in ("neto", "op1")
    fuente = f_gran if gran else (f_tot if sub else (f_nota if clave_r in ("neto_c", "neto_f") else f_norm))
    relleno = r_gran if gran else (r_sub if sub else None)
    celda(rs, f"B{r}", ("     " if clave_r in ("neto_c", "neto_f") else "") + txt, fuente, relleno=relleno, alinear=izq)
    for col, cq, cv in zip("CDE", "FGH", "KLM"):
        v = {
            "prendas": f"={q(HOJA_RQ)}!{cq}{RQ_TOT}",
            "neto": f"={q(HOJA_RQ)}!{cv}{RQ_TOT}",
            "neto_c": f"={col}{F['neto']}-{col}{F['neto_f']}",
            "neto_f": f'=SUMIF({RQR("E")},"{FUERA}",{RQR(cv)})',
            "iva": f"=ROUND({col}{F['neto']}*{CONF['iva']},0)",
            "total": f"={col}{F['neto']}+{col}{F['iva']}",
            "op1_desc": f"=-ROUND({col}{F['neto_f']}*{CONF['desc']},0)",
            "op1_neto": f"={col}{F['neto']}+{col}{F['op1_desc']}",
            "op1": f"=ROUND({col}{F['op1_neto']}*(1+{CONF['iva']}),0)",
            "op2": f"=ROUND({col}{F['neto_f']}*{CONF['royalty']},0)",
        }[clave_r]
        celda(rs, f"{col}{r}", v, fuente, fmt, relleno)
    celda(rs, f"F{r}", f"=SUM(C{r}:E{r})", fuente if relleno else f_tot, fmt, relleno)
r = RS_FILAS["op2"] + 2
celda(rs, f"B{r}", "VALOR NETO POR LOTE DEL ANEXO 5 (CANASTA CON SU 5% INCLUIDO)", f_sec, alinear=nota, borde=False)
r += 1
cabecera(rs, r, 2, ["LOTE", "PRENDAS 2027", "PRENDAS 2028", "PRENDAS 2029", "VALOR NETO 2027", "VALOR NETO 2028",
                    "VALOR NETO 2029", "VALOR NETO 36 MESES"], alto=30)
r += 1
L0 = r
for lote in GRUPOS:
    celda(rs, f"B{r}", lote, f_nota if lote == FUERA else f_norm, alinear=izq)
    for col, cq in zip("CDE", "FGH"):
        celda(rs, f"{col}{r}", f"=SUMIF({RQR('E')},$B{r},{RQR(cq)})", formato=NUM)
    for col, cv in zip("FGH", "KLM"):
        celda(rs, f"{col}{r}", f"=SUMIF({RQR('E')},$B{r},{RQR(cv)})", formato=PESOS)
    celda(rs, f"I{r}", f"=F{r}+G{r}+H{r}", formato=PESOS)
    r += 1
celda(rs, f"B{r}", "Sin producto asignado", f_nota, alinear=izq)
for col, cq in zip("CDE", "FGH"):
    celda(rs, f"{col}{r}", f'=SUMIF({RQR("D")},"",{RQR(cq)})', formato=NUM)
for col in "FGHI":
    celda(rs, f"{col}{r}", 0, formato=PESOS)
r += 1
fila_total(rs, r, "TOTAL", "CDEFGHI", L0, r - 1, col_fin="I", formatos={c: NUM for c in "CDE"})
r += 2
celda(rs, f"B{r}", "COMPROMISOS DE LA OFERTA", f_sec, alinear=nota, borde=False)
r += 1
COMPROMISOS = [
    ("Descuento fijo en las prendas de la canasta del Anexo 5 (incondicional, incluido en sus precios, en cualquier "
     "orden de compra; no suman royalty)", f"={CONF['desc_incond']}", "0.0%"),
    ("Opción 1, compra directa: descuento en las prendas fuera de la canasta por comprar el pedido de la temporada en "
     "una sola orden de compra", f"={CONF['desc']}", "0.0%"),
    ("Plazo de entrega inicial comprometido (canasta 2027, desde la orden de compra con diseños aprobados)", f"={CONF['plazo_ini']}",
     DIAS),
    ("Porcentaje de stock en reserva local acreditado", f"={CONF['stock']}", "0%"),
    ("Plazo de reposición garantizado", f"={CONF['plazo_rep']}", DIAS),
    ("Precio único: igual para cualquier volumen y tamaño de orden, sin recargo por bajo volumen", "Sí", None),
    ("Pago de cada orden de compra, desde su facturación (la factura se emite contra la orden de compra)",
     "30 días corridos", None),
    ("Reposición de prendas rechazadas", 3, DIAS),
    ("Garantía técnica por prenda (desde la recepción conforme)", "12 meses", None),
    ("Vigencia de la oferta (desde el cierre de recepción)", "90 días corridos", None),
    ("Opción 2, compras durante el año en varias órdenes: royalty acumulable a favor de la UC sobre las prendas fuera "
     "de la canasta, canjeable en cualquier momento desde 30 días después de la última orden de compra (no se suma a la "
     "opción 1)", f"={CONF['royalty']}", "0.0%"),
]
for txt, v, fmt in COMPROMISOS + [
    ("Incentivos a deportistas: prendas garantizadas al año (% del costo anual de la canasta)",
     f"={CONF['incentivo']}", "0.0%"),
    ("Precios fijos los primeros 12 meses; luego reajuste anual por IPC", "Sí", None),
    ("Entrega en Campus San Joaquín, embalada por disciplina, categoría, talla, número y nombre", "Incluida", None),
]:
    celda(rs, f"B{r}", txt, alinear=izq)
    for col in "CDE":
        celda(rs, f"{col}{r}", None)
    rs.merge_cells(f"B{r}:E{r}")
    celda(rs, f"F{r}", v, f_tot, fmt)
    r += 1
r += 1
celda(rs, f"B{r}", "OFERENTE", f_sec, alinear=nota, borde=False)
r += 1
for txt, v in [("Razón social y RUT", "Playmaker SpA, RUT 78.333.711-8"), ("Dirección", "Chiloé 1240, Santiago"),
               ("Contacto", "Sean Duarte, Gerente General. +56 9 3928 3323. sduarte@playmaker.cl. www.playmaker.cl"),
               ("Fabricación", "Marca propia Playmaker, diseño y confección con supervisión en Chile")]:
    celda(rs, f"B{r}", txt, f_tot, alinear=izq)
    celda(rs, f"C{r}", v, alinear=izq)
    for col in "DEF":
        celda(rs, f"{col}{r}", None)
    rs.merge_cells(f"C{r}:F{r}")
    r += 1
r += 1
celda(rs, f"B{r}", "VALOR NETO POR DISCIPLINA (CANASTA CON SU 5% INCLUIDO)", f_sec, alinear=nota, borde=False)
r += 1
cabecera(rs, r, 2, ["DISCIPLINA", "PRENDAS 2027", "PRENDAS 2028", "PRENDAS 2029", "VALOR NETO 2027", "VALOR NETO 2028",
                    "VALOR NETO 2029", "VALOR NETO 36 MESES"], alto=30)
r += 1
D0 = r
for disciplina in dict.fromkeys(d for d, *_ in REQ):
    celda(rs, f"B{r}", disciplina, alinear=izq)
    for col, cq in zip("CDE", "FGH"):
        celda(rs, f"{col}{r}", f"=SUMIF({RQR('B')},$B{r},{RQR(cq)})", formato=NUM)
    for col, cv in zip("FGH", "KLM"):
        celda(rs, f"{col}{r}", f"=SUMIF({RQR('B')},$B{r},{RQR(cv)})", formato=PESOS)
    celda(rs, f"I{r}", f"=F{r}+G{r}+H{r}", formato=PESOS)
    r += 1
fila_total(rs, r, "TOTAL", "CDEFGHI", D0, r - 1, col_fin="I", formatos={c: NUM for c in "CDE"})
anchos(rs, "BCDEFGHI", (58, 16, 16, 16, 16, 15, 15, 16))
rs.print_area = f"A1:I{r + 1}"
rs.freeze_panes = "B5"

celda(rs, "K2", "GENERAR PDF PARA LA UC", Font(name="Calibri", size=11, bold=True, color="FFFFFF", underline="single"),
      relleno=r_gran)
for col in "KLM":
    for fila in (2, 3):
        rs[f"{col}{fila}"].fill = r_gran
rs.merge_cells("K2:M3")
rs["K2"].hyperlink = Hyperlink(ref="K2", location="RESUMEN!K2",
                               tooltip="Generar PDF para la UC (todas las hojas menos las de uso interno)")
celda(rs, "K4", "Exporta todas las hojas menos CONFIGURACIÓN, EVALUACIÓN, SIMULACIÓN NEGOCIO y COSTOS (uso interno) a "
                "un PDF en la misma carpeta.", f_nota, alinear=Alignment(vertical="top", wrap_text=True), borde=False)
rs.merge_cells("K4:M6")
celda(rs, "K7", "Requiere habilitar macros. Si no funciona: Archivo, Exportar, PDF, con las hojas RESUMEN, CANASTA "
                "ANEXO 5, PRECIOS y REQUERIMIENTO 2027-2029 seleccionadas.", f_nota,
      alinear=Alignment(vertical="top", wrap_text=True), borde=False)
rs.merge_cells("K7:M10")
for col in "KLM":
    rs.column_dimensions[col].width = 14

# ---------------------------------------------------------------- EVALUACIÓN (uso interno)
encabezado(ev, "SIMULADOR DEL PUNTAJE DE LA LICITACIÓN (USO INTERNO, NO VA EN EL PDF)",
           "Matriz de la sección 8 de las bases, contra un competidor supuesto. Nuestros valores salen de CANASTA ANEXO 5 "
           "y CONFIGURACIÓN; los del competidor y las notas de calidad y diseño son supuestos (celdas amarillas).")
cabecera(ev, 5, 2, ["CRITERIO", "PESO", "PLAYMAKER", "COMPETIDOR", "NOTA PLAYMAKER", "NOTA COMPETIDOR",
                    "PUNTAJE PLAYMAKER", "PUNTAJE COMPETIDOR", "REGLA DE LAS BASES"], alto=34)
P_NUESTRO = f"{q(HOJA_CA)}!$E${CA_NETO}"
EV = {}
r = 6
celda(ev, "B4", "Precio del competidor frente al nuestro (negativo: más barato)", f_tot, alinear=izq)
entrada(ev, "E4", -0.10, "0%")
ev.merge_cells("B4:D4")
for clave_e, txt, peso, nuestro, comp, fmt, regla in [
    ("precio", "Precio de la canasta (neto con descuento incondicional)", 0.30, f"={P_NUESTRO}", f"=ROUND(D6*(1+$E$4),0)", PESOS,
     "100 por la canasta más baja dividida por la ofertada"),
    ("calidad", "Calidad técnica de muestras", 0.25, 100, 100, NUM,
     "100 supera estándares, 70 cumple mínimos, 0 incumple. Mínimo 70 para ser elegible"),
    ("stock", "Capacidad de stock y reposición", 0.15, None, 100, NUM,
     "100: reserva 15% o más y reposición 10 días o menos; 70: 5% y 15 días; 40: sin reserva y 20 días"),
    ("diseno", "Diseño e identidad UC", 0.10, 100, 100, NUM, "100 cumple, 50 ajustes menores, 0 incumple"),
    ("plazo", "Plazo de entrega inicial (días hábiles)", 0.10, f"={CONF['plazo_ini']}", 30, NUM,
     "100 por el plazo más breve dividido por el ofertado"),
    ("incentivo", "Incentivos a deportistas (% del costo anual de la canasta)", 0.05, f"={CONF['incentivo']}", 0.01,
     "0.0%", "100 con 1% o más, 50 con menos, 0 si no ofrece"),
]:
    EV[clave_e] = r
    celda(ev, f"B{r}", txt, alinear=izq)
    celda(ev, f"C{r}", peso, formato="0%")
    if clave_e == "stock":
        celda(ev, f"D{r}", f'=TEXT({CONF["stock"]},"0%")&" y "&{CONF["plazo_rep"]}&" días"')
    elif isinstance(nuestro, str):
        celda(ev, f"D{r}", nuestro, formato=fmt)
    else:
        entrada(ev, f"D{r}", nuestro, fmt)
    if clave_e == "precio":
        celda(ev, f"E{r}", comp, formato=fmt)
    else:
        entrada(ev, f"E{r}", comp, fmt)
    if clave_e in ("precio", "plazo"):
        celda(ev, f"F{r}", f"=IF(D{r}<=0,0,100*MIN(D{r},E{r})/D{r})", formato="0.0")
        celda(ev, f"G{r}", f"=IF(E{r}<=0,0,100*MIN(D{r},E{r})/E{r})", formato="0.0")
    elif clave_e == "stock":
        st, rp = CONF["stock"], CONF["plazo_rep"]
        celda(ev, f"F{r}", f"=IF(AND({st}>=0.15,{rp}<=10),100,IF(AND({st}>=0.05,{rp}<=15),70,IF({rp}<=20,40,0)))",
              formato="0.0")
        celda(ev, f"G{r}", f"=E{r}", formato="0.0")
    elif clave_e == "incentivo":
        celda(ev, f"F{r}", f"=IF(D{r}>=0.01,100,IF(D{r}>0,50,0))", formato="0.0")
        celda(ev, f"G{r}", f"=IF(E{r}>=0.01,100,IF(E{r}>0,50,0))", formato="0.0")
    else:
        celda(ev, f"F{r}", f"=D{r}", formato="0.0")
        celda(ev, f"G{r}", f"=E{r}", formato="0.0")
    celda(ev, f"H{r}", f"=C{r}*F{r}", formato="0.0")
    celda(ev, f"I{r}", f"=C{r}*G{r}", formato="0.0")
    celda(ev, f"J{r}", regla, f_nota, alinear=izq)
    r += 1
EV_TOT = r
celda(ev, f"B{r}", "PUNTAJE FINAL", f_gran, relleno=r_gran, alinear=izq)
celda(ev, f"C{r}", f"=SUM(C6:C{r - 1})", f_gran, "0%", r_gran)
for col in "DEFG":
    celda(ev, f"{col}{r}", None, relleno=r_gran)
celda(ev, f"H{r}", f"=SUM(H6:H{r - 1})", f_gran, "0.0", r_gran)
celda(ev, f"I{r}", f"=SUM(I6:I{r - 1})", f_gran, "0.0", r_gran)
celda(ev, f"J{r}", None, relleno=r_gran)
r += 2
fp, fc = EV["precio"], EV["calidad"]
otros_h = f"(H{EV_TOT}-H{fp})"
otros_i = f"(I{EV_TOT}-I{fp})"
dif = f"({otros_h}-{otros_i})"
EV_RES = r
for txt, v, fmt in [
    ("Resultado", f'=IF(F{fc}<70,"NO ELEGIBLE: CALIDAD BAJO 70",IF(H{EV_TOT}>I{EV_TOT},"GANA PLAYMAKER",'
                  f'IF(H{EV_TOT}<I{EV_TOT},"GANA EL COMPETIDOR","EMPATE: DECIDE CALIDAD, LUEGO STOCK")))', None),
    ("Diferencia de puntaje (Playmaker menos competidor)", f"=H{EV_TOT}-I{EV_TOT}", "0.0"),
    ("Ventaja en los criterios distintos del precio (puntos ponderados)", f"={dif}", "0.0"),
    ("Canasta neta máxima de Playmaker para empatar", f'=IF({dif}>=30,"Sin límite de precio",'
                                                      f'IF({dif}>=0,E{fp}/(1-{dif}/30),E{fp}*(1+{dif}/30)))', PESOS),
    ("Diferencia con nuestra canasta actual (positivo: margen para subir)",
     f'=IFERROR(D{r + 3}-D{fp},"")', PESOS),
]:
    celda(ev, f"B{r}", txt, f_tot, alinear=izq)
    celda(ev, f"C{r}", None)
    ev.merge_cells(f"B{r}:C{r}")
    celda(ev, f"D{r}", v, f_tot, fmt)
    celda(ev, f"E{r}", None)
    ev.merge_cells(f"D{r}:E{r}")
    r += 1
ev.conditional_formatting.add(f"D{EV_RES}", FormulaRule(formula=[f'LEFT($D${EV_RES},4)="GANA"'], fill=r_verde))
ev.conditional_formatting.add(f"D{EV_RES}", FormulaRule(formula=[f'$H${EV_TOT}<$I${EV_TOT}'], fill=r_rojo))
celda(ev, f"B{r + 1}", "El precio pesa 30%: cada 1% de diferencia de canasta vale unos 0,3 puntos. Solo cuentan el precio "
                       "neto y el descuento incondicional; canje y patrocinio no suman (sección 9).", f_nota,
      alinear=nota, borde=False)
celda(ev, f"B{r + 2}", "Los seis pesos de las bases suman 95%, no 100%: el puntaje máximo es 95.", f_nota, alinear=nota, borde=False)
anchos(ev, "BCDEFGHIJ", (52, 8, 16, 16, 12, 12, 12, 12, 70))

# ---------------------------------------------------------------- SIMULACIÓN NEGOCIO (uso interno)
encabezado(sn, "SIMULACIÓN DEL NEGOCIO 2027-2029 (USO INTERNO, NO VA EN EL PDF)",
           "Todo neto, sin IVA. Se actualiza con las demás hojas; los supuestos se cambian en CONFIGURACIÓN. Las multas no "
           "se consideran.")
cabecera(sn, 5, 2, ["CONCEPTO", *ANIOS, "TOTAL 36 MESES"], alto=30)
C = CONF
S = {}
r = 6
ANIO_IDX = {"C": 0, "D": 1, "E": 2}
filas_sim = [
    ("unid", "Prendas compradas (planilla por % de compra efectiva)", NUM),
    ("venta27", "Venta neta a precios 2027", PESOS),
    ("venta27_f", "De ella, prendas fuera de la canasta", PESOS),
    ("ipc", "Factor de reajuste IPC", "0.000"),
    ("venta", "Venta neta reajustada (canasta con su descuento fijo incluido; en la opción 1, descuento fuera de la "
              "canasta)",
     PESOS),
    ("costo", "Costo de lo vendido (con alza de costos)", PESOS),
    ("mb", "MARGEN BRUTO", PESOS),
    ("mb_pct", "Margen bruto %", PCT),
    ("otros", "Otros costos (nombre y número, embalaje, flete)", PESOS),
    ("inc", "Incentivos a deportistas (a costo)", PESOS),
    ("pat", "Royalty acumulable a la UC (solo en la opción 2)", PESOS),
    ("gar", "Costo de la garantía de fiel cumplimiento", PESOS),
    ("stk", "Costo financiero del stock en reserva", PESOS),
    ("res", "RESULTADO DEL NEGOCIO", PESOS),
    ("res_pct", "Resultado % de la venta neta", PCT),
]
for clave_s, _t, _f in filas_sim:
    S[clave_s] = r
    r += 1
for clave_s, txt, fmt in filas_sim:
    f = S[clave_s]
    destacado = clave_s in ("mb", "res")
    fuente = f_gran if clave_s == "res" else (f_tot if destacado else f_norm)
    relleno = r_gran if clave_s == "res" else (r_sub if destacado else None)
    celda(sn, f"B{f}", txt, fuente, relleno=relleno, alinear=izq)
    for col, cq, cv, cc in zip("CDE", "FGH", "KLM", "MNO"):
        n = ANIO_IDX[col]
        ratio = f"IFERROR({col}{S['costo']}/({col}{S['venta27']}*{col}{S['ipc']}),0)"
        v = {
            "unid": f"=ROUND({q(HOJA_RQ)}!{cq}{RQ_TOT}*{C['compra']},0)",
            "venta27": f"={q(HOJA_RQ)}!{cv}{RQ_TOT}*{C['compra']}",
            "venta27_f": f'=SUMIF({RQR("E")},"{FUERA}",{RQR(cv)})*{C["compra"]}',
            "ipc": f"=(1+{C['ipc']})^{n}",
            "venta": f"=({col}{S['venta27']}-{col}{S['venta27_f']}*IF({C['modalidad']}=\"Royalty acumulable\",0,"
                     f"{C['desc']}))*{col}{S['ipc']}",
            "costo": f"={q(HOJA_CO)}!{cc}{CO_TOT}*{C['compra']}*(1+{C['infl']})^{n}",
            "mb": f"={col}{S['venta']}-{col}{S['costo']}",
            "mb_pct": f"=IF({col}{S['venta']}=0,0,{col}{S['mb']}/{col}{S['venta']})",
            "otros": f"=-{col}{S['venta']}*{C['otros']}",
            "inc": f"=-{col}{S['venta']}*{C['incentivo']}*{ratio}",
            "pat": f"=-{col}{S['venta27_f']}*{col}{S['ipc']}*IF({C['modalidad']}=\"Royalty acumulable\",{C['royalty']},0)",
            "gar": f"=-$C${S['venta']}*{C['garantia']}*{C['costo_gar']}*{1.25 if n == 2 else 1}",
            "stk": f"=-{col}{S['costo']}*{C['stock']}*{C['costo_stock']}",
            "res": f"={col}{S['mb']}+SUM({col}{S['otros']}:{col}{S['stk']})",
            "res_pct": f"=IF({col}{S['venta']}=0,0,{col}{S['res']}/{col}{S['venta']})",
        }[clave_s]
        celda(sn, f"{col}{f}", v, fuente, fmt, relleno)
    if clave_s in ("ipc",):
        celda(sn, f"F{f}", None, relleno=relleno)
    elif clave_s in ("mb_pct", "res_pct"):
        base = S["mb"] if clave_s == "mb_pct" else S["res"]
        celda(sn, f"F{f}", f"=IF(F{S['venta']}=0,0,F{base}/F{S['venta']})", fuente, fmt, relleno)
    else:
        celda(sn, f"F{f}", f"=SUM(C{f}:E{f})", fuente, fmt, relleno)
for col in "CDEF":
    sn.conditional_formatting.add(f"{col}{S['res']}", CellIsRule(operator="lessThan", formula=["0"], fill=r_rojo))
r = S["res_pct"] + 2
celda(sn, f"B{r}", "DATOS DEL CONTRATO", f_sec, alinear=nota, borde=False)
r += 1
for txt, v, fmt in [
    ("Garantía de fiel cumplimiento: monto (5% de la venta neta del primer año)",
     f"=ROUND(C{S['venta']}*{C['garantia']},0)", PESOS),
    ("Stock en reserva local: valor a costo (sobre el costo del primer año)", f"=C{S['costo']}*{C['stock']}", PESOS),
    ("Prendas del primer año a producir antes de la primera entrega (22 de marzo de 2027)", f"=C{S['unid']}", NUM),
    ("Multa máxima por atraso en una orden (10% de su valor neto)", f"=ROUND(C{S['venta']}*0.1,0)", PESOS),
]:
    celda(sn, f"B{r}", txt, alinear=izq)
    celda(sn, f"C{r}", v, f_tot, fmt)
    r += 1
celda(sn, f"B{r + 1}", "Los precios de las prendas de la canasta ya incluyen el descuento fijo y no suman royalty. Para las prendas "
                       "fuera de la canasta, según la opción elegida en CONFIGURACIÓN: con compra única llevan el "
                       "descuento y no hay royalty; con royalty acumulable van sin descuento y el royalty se canjea "
                       "cuando la UC lo pide, desde 30 días después de la última orden de compra (aquí se carga en el "
                       "año de la venta). Incentivos a costo, con la relación costo/venta del año. La garantía cubre 36 meses más 90 días: el tercer año carga 15 "
                       "meses.", f_nota, alinear=nota, borde=False)
anchos(sn, "BCDEF", (70, 18, 18, 18, 18))

# ---------------------------------------------------------------- formato general y macros
for k, ws in enumerate(wb.worksheets, start=1):
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.codeName = f"Sheet{k}"
for ws in (cf, ev, sn, co):
    ws.sheet_properties.tabColor = "A6A6A6"
agregar_vba(wb, MACRO_PDF, EVENTO_VINCULO)
wb.save(SALIDA)
print(f"OK  {SALIDA.name}: {len(REQ)} líneas del requerimiento, {len(PRODUCTOS)} productos")
