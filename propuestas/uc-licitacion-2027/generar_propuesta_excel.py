"""Propuesta económica para la licitación privada de indumentaria deportiva de la UC (2027 a 2029), en Excel con macros.

Uso:
    python3 propuestas/uc-licitacion-2027/generar_propuesta_excel.py

Lee la planilla de la UC (Requerimiento_Reposicion_UC_2027-2029.xlsx: disciplina, prenda y cantidades inicial 2027,
reposición 2028 y reposición 2029) y crea Propuesta_Licitacion_UC_2027-2029.xlsm, con el formato de las propuestas de
Stade Français, Los Leones y Colo-Colo:
  - RESUMEN: prendas y valor por año (neto, descuento incondicional, IVA y total), por lote del Anexo 5 y por
    disciplina, con los compromisos de la oferta. Vínculo GENERAR PDF PARA LA UC (macro): exporta todas las hojas
    menos las de uso interno (LISTADO DE PRECIOS UC, CONFIGURACIÓN, EVALUACIÓN, SIMULACIÓN NEGOCIO y COSTOS).
  - CANASTA ANEXO 5: la tabla del Anexo 5 de las bases (seis lotes, cantidad referencial anual, precio unitario neto y
    subtotal; total neto, IVA y total), los compromisos de plazo y stock, canje y patrocinio e incentivos. Las prendas
    de la planilla que no calzan en ningún lote van aparte, para confirmarlas con la UC.
  - PRECIOS: precio neto por prenda (tallas XXS a XXL), tallas XXXL y XXXXL, reposición de bajo volumen y con IVA.
  - REQUERIMIENTO 2027-2029: la planilla de la UC línea por línea, con el producto Playmaker (lista desplegable), su
    lote, cantidades por año y valor neto. Los kits se separan en sus prendas (polera y short, polera y pantalón).
  - LISTADO DE PRECIOS UC (uso interno): las líneas de la planilla de la UC en su mismo orden, sin cantidades, con el
    producto, su precio y el código del montaje del catálogo UC 2027 que le corresponde, para revisar que no falte
    ninguna prenda y que cada montaje calce con su producto.
  - EVALUACIÓN (uso interno): simulador del puntaje de la sección 8 de las bases contra un competidor supuesto, con la
    canasta máxima para empatar.
  - CONFIGURACIÓN (uso interno): todos los porcentajes y compromisos de la oferta en un solo lugar.
  - SIMULACIÓN NEGOCIO y COSTOS (uso interno): costo y margen por prenda y resultado por año, con IPC, garantía de fiel
    cumplimiento, stock en reserva, incentivos y patrocinio.
Los precios y costos por defecto son referencias (FEVOCHI y Los Leones 2027, o estimados por confirmar). Si la
planilla ya existe, se conservan los valores de las celdas editables (amarillas).
"""

import importlib.util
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
# clave: (nombre, lote, precio neto de referencia, costo unitario neto de referencia, referencia del costo, nota)
PRODUCTOS = {
    "buzo": ("Buzo institucional (chaqueta y pantalón)", LOTES[0], 36900, 22000, FEV, None),
    "cam_juego": ("Camiseta de juego sublimada", LOTES[1], 19900, 12372, FEV,
                  "Fútbol, futsal, hockey, vóleibol y cross country"),
    "cam_rugby": ("Camiseta de juego rugby", LOTES[1], 23900, 14653, LEO, "Tela de rugby de mayor gramaje"),
    "cam_basquet": ("Camiseta de juego básquetbol", LOTES[1], 17900, 11000, EST, "Sin mangas, del kit de básquetbol"),
    "cam_atletismo": ("Camiseta de competencia atletismo", LOTES[1], 15900, 9500, EST, "Atletismo y cross country"),
    "cam_tenis": ("Polera de competencia tenis y tenis de mesa", LOTES[1], 17900, 11000, EST, None),
    "cam_playa": ("Camiseta de juego vóleibol playa", LOTES[1], 21900, 14382, FEV, None),
    "short_juego": ("Short de juego", LOTES[2], 12900, 8811, FEV, None),
    "short_rugby": ("Short de juego rugby", LOTES[2], 17900, 11600, LEO, None),
    "short_basquet": ("Short de juego básquetbol", LOTES[2], 15900, 10000, EST, "Del kit de básquetbol"),
    "short_tenis": ("Short de juego tenis con bolsillos", LOTES[2], 14900, 9800, EST, None),
    "short_playa": ("Short de juego vóleibol playa", LOTES[2], 16900, 11605, FEV, None),
    "pol_entr": ("Polera de entrenamiento", LOTES[3], 13900, 9089, FEV, None),
    "peto": ("Peto de entrenamiento", LOTES[4], 6900, 3800, EST, "Está en la canasta, no en la planilla de la UC"),
    "cam_balonmano": ("Camiseta de juego balonmano reforzada", LOTES[5], 21900, 13500, EST,
                      "Prenda especial de las bases: camiseta reforzada"),
    "cam_libero": ("Camiseta de líbero vóleibol", LOTES[5], 19900, 12372, FEV,
                   "Prenda especial de las bases; la planilla no la incluye"),
    "pol_arquero": ("Polera de arquero manga larga", LOTES[5], 21900, 14000, EST, "De los kits de arquero"),
    "pant_arquero": ("Pantalón largo de arquero", LOTES[5], 19900, 13000, EST, "De los kits de arquero"),
    "calza": ("Calza de competencia", LOTES[5], 21900, 15322, FEV, None),
    "calzon_playa": ("Calzón de juego vóleibol playa", LOTES[5], 15900, 11000, EST, None),
    "falda_calza": ("Falda de juego con calza interior", LOTES[5], 19900, 13000, EST, None),
    "falda": ("Falda de juego", LOTES[5], 15900, 10500, EST, None),
    "pol_algodon": ("Polera de algodón escalada", LOTES[5], 11900, 7500, EST, None),
    "pol_pres": ("Polera de presentación piqué", FUERA, 17900, 12195, FEV, "La prenda más pedida de la planilla"),
    "medias": ("Medias de juego", FUERA, 7900, 5000, LEO, None),
    "calcetas": ("Calcetas cortas de juego", FUERA, 4900, 3000, EST, None),
    "parka": ("Parka de presentación", FUERA, 54900, 35000, LEO, None),
    "poleron": ("Polerón canguro", FUERA, 24900, 15000, LEO, None),
    "bolso": ("Bolso deportivo", FUERA, 17900, 11000, EST, "Accesorio: las bases lo excluyen salvo el Anexo 6"),
    "mochila": ("Mochila", FUERA, 15900, 9500, EST, "Accesorio: las bases lo excluyen salvo el Anexo 6"),
}
ORDEN_PRODUCTOS = sorted(PRODUCTOS, key=lambda k: GRUPOS.index(PRODUCTOS[k][1]))

HOJA_RS, HOJA_CA, HOJA_PR, HOJA_RQ = "RESUMEN", "CANASTA ANEXO 5", "PRECIOS", "REQUERIMIENTO 2027-2029"
HOJA_EV, HOJA_CONF, HOJA_SIM, HOJA_CO = "EVALUACIÓN", "CONFIGURACIÓN", "SIMULACIÓN NEGOCIO", "COSTOS"
HOJA_LS = "LISTADO DE PRECIOS UC"
CATALOGO = DIR.parent / "uc-2027"  # catálogo UC 2027: fichas (FICHAS) y montajes con logos
MONTAJES = CATALOGO / "img" / "con_logos"

MACRO_PDF = f"""' Genera el PDF de la propuesta para la UC: todas las hojas visibles menos las internas (COSTOS,
' SIMULACION NEGOCIO, CONFIGURACION, EVALUACION y LISTADO DE PRECIOS UC).
Sub GenerarPDFUC()
    Dim hojas() As Variant, n As Integer, ws As Worksheet, ruta As String, activa As Worksheet
    Set activa = ActiveSheet
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name <> "COSTOS" And InStr(1, ws.Name, "NEGOCIO", vbTextCompare) = 0 And _
           InStr(1, ws.Name, "CONFIGURACI", vbTextCompare) = 0 And _
           InStr(1, ws.Name, "EVALUACI", vbTextCompare) = 0 And _
           InStr(1, ws.Name, "LISTADO", vbTextCompare) = 0 And ws.Visible = xlSheetVisible Then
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
            filas.append((disciplina, limpiar(prenda) if prenda else "(sin descripción)", clave, comp, cant,
                          ". ".join(obs) or None))
    return filas


REQ = leer_requerimiento()

# ---------------------------------------------------------------- libro y hojas
wb = openpyxl.Workbook()
rs = wb.active
rs.title = HOJA_RS
ca = wb.create_sheet(HOJA_CA)
pr = wb.create_sheet(HOJA_PR)
ls = wb.create_sheet(HOJA_LS)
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
    ("desc", "Descuento incondicional ofrecido sobre la canasta", 0.0, "0.0%",
     "Cuenta para el ranking (sección 9). CANASTA ANEXO 5, RESUMEN y EVALUACIÓN"),
    ("plazo_ini", "Plazo de entrega inicial comprometido", 45, DIAS,
     "Puntaje = 100 por el plazo más breve dividido por el ofertado (10%). Multa 0,5% diario por atraso"),
    ("stock", "Stock en reserva local acreditado (% de las cantidades anuales)", 0.15, "0%",
     "100 puntos con 15% o más y reposición en 10 días o menos (15%)"),
    ("plazo_rep", "Plazo de reposición garantizado", 10, DIAS, "Ver la fila anterior"),
    ("incentivo", "Incentivos a deportistas (% del costo anual de la canasta, en prendas garantizadas)", 0.01, "0.0%",
     "100 puntos con 1% o más; 50 si es menos; 0 si no hay (5%)"),
    ("patrocinio", "Prendas aportadas a título de patrocinio al año (valor neto, opcional)", 0, PESOS,
     "Sección 9: va aparte y no suma puntaje"),
    ("PRECIOS POR TALLA Y REPOSICIÓN", None, None, None, None),
    ("rec_talla", "Recargo tallas XXXL y XXXXL sobre el precio XXS a XXL", 0.10, "0%",
     "Las bases piden precios por categoría y talla. PRECIOS"),
    ("rec_bv", "Recargo de reposición de bajo volumen", 0.15, "0%", "Las bases piden tarifas de reposición de "
                                                                     "bajo volumen. PRECIOS"),
    ("umbral_bv", "Bajo volumen: órdenes de menos de (unidades por prenda)", 10, NUM, "PRECIOS"),
    ("CONTRATO", None, None, None, None),
    ("garantia", "Garantía de fiel cumplimiento (% del valor neto del primer año)", 0.05, "0%",
     "Sección 11: boleta o póliza a primer requerimiento por 36 meses más 90 días"),
    ("costo_gar", "Costo anual de la boleta o póliza (% del monto garantizado)", 0.02, "0.0%", "SIMULACIÓN NEGOCIO"),
    ("ipc", "IPC anual supuesto (reajuste desde el mes 13)", 0.03, "0.0%",
     "Sección 14: precios fijos 12 meses y luego reajuste por IPC. SIMULACIÓN NEGOCIO"),
    ("SIMULACIÓN DEL NEGOCIO", None, None, None, None),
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
        entrada(cf, f"C{r}", v, fmt)
        celda(cf, f"D{r}", uso, f_nota, alinear=izq)
        CONF[clave_c] = f"{q(HOJA_CONF)}!$C${r}"
    r += 1
anchos(cf, "BCD", (70, 18, 80))

# ---------------------------------------------------------------- PRECIOS
encabezado(pr, "PRECIOS UNITARIOS NETOS POR PRENDA",
           "Pesos chilenos, sin IVA. Incluyen personalización (escudo y logos UC, nombre y número), embalaje por "
           "disciplina, categoría y talla, flete y seguro hasta Campus San Joaquín. Precios fijos los primeros 12 meses "
           "y luego reajuste anual por IPC.")
celda(pr, "B4", "Recargo tallas XXXL y XXXXL", f_tot, alinear=izq)
celda(pr, "C4", f"={CONF['rec_talla']}", formato="0%")
celda(pr, "B5", "Recargo reposición de bajo volumen", f_tot, alinear=izq)
celda(pr, "C5", f"={CONF['rec_bv']}", formato="0%")
celda(pr, "B6", "Bajo volumen: órdenes de menos de (unidades por prenda)", f_tot, alinear=izq)
celda(pr, "C6", f"={CONF['umbral_bv']}", formato=NUM)
celda(pr, "B7", "IVA", f_tot, alinear=izq)
celda(pr, "C7", f"={CONF['iva']}", formato="0%")
cabecera(pr, 8, 2, ["PRODUCTO", "LOTE DEL ANEXO 5", "PRECIO NETO TALLAS XXS A XXL", "PRECIO NETO TALLAS XXXL Y XXXXL",
                    "PRECIO NETO REPOSICIÓN DE BAJO VOLUMEN", "PRECIO CON IVA TALLAS XXS A XXL", "UNIDADES 2027 A 2029",
                    "OBSERVACIONES"], alto=48)
PR0 = 9
FILA_PR = {}
r = PR0
for k in ORDEN_PRODUCTOS:
    nom, lote, precio, _c, _ref, obs = PRODUCTOS[k]
    FILA_PR[k] = r
    celda(pr, f"B{r}", nom, alinear=izq)
    celda(pr, f"C{r}", lote, f_nota if lote == FUERA else f_norm, alinear=izq)
    entrada(pr, f"D{r}", precio, PESOS)
    celda(pr, f"E{r}", f"=ROUND(D{r}*(1+$C$4)/100,0)*100", formato=PESOS)
    celda(pr, f"F{r}", f"=ROUND(D{r}*(1+$C$5)/100,0)*100", formato=PESOS)
    celda(pr, f"G{r}", f"=ROUND(D{r}*(1+$C$7),0)", formato=PESOS)
    entrada(pr, f"I{r}", obs, alinear=izq)
    r += 1
PR1 = r - 1
LISTA_PRODUCTOS = f"{q(HOJA_PR)}!$B${PR0}:$B${PR1}"
TABLA_PR = f"{q(HOJA_PR)}!$B${PR0}:$D${PR1}"
celda(pr, f"B{r + 1}", "Las prendas fuera de la canasta del Anexo 5 son las que pide la planilla de reposición de la UC "
                       "y no calzan en ninguno de sus seis lotes: su lote queda por confirmar con la UC.",
      f_nota, alinear=nota, borde=False)
anchos(pr, "BCDEFGHI", (42, 36, 15, 15, 16, 15, 13, 50))
pr.freeze_panes = "C9"

# ---------------------------------------------------------------- REQUERIMIENTO 2027-2029
encabezado(rq, "REQUERIMIENTO 2027-2029 VALORIZADO",
           "La planilla de reposición de la UC línea por línea, con el producto Playmaker y su lote del Anexo 5. Los kits "
           "se separan en sus prendas. Valores netos a precios 2027: desde el mes 13 se reajustan por IPC.")
celda(rq, "B4", "Celdas amarillas editables: producto (lista desplegable) y cantidades. En rojo, líneas con cantidad y sin "
                "producto.", f_nota, alinear=nota, borde=False)
cabecera(rq, 6, 2, ["DISCIPLINA", "PRENDA EN LA PLANILLA DE LA UC", "PRODUCTO PLAYMAKER", "LOTE DEL ANEXO 5",
                    "INICIAL 2027", "REPOSICIÓN 2028", "REPOSICIÓN 2029", "TOTAL 36 MESES", "PRECIO NETO UNITARIO",
                    "VALOR NETO 2027", "VALOR NETO 2028", "VALOR NETO 2029", "VALOR NETO 36 MESES", "OBSERVACIONES"],
         alto=40)
RQ0 = 7
r = RQ0
for disciplina, prenda, clave, _comp, cant, obs in REQ:
    celda(rq, f"B{r}", disciplina, alinear=izq)
    celda(rq, f"C{r}", prenda, alinear=izq)
    entrada(rq, f"D{r}", PRODUCTOS[clave][0] if clave else None, alinear=izq)
    celda(rq, f"E{r}", f'=IF(D{r}="","",IFERROR(VLOOKUP(D{r},{q(HOJA_PR)}!$B${PR0}:$C${PR1},2,0),""))', alinear=izq)
    for col, v in zip("FGH", cant):
        entrada(rq, f"{col}{r}", v or None, NUM)
    celda(rq, f"I{r}", f"=N(F{r})+N(G{r})+N(H{r})", formato=NUM)
    celda(rq, f"J{r}", f'=IF(D{r}="",0,IFERROR(VLOOKUP(D{r},{TABLA_PR},3,0),0))', formato=PESOS)
    for col, cq in zip("KLM", "FGH"):
        celda(rq, f"{col}{r}", f"=N({cq}{r})*J{r}", formato=PESOS)
    celda(rq, f"N{r}", f"=K{r}+L{r}+M{r}", formato=PESOS)
    celda(rq, f"O{r}", obs, f_nota, alinear=izq)
    r += 1
RQ1 = r - 1
RQ_TOT = r
fila_total(rq, RQ_TOT, "TOTAL", "FGHIKLMN", RQ0, RQ1, col_fin="O", formatos={c: NUM for c in "FGHI"}, fuente=f_gran,
           relleno=r_gran)
validar_lista(rq, f"D{RQ0}:D{RQ1}", f"={LISTA_PRODUCTOS}")
rq.conditional_formatting.add(f"D{RQ0}:D{RQ1}", FormulaRule(formula=[f'AND($D{RQ0}="",$I{RQ0}>0)'], fill=r_rojo))
rq.auto_filter.ref = f"B6:O{RQ1}"
anchos(rq, "BCDEFGHIJKLMNO", (30, 40, 36, 30, 10, 11, 11, 10, 12, 14, 14, 14, 15, 44))
rq.freeze_panes = "D7"
RQR = lambda col: f"{q(HOJA_RQ)}!${col}${RQ0}:${col}${RQ1}"  # noqa: E731

# ---------------------------------------------------------------- LISTADO DE PRECIOS UC (uso interno)
# Supuesto de colores: local = versión azul y visita = versión blanca, como en balonmano.
def montaje_de(disciplina, prenda):
    """Montaje del catálogo UC 2027 para una línea de la planilla: ([(render, qué mirar)], observación).

    El primer render es el principal; los siguientes son opciones. Sin render: no hay montaje."""
    d, x = disciplina.lower(), prenda.lower()
    visita, mujer = "visita" in x, "mujeres" in d or re.search(r"\bM$", prenda) is not None
    sin_fem = "Montaje único, sin corte femenino" if mujer else None
    if not x or "sin descripci" in x:
        return [], None
    if "calceta" in x:
        return [], "Sin montaje de calcetas"
    if "parka" in x:
        return [], "Sin montaje: falta el diseño de la parka"
    if "bolso" in x or "mochila" in x:
        return [], "Sin montaje: accesorio sin diseño todavía"
    if "entrenamiento" in x:
        return [], "Sin montaje de polera de entrenamiento"
    if "buzo" in x:
        return [("20_buzo_presentacion", "chaqueta y pantalón")], None
    if "canguro" in x:
        return [("21_poleron_canguro", "polerón canguro")], None
    if "presentaci" in x:
        return [("22_polera_presentacion", "polera cuello polo")], sin_fem
    if "algod" in x:
        return [("23_polera_algodon", "polera de algodón")], sin_fem
    if "balonmano" in d:
        if "portero" in x:
            return [("27_balonmano_arquero", "polera manga larga y pantalón largo")], None
        r = "26_balonmano_visita" if visita else "25_balonmano_local"
        if "short" in x:
            return [(r, "short azul" if visita else "short blanco")], None
        return [(r, "camiseta blanca con franja azul" if visita else "camiseta azul")], None
    if "atletismo" in d or "cross" in d:
        if "calz" in x:
            return [], "Sin montaje de calza" + (": la planilla dice calza o calzón, confirmar" if "/" in x else "")
        if mujer:
            return [("08_atletismo_top", "top"), ("09_atletismo_musculosa_cuello_v", "musculosa, opción")], None
        return [("09_atletismo_musculosa_cuello_v", "musculosa cuello en V"),
                ("10_atletismo_musculosa_cuello_redondo", "musculosa cuello redondo")], "Dos opciones de cuello: elegir una"
    if "hockey" in d:
        r = "07_hockey_mujeres_blanco" if visita else "06_hockey_mujeres_azul"
        if "falda" in x:
            return [("06_hockey_mujeres_azul", "falda azul")], "El montaje dice falda con short interior; la planilla pide calza"
        if "media" in x:
            return [(r, "medias blancas" if visita else "medias azules")], None
        return [(r, "camiseta blanca con franja azul" if visita else "camiseta azul")], None
    if "rugby" in d:
        if "media" in x:
            return [], "Sin montaje: el montaje de rugby no muestra medias"
        if "short" in x:
            return [("12_rugby_azul", "short azul")], None
        r = "13_rugby_blanco" if visita else "12_rugby_azul"
        return [(r, "camiseta blanca, cuello polo" if visita else "camiseta azul, cuello polo")], sin_fem
    if "tenis de mesa" in d:
        if "falda" in x:
            return [("11_tenis_mesa", "falda azul")], None
        if "short" in x:
            return [("11_tenis_mesa", "short azul")], None
        return [("11_tenis_mesa", "polera de mujer" if mujer else "polera de hombre")], None
    if "tenis" in d:
        if mujer:
            return [("14_tenis_mujeres", "falda con calza interior" if "falda" in x else "polera sin mangas")], None
        if "short" in x:
            return [("15_tenis_hombres", "short azul")], "El montaje no muestra los bolsillos que pide la planilla"
        return [("15_tenis_hombres", "polera blanca con franja azul")], None
    if "playa" in d:
        if "short" in x:
            return [("19_voleibol_playa", "short de hombre")], None
        if "calz" in x:
            return [("19_voleibol_playa", "bikini deportivo")], None
        return [("19_voleibol_playa", "top" if mujer else "musculosa")], None
    if "vóleibol" in d:
        r = "16_voleibol_mujeres" if mujer else "24_voleibol_hombres"
        if "calza" in x:
            return [(r, "calza azul")], None
        if "short" in x:
            return [(r, "short azul" if visita else "short blanco")], None
        return [(r, "camiseta blanca" if visita else "camiseta azul")], None
    if "básquetbol" in d:
        if visita:
            return [("17_basquetbol_blanco_y_azul", "versión blanca, polera y short"),
                    ("18_basquetbol_blanco_detalle", "versión blanca, opción B")], "Dos opciones de versión blanca: elegir una"
        return [("17_basquetbol_blanco_y_azul", "versión azul, polera y short")], None
    if "fútbol sala" in d:
        if "portero" in x:
            return [("03_arquero_verde", "polera manga larga")], ("El montaje muestra short y la planilla pide pantalón "
                                                                  "largo. Sin montaje de medias ni de un segundo color")
        if "media" in x:
            return [], "Sin montaje de medias"
        if "short" in x:
            return [("02_futsal_blanco", "short azul") if visita else ("01_futsal_azul", "short blanco")], None
        if visita:
            return [("02_futsal_blanco", "camiseta blanca con franja azul")] + (
                [("04_femenino_blanco", "corte femenino, opción")] if mujer else []), None
        return [("01_futsal_azul", "camiseta azul")], sin_fem
    if "fútbol" in d:
        if "portero" in x:
            return [("03_arquero_verde", "polera manga larga y short")], "Sin montaje de medias ni de un segundo color"
        if "media" in x:
            return [], "Sin montaje de medias"
        blanca = "04_femenino_blanco" if mujer else "05_masculino_blanco"
        if "short" in x:
            return [(blanca, "short azul") if visita else ("01_futsal_azul", "short blanco")], None
        if visita:
            return [(blanca, "camiseta blanca con franja azul")], None
        return [("01_futsal_azul", "camiseta azul")], "La versión azul es la del montaje de futsal" + (
            ", sin corte femenino" if mujer else "")
    if "escalada" in d:
        return [], "Sin montaje de " + ("calza" if "calza" in x else "short") + " de escalada"
    return [], "Sin montaje asignado: revisar"


def cargar_catalogo():
    """Códigos UC-xx y títulos de las fichas del catálogo, numerados como en Catalogo_UC_2027.pdf."""
    spec = importlib.util.spec_from_file_location("catalogo_uc_2027", CATALOGO / "generar_propuesta.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    fichas = [f for f in modulo.FICHAS if (MONTAJES / f"{f[1]}.jpg").exists()]
    return {f[1]: f"UC-{i:02d}" for i, f in enumerate(fichas, 1)}, {f[1]: f[2] for f in modulo.FICHAS}


CODIGOS, TITULOS = cargar_catalogo()
# líneas de la planilla: un kit ocupa varias filas de REQUERIMIENTO (una por prenda) y aquí va en una sola
LINEAS = []
for k, (disciplina, prenda, clave, comp, _cant, obs) in enumerate(REQ):
    if comp in (None, "polera"):
        LINEAS.append([disciplina, prenda, [], []])
    LINEAS[-1][2].append(RQ0 + k)
    if obs:
        LINEAS[-1][3] += [o for o in obs.split(". ") if not o.startswith("Kit separado")]

encabezado(ls, "LISTADO DE PRECIOS POR LÍNEA DE LA PLANILLA DE LA UC (USO INTERNO, NO VA EN EL PDF)",
           "Las líneas de la planilla de reposición 2027-2028-2029 de la UC en su mismo orden, sin cantidades, con el "
           "producto Playmaker, su precio y el montaje del catálogo UC 2027 que le corresponde. Supuesto: local = versión "
           "azul y visita = versión blanca.")
LS0 = 8
LS1 = LS0 + len(LINEAS) - 1
celda(ls, "C4", "Líneas de la planilla UC", f_tot, alinear=izq)
celda(ls, "D4", f"=COUNTA(D{LS0}:D{LS1})", f_tot, NUM, alinear=izq)
celda(ls, "C5", "Sin montaje o con render pendiente", f_tot, alinear=izq)
celda(ls, "D5", f'=COUNTIF(H{LS0}:H{LS1},"Sin montaje*")+COUNTIF(H{LS0}:H{LS1},"Render pendiente*")', f_tot, NUM,
      alinear=izq)
celda(ls, "E4", "Revisadas OK", f_tot, alinear=izq)
celda(ls, "F4", f'=COUNTIF(J{LS0}:J{LS1},"OK")', f_tot, NUM)
celda(ls, "E5", "Por corregir o sin montaje", f_tot, alinear=izq)
celda(ls, "F5", f'=COUNTIF(J{LS0}:J{LS1},"Corregir")+COUNTIF(J{LS0}:J{LS1},"Falta montaje")', f_tot, NUM)
cabecera(ls, 7, 2, ["N°", "DISCIPLINA", "PRENDA EN LA PLANILLA DE LA UC", "PRODUCTO PLAYMAKER",
                    "PRECIO NETO TALLAS XXS A XXL", "PRECIO CON IVA", "MONTAJE DEL CATÁLOGO UC 2027", "OBSERVACIÓN",
                    "REVISADO", "COMENTARIO"], alto=40)
r = LS0
for n, (disciplina, prenda, filas_rq, obs) in enumerate(LINEAS, 1):
    celda(ls, f"B{r}", n, formato=NUM)
    celda(ls, f"C{r}", disciplina, alinear=izq)
    celda(ls, f"D{r}", prenda, alinear=izq)
    prod = [f"{q(HOJA_RQ)}!D{f}" for f in filas_rq]
    celda(ls, f"E{r}", f'=IF({prod[0]}="","(sin producto)",{prod[0]})' if len(prod) == 1 else "=" + '&" + "&'.join(prod),
          alinear=izq)
    celda(ls, f"F{r}", f"=SUM({q(HOJA_RQ)}!J{filas_rq[0]}:J{filas_rq[-1]})", formato=PESOS)
    celda(ls, f"G{r}", f"=ROUND(F{r}*(1+{CONF['iva']}),0)", formato=PESOS)
    renders, nota_m = montaje_de(disciplina, prenda)
    textos = []
    for render, mirar in renders:
        if render in CODIGOS:
            textos.append(f"{CODIGOS[render]} {TITULOS[render]}: {mirar}")
        else:
            textos.append(f"Render pendiente: {TITULOS[render]} ({mirar})")
    celda(ls, f"H{r}", "\n".join(textos) or "Sin montaje", alinear=izq)
    celda(ls, f"I{r}", ". ".join(dict.fromkeys(([nota_m] if nota_m else []) + obs)) or None, f_nota, alinear=izq)
    entrada(ls, f"J{r}", None)
    entrada(ls, f"K{r}", None, alinear=izq)
    r += 1
validar_lista(ls, f"J{LS0}:J{LS1}", '"OK,Corregir,Falta montaje"')
ls.conditional_formatting.add(f"H{LS0}:H{LS1}", FormulaRule(
    formula=[f'OR(LEFT($H{LS0},11)="Sin montaje",LEFT($H{LS0},16)="Render pendiente")'], fill=r_rojo))
ls.conditional_formatting.add(f"J{LS0}:J{LS1}", CellIsRule(operator="equal", formula=['"OK"'], fill=r_verde))
celda(ls, f"B{r + 1}", "Precio de un kit = suma de sus prendas. El producto y el precio salen de REQUERIMIENTO 2027-2029 y "
                       "PRECIOS: si se cambian allí, cambian aquí. Columnas REVISADO y COMENTARIO para marcar la revisión.",
      f_nota, alinear=nota, borde=False)
ls.auto_filter.ref = f"B7:K{LS1}"
anchos(ls, "BCDEFGHIJK", (5, 24, 30, 36, 13, 12, 40, 40, 12, 30))
ls.freeze_panes = f"E{LS0}"
ls.print_title_rows = "7:7"

# unidades por producto y año (en PRECIOS y COSTOS)
for k, f in FILA_PR.items():
    celda(pr, f"H{f}", f"=SUMIF({RQR('D')},B{f},{RQR('I')})", formato=NUM)

# ---------------------------------------------------------------- CANASTA ANEXO 5
encabezado(ca, "ANEXO 5: OFERTA ECONÓMICA, CANJE Y PATROCINIO",
           "Canasta principal de evaluación, suministro ordinario. Cantidad referencial anual: compra inicial 2027 de la "
           "planilla de reposición de la UC, mientras el Anexo 6 no fije las cantidades. Pesos chilenos.")
celda(ca, "B5", "1. CANASTA PRINCIPAL DE EVALUACIÓN, SUMINISTRO ORDINARIO", f_sec, alinear=nota, borde=False)
cabecera(ca, 6, 2, ["LOTE / CATEGORÍA DE PRENDA", "CANTIDAD REFERENCIAL ANUAL", "PRECIO UNITARIO NETO (PROMEDIO)",
                    "SUBTOTAL NETO"], alto=40)
CA0 = 7
r = CA0
FILA_LOTE = {}
for lote in LOTES:
    FILA_LOTE[lote] = r
    celda(ca, f"B{r}", lote, alinear=izq)
    celda(ca, f"C{r}", f"=SUMIF({RQR('E')},B{r},{RQR('F')})", formato=NUM)
    celda(ca, f"E{r}", f"=SUMIF({RQR('E')},B{r},{RQR('K')})", formato=PESOS)
    celda(ca, f"D{r}", f"=IF(C{r}=0,0,E{r}/C{r})", formato=PESOS)
    r += 1
CA1 = r - 1
CA_TOT = r
celda(ca, f"B{r}", "TOTAL NETO CANASTA ANUAL", f_tot, relleno=r_sub, alinear=izq)
celda(ca, f"C{r}", f"=SUM(C{CA0}:C{CA1})", f_tot, NUM, r_sub)
celda(ca, f"D{r}", None, relleno=r_sub)
celda(ca, f"E{r}", f"=SUM(E{CA0}:E{CA1})", f_tot, PESOS, r_sub)
r += 1
CA_DESC = r
celda(ca, f"B{r}", "Descuento incondicional", alinear=izq)
celda(ca, f"C{r}", None)
celda(ca, f"D{r}", f"={CONF['desc']}", formato="0.0%")
celda(ca, f"E{r}", f"=-ROUND(E{CA_TOT}*D{r},0)", formato=PESOS)
r += 1
CA_NETO = r
celda(ca, f"B{r}", "TOTAL NETO CANASTA CON DESCUENTO (PRECIO QUE SE EVALÚA)", f_tot, relleno=r_sub, alinear=izq)
celda(ca, f"C{r}", None, relleno=r_sub)
celda(ca, f"D{r}", None, relleno=r_sub)
celda(ca, f"E{r}", f"=E{CA_TOT}+E{CA_DESC}", f_tot, PESOS, r_sub)
r += 1
CA_IVA = r
celda(ca, f"B{r}", "IVA", alinear=izq)
celda(ca, f"C{r}", None)
celda(ca, f"D{r}", f"={CONF['iva']}", formato="0%")
celda(ca, f"E{r}", f"=ROUND(E{CA_NETO}*D{r},0)", formato=PESOS)
r += 1
CA_TOTAL = r
celda(ca, f"B{r}", "TOTAL GENERAL CON IVA", f_gran, relleno=r_gran, alinear=izq)
celda(ca, f"C{r}", None, relleno=r_gran)
celda(ca, f"D{r}", None, relleno=r_gran)
celda(ca, f"E{r}", f"=E{CA_NETO}+E{CA_IVA}", f_gran, PESOS, r_gran)
r += 2
celda(ca, f"B{r}", "PRENDAS DE LA PLANILLA FUERA DE LA CANASTA DEL ANEXO 5 (LOTE POR CONFIRMAR CON LA UC)", f_sec,
      alinear=nota, borde=False)
r += 1
cabecera(ca, r, 2, ["PRENDA", "CANTIDAD 2027", "PRECIO UNITARIO NETO", "SUBTOTAL NETO"], alto=30)
r += 1
CF0 = r
for k in ORDEN_PRODUCTOS:
    if PRODUCTOS[k][1] != FUERA:
        continue
    f = FILA_PR[k]
    celda(ca, f"B{r}", f"={q(HOJA_PR)}!B{f}", alinear=izq)
    celda(ca, f"C{r}", f"=SUMIF({RQR('D')},B{r},{RQR('F')})", formato=NUM)
    celda(ca, f"D{r}", f"={q(HOJA_PR)}!D{f}", formato=PESOS)
    celda(ca, f"E{r}", f"=SUMIF({RQR('D')},B{r},{RQR('K')})", formato=PESOS)
    r += 1
CF1 = r - 1
CA_FUERA = r
fila_total(ca, r, "Total neto fuera de la canasta", "CE", CF0, CF1, col_fin="E", formatos={"C": NUM})
r += 1
CA_REQ = r
celda(ca, f"B{r}", "TOTAL NETO REQUERIMIENTO 2027 (CANASTA Y OTRAS PRENDAS, SIN DESCUENTO)", f_tot, relleno=r_sub,
      alinear=izq)
celda(ca, f"C{r}", f"=C{CA_TOT}+C{CA_FUERA}", f_tot, NUM, r_sub)
celda(ca, f"D{r}", None, relleno=r_sub)
celda(ca, f"E{r}", f"=E{CA_TOT}+E{CA_FUERA}", f_tot, PESOS, r_sub)
r += 2
celda(ca, f"B{r}", "COMPROMISOS DE LA OFERTA", f_sec, alinear=nota, borde=False)
r += 1
COMPROMISOS = [
    ("Descuento incondicional ofrecido", f"={CONF['desc']}", "0.0%"),
    ("Plazo de entrega inicial comprometido (desde la orden de compra)", f"={CONF['plazo_ini']}", DIAS),
    ("Porcentaje de stock en reserva local acreditado", f"={CONF['stock']}", "0%"),
    ("Plazo de reposición garantizado", f"={CONF['plazo_rep']}", DIAS),
    ("Reposición de prendas rechazadas", 3, DIAS),
    ("Garantía técnica por prenda (desde la recepción conforme)", "12 meses", None),
    ("Vigencia de la oferta (desde el cierre de recepción)", "90 días corridos", None),
]
for txt, v, fmt in COMPROMISOS:
    celda(ca, f"B{r}", txt, alinear=izq)
    celda(ca, f"C{r}", None)
    celda(ca, f"D{r}", None)
    ca.merge_cells(f"B{r}:D{r}")
    celda(ca, f"E{r}", v, f_tot, fmt)
    r += 1
r += 1
celda(ca, f"B{r}", "2. PROPUESTA OPCIONAL DE CANJE Y PATROCINIO (NO CUENTA PARA EL RANKING)", f_sec, alinear=nota,
      borde=False)
r += 1
CA_PAT = r
for txt, v, fmt in [
    ("Valor monetario de prendas aportadas a título de patrocinio anual (neto)", f"={CONF['patrocinio']}", PESOS),
    ("Precio total con esquema de patrocinio (neto, canasta con descuento menos el aporte)",
     f"=MAX(0,E{CA_NETO}-E{CA_PAT})", PESOS),
    ("Contraprestaciones publicitarias solicitadas a la UC", "Por definir con la UC (requiere aprobación escrita)", None),
]:
    celda(ca, f"B{r}", txt, alinear=izq)
    celda(ca, f"C{r}", None)
    celda(ca, f"D{r}", None)
    ca.merge_cells(f"B{r}:D{r}")
    celda(ca, f"E{r}", v, f_tot, fmt, alinear=centro if fmt else izq)
    r += 1
r += 1
celda(ca, f"B{r}", "PROGRAMA DE INCENTIVOS A DEPORTISTAS DESTACADOS", f_sec, alinear=nota, borde=False)
r += 1
CA_INC = r
for txt, v, fmt in [
    ("Porcentaje del costo anual de la canasta", f"={CONF['incentivo']}", "0.0%"),
    ("Valor anual garantizado en prendas para seleccionados (neto)", f"=ROUND(E{CA_NETO}*E{CA_INC},-3)", PESOS),
]:
    celda(ca, f"B{r}", txt, alinear=izq)
    celda(ca, f"C{r}", None)
    celda(ca, f"D{r}", None)
    ca.merge_cells(f"B{r}:D{r}")
    celda(ca, f"E{r}", v, f_tot, fmt)
    r += 1
celda(ca, f"B{r + 1}", "Prendas garantizadas, sin condiciones, para seleccionados y campeones nacionales que defina la "
                       "Dirección de Deportes UC.", f_nota, alinear=nota, borde=False)
anchos(ca, "BCDE", (70, 16, 18, 20))

# ---------------------------------------------------------------- COSTOS (uso interno)
encabezado(co, "COSTOS Y MARGEN POR PRENDA (USO INTERNO, NO VA EN EL PDF)",
           "Celdas amarillas: código de inventario y costo unitario neto. Referencias: FEVOCHI y Los Leones 2027; los "
           "estimados se deben confirmar. Unidades según la planilla (sin el % de compra efectiva).")
cabecera(co, 5, 2, ["PRODUCTO", "LOTE DEL ANEXO 5", "CÓDIGO INVENTARIO", "COSTO UNITARIO NETO", "REFERENCIA DEL COSTO",
                    "PRECIO NETO OFERTADO", "MARGEN %", "PRECIO SUGERIDO (MARGEN OBJETIVO)", "UNIDADES 2027",
                    "UNIDADES 2028", "UNIDADES 2029", "COSTO 2027", "COSTO 2028", "COSTO 2029", "VENTA NETA 36 MESES",
                    "COSTO 36 MESES", "MARGEN 36 MESES", "MARGEN % 36 MESES"], alto=48)
CO0 = 6
r = CO0
for k in ORDEN_PRODUCTOS:
    nom, lote, _p, costo, ref, _o = PRODUCTOS[k]
    f = FILA_PR[k]
    celda(co, f"B{r}", f"={q(HOJA_PR)}!B{f}", alinear=izq)
    celda(co, f"C{r}", lote, f_nota, alinear=izq)
    entrada(co, f"D{r}", None)
    entrada(co, f"E{r}", costo, PESOS)
    entrada(co, f"F{r}", ref, alinear=izq)
    celda(co, f"G{r}", f"={q(HOJA_PR)}!D{f}", formato=PESOS)
    celda(co, f"H{r}", f'=IF(G{r}=0,"",(G{r}-E{r})/G{r})', formato=PCT)
    celda(co, f"I{r}", f"=IF(N(E{r})=0,0,ROUND(E{r}/(1-{CONF['margen_obj']})/1000,0)*1000-100)", formato=PESOS)
    for col, cq in zip("JKL", "FGH"):
        celda(co, f"{col}{r}", f"=SUMIF({RQR('D')},B{r},{RQR(cq)})", formato=NUM)
    for col, cu in zip("MNO", "JKL"):
        celda(co, f"{col}{r}", f"={cu}{r}*N(E{r})", formato=PESOS)
    celda(co, f"P{r}", f"=(J{r}+K{r}+L{r})*G{r}", formato=PESOS)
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
for clave_r, txt, fmt in [("prendas", "Prendas (kits separados en sus prendas)", NUM),
                          ("neto", "Valor neto", PESOS), ("desc", "Descuento incondicional", PESOS),
                          ("neto_d", "Valor neto con descuento", PESOS), ("iva", "IVA", PESOS),
                          ("total", "TOTAL CON IVA", PESOS)]:
    RS_FILAS[clave_r] = r
    gran = clave_r == "total"
    fuente = f_gran if gran else (f_tot if clave_r == "neto_d" else f_norm)
    relleno = r_gran if gran else (r_sub if clave_r == "neto_d" else None)
    celda(rs, f"B{r}", txt, fuente, relleno=relleno, alinear=izq)
    for col, cq, cv in zip("CDE", "FGH", "KLM"):
        if clave_r == "prendas":
            v = f"={q(HOJA_RQ)}!{cq}{RQ_TOT}"
        elif clave_r == "neto":
            v = f"={q(HOJA_RQ)}!{cv}{RQ_TOT}"
        elif clave_r == "desc":
            v = f"=-ROUND({col}{r - 1}*{CONF['desc']},0)"
        elif clave_r == "neto_d":
            v = f"={col}{r - 2}+{col}{r - 1}"
        elif clave_r == "iva":
            v = f"=ROUND({col}{r - 1}*{CONF['iva']},0)"
        else:
            v = f"={col}{r - 2}+{col}{r - 1}"
        celda(rs, f"{col}{r}", v, fuente, fmt, relleno)
    celda(rs, f"F{r}", f"=SUM(C{r}:E{r})", fuente if relleno else f_tot, fmt, relleno)
    r += 1
r += 1
celda(rs, f"B{r}", "VALOR NETO POR LOTE DEL ANEXO 5 (SIN DESCUENTO)", f_sec, alinear=nota, borde=False)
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
               ("Contacto", "Sean Duarte, CEO. +56 9 3928 3323. sduarte@playmaker.cl. www.playmaker.cl"),
               ("Fabricación", "Marca propia Playmaker, diseño y confección con supervisión en Chile")]:
    celda(rs, f"B{r}", txt, f_tot, alinear=izq)
    celda(rs, f"C{r}", v, alinear=izq)
    for col in "DEF":
        celda(rs, f"{col}{r}", None)
    rs.merge_cells(f"C{r}:F{r}")
    r += 1
r += 1
celda(rs, f"B{r}", "VALOR NETO POR DISCIPLINA (SIN DESCUENTO)", f_sec, alinear=nota, borde=False)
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
celda(rs, "K4", "Exporta todas las hojas menos LISTADO DE PRECIOS UC, CONFIGURACIÓN, EVALUACIÓN, SIMULACIÓN NEGOCIO "
                "y COSTOS (uso interno) a un PDF en la misma carpeta.", f_nota, alinear=Alignment(vertical="top", wrap_text=True), borde=False)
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
    ("precio", "Precio de la canasta (neto con descuento)", 0.30, f"={P_NUESTRO}", f"=ROUND(D6*(1+$E$4),0)", PESOS,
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
    ("ipc", "Factor de reajuste IPC", "0.000"),
    ("venta", "Venta neta reajustada, con descuento incondicional", PESOS),
    ("costo", "Costo de lo vendido (con alza de costos)", PESOS),
    ("mb", "MARGEN BRUTO", PESOS),
    ("mb_pct", "Margen bruto %", PCT),
    ("otros", "Otros costos (nombre y número, embalaje, flete)", PESOS),
    ("inc", "Incentivos a deportistas (a costo)", PESOS),
    ("pat", "Patrocinio en prendas (a costo)", PESOS),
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
            "ipc": f"=(1+{C['ipc']})^{n}",
            "venta": f"={col}{S['venta27']}*{col}{S['ipc']}*(1-{C['desc']})",
            "costo": f"={q(HOJA_CO)}!{cc}{CO_TOT}*{C['compra']}*(1+{C['infl']})^{n}",
            "mb": f"={col}{S['venta']}-{col}{S['costo']}",
            "mb_pct": f"=IF({col}{S['venta']}=0,0,{col}{S['mb']}/{col}{S['venta']})",
            "otros": f"=-{col}{S['venta']}*{C['otros']}",
            "inc": f"=-{col}{S['venta']}*{C['incentivo']}*{ratio}",
            "pat": f"=-{C['patrocinio']}*{ratio}",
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
celda(sn, f"B{r + 1}", "Incentivos y patrocinio se valorizan a costo con la relación costo/venta del año. La garantía "
                       "cubre 36 meses más 90 días: el tercer año carga 15 meses.", f_nota, alinear=nota, borde=False)
anchos(sn, "BCDEF", (70, 18, 18, 18, 18))

# ---------------------------------------------------------------- formato general y macros
for k, ws in enumerate(wb.worksheets, start=1):
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.codeName = f"Sheet{k}"
for ws in (ls, cf, ev, sn, co):
    ws.sheet_properties.tabColor = "A6A6A6"
agregar_vba(wb, MACRO_PDF, EVENTO_VINCULO)
wb.save(SALIDA)
print(f"OK  {SALIDA.name}: {len(REQ)} líneas del requerimiento, {len(PRODUCTOS)} productos")
