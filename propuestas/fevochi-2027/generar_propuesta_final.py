"""Propuesta final a la FEVOCHI, convenio 2027-2029 (temporadas 2027-2028 y 2028-2029): respuesta a su contrapropuesta del 23 de diciembre de 2026 y a su carta
complementaria (compra directa de las series menores y juveniles).

Uso:
    python3 propuestas/fevochi-2027/generar_propuesta_final.py

Parte de la planilla de valorización corregida (privado/Valorizacion_Ropa_Selecciones_FEVOCHI_2027.xlsm, que no va al
repositorio; si no está, usa la del repositorio) y aplica lo acordado para la propuesta final:
  - Canje único y compra única para las dos temporadas del convenio; el canje es proporcional a la compra.
  - Selecciones adultas: canje del 100% de 11 prendas por deportista (3 camisetas o tops, 2 shorts, calzas o bikinis,
    2 poleras de presentación, 3 poleras de entrenamiento y 1 buzo).
  - Directorio (5) y equipo administrativo (8): canje de 2 poleras de presentación y 1 polerón institucional.
  - Series menores y juveniles: compra a precio federación (15%, y 20% en poleras de entrenamiento).
  - Cuerpos técnicos (20 de piso y 8 de playa): canje de las 3 poleras de presentación; el buzo, las 3 poleras de
    entrenamiento y los 3 shorts se compran a precio federación.
  - 5% para la federación de las ventas nuevas que impulse, árbitros con 25% de descuento y hasta $1.000.000 al año
    en prendas para actividades de la federación.
Crea propuesta_final_fevochi.html y, en final/, Playmaker_FEVOCHI_Propuesta_Final_2027-2029.pdf y .xlsx (con fórmulas;
se recalcula con LibreOffice para guardar los valores). Solo precios: sin costos.
"""

import math
import re
import subprocess
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import generar_pdf as g

DIR = Path(__file__).parent
PLANILLA = DIR / "privado" / "Valorizacion_Ropa_Selecciones_FEVOCHI_2027.xlsm"
if not PLANILLA.exists():
    PLANILLA = DIR / "Valorizacion_Ropa_Selecciones_FEVOCHI_2027.xlsm"
HTML = DIR / "propuesta_final_fevochi.html"
PDF = DIR / "final" / "Playmaker_FEVOCHI_Propuesta_Final_2027-2029.pdf"
XLSX = DIR / "final" / "Playmaker_FEVOCHI_Propuesta_Final_2027-2029.xlsx"
FECHA = "Santiago, 29 de diciembre de 2026"

POLERON = ("Polerón institucional", 25900)  # precio general con IVA del polerón canguro Playmaker
ADULTOS_POR = {"Short de juego piso": 2, "Calza de juego piso": 2, "Short de juego playa": 2,
               "Bikini de juego playa": 2, "Polera de presentación": 2}
DIRECTORIO = [("Directorio", 5), ("Equipo administrativo", 8)]
COMISION, TOPE_ACTIVIDADES = 0.05, 1000000
DESC_ARB = 0.25  # descuento de los árbitros federados sobre el precio general
CT_CANJE = "Polera de presentación"  # única prenda de los cuerpos técnicos que va en canje; el resto, a precio federación

pesos, num, pct, pie, cab = g.pesos, g.num, g.pct, g.pie, g.cab


def item(prenda, colores, por, personas, general, precio, canje):
    return {"prenda": prenda, "colores": colores or "", "por": por, "unidades": por * personas, "general": general,
            "precio": precio, "canje": canje}


def datos():
    wb = openpyxl.load_workbook(PLANILLA, data_only=True)
    if wb["RESUMEN"]["G6"].value is None:
        g.PLANILLA = PLANILLA
        wb = g.libro()
    precios, _resumen, _total, _por_prenda, se, ct = g.leer(wb)
    selecciones = []  # [(título, [(categoría, personas, canje, [items])])]
    for titulo, cats in se:
        bloques = []
        for cat, filas, _sub in cats:
            canje = all(f["canje"] == "SÍ" for f in filas)
            personas = next(int(f["unidades"] / f["por"]) for f in filas if f["por"])
            items = []
            for f in filas:
                por = ADULTOS_POR.get(f["prenda"], f["por"]) if canje else f["por"]
                colores = f["colores"] if por == f["por"] else "Por confirmar"
                items.append(item(f["prenda"], colores, por, personas, f["publico"],
                                  f["publico"] if canje else f["federacion"], canje))
            bloques.append((cat, personas, canje, items))
        selecciones.append((titulo, bloques))
    cuerpos = []
    for titulo, cats in ct:
        filas = [f for _c, fs, _s in cats for f in fs]
        personas = filas[0]["personas"]
        items = []
        for f in filas:
            canje = f["prenda"] == CT_CANJE
            items.append(item(f["prenda"], "Por confirmar" if canje else "", f["por"], personas, f["publico"],
                              f["publico"] if canje else f["federacion"], canje))
        cuerpos.append((titulo.replace("CUERPO TÉCNICO ", "").capitalize(), personas, None, items))
    pres = next(p for p in precios if p["prenda"] == "Polera de presentación")["publico"]
    directorio = [(nombre, n, True, [item("Polera de presentación", "Por confirmar", 2, n, pres, pres, True),
                                     item(POLERON[0], "Por confirmar", 1, n, POLERON[1], POLERON[1], True)])
                  for nombre, n in DIRECTORIO]
    return precios, selecciones, cuerpos, directorio


def sumas(bloques):
    unidades = sum(i["unidades"] for b in bloques for i in b[3])
    canje = sum(i["unidades"] * i["general"] for b in bloques for i in b[3] if i["canje"])
    compra = sum(i["unidades"] * i["precio"] for b in bloques for i in b[3] if not i["canje"])
    general_compra = sum(i["unidades"] * i["general"] for b in bloques for i in b[3] if not i["canje"])
    personas = sum(b[1] for b in bloques)
    return {"personas": personas, "unidades": unidades, "canje": canje, "compra": compra,
            "ahorro": general_compra - compra}


def tabla_detalle(bloques, persona, rotulos=True):
    filas = []
    for cat, _personas, canje, items in bloques:
        if rotulos:
            filas.append(f'<tr class="sec"><td colspan="7">{(cat + (" (canje único)" if canje else "")).upper()}</td></tr>')
        for i in items:
            filas.append(
                f'<tr><td>{i["prenda"]}</td><td>{i["colores"]}</td><td class="n">{num(i["por"])}</td>'
                f'<td class="n">{num(i["unidades"])}</td><td class="n">{pesos(i["precio"])}</td>'
                f'<td class="canje">{pesos(i["unidades"] * i["general"]) if i["canje"] else ""}</td>'
                f'<td class="n b">{"" if i["canje"] else pesos(i["unidades"] * i["precio"])}</td></tr>')
        s = sumas([(cat, _personas, canje, items)])
        filas.append(f'<tr class="sub"><td colspan="3">{"Total " + cat if rotulos else "Total"}</td>'
                     f'<td class="n">{num(s["unidades"])}</td><td></td>'
                     f'<td class="canje">{pesos(s["canje"]) if s["canje"] else ""}</td>'
                     f'<td class="n">{pesos(s["compra"]) if s["compra"] else ""}</td></tr>')
    return (f'<table class="tabla val det"><colgroup><col class="p"><col class="c"><col class="x"><col class="u">'
            f'<col class="m"><col class="m"><col class="m"></colgroup><tr><th>PRENDA</th><th>COLORES</th>'
            f'<th class="n">POR {persona.upper()}</th><th class="n">UNIDADES</th><th class="n">PRECIO UNITARIO</th>'
            f'<th class="n">VALOR CANJE</th><th class="n">VALOR COMPRA</th></tr>{"".join(filas)}</table>')


CSS_EXTRA = """
table.resp { table-layout: fixed; }
table.resp th:nth-child(1) { width: 22%; } table.resp th:nth-child(2) { width: 37%; } table.resp th:nth-child(3) { width: 41%; }
table.resp td { font-size: 7.9pt; padding: 6px 8px; line-height: 1.4; }
table.resp td:first-child { font-weight: 600; color: var(--navy); }
table.resp td.ok { color: var(--navy); }
table.resp td b { color: var(--oro); font-weight: 600; }
.cond h2 { margin-top: 13px; }
.cond ul.puntos li { font-size: 8.1pt; margin-bottom: 4px; }
.cond .intro { font-size: 8.6pt; margin-top: 8px; }
table.det col.p { width: 31%; } table.det col.x { width: 10%; }
table.det th { letter-spacing: 0.6px; }
table.precios { table-layout: fixed; } table.precios th:first-child { width: 25%; }
table.tabla.precios th, table.tabla.precios th.n { white-space: normal; line-height: 1.3; vertical-align: bottom; letter-spacing: 0.8px; }
table.tabla.ben td { padding: 4px 8px; font-size: 8pt; } table.tabla.ben tr.sec td { padding-top: 7px; padding-bottom: 3px; }
.ben-pag h2 { margin-top: 12px; } .ben-pag ul.puntos li { font-size: 8pt; margin-bottom: 3px; } .ben-pag .cifras { margin-top: 10px; }
table.tabla.ben th, table.tabla.ben th.n { white-space: normal; line-height: 1.3; vertical-align: bottom; letter-spacing: 0.8px; }
table.ben { table-layout: fixed; } table.ben th:first-child { width: 38%; }
table.tabla.faq td { font-size: 8pt; padding: 5px 9px; } table.faq td.b { width: 34%; }
.pilares span { line-height: 1.45; }
.indice { margin-top: 10px; }
.indice > a { text-decoration: none; color: inherit; display: grid; grid-template-columns: 50px 1fr; gap: 10px; padding: 6px 0; border-bottom: 0.6pt solid var(--linea); align-items: baseline; }
.indice em { font-family: "Playfair"; font-style: normal; font-weight: 700; font-size: 14pt; color: var(--oro); }
.indice b { font-size: 10pt; color: var(--navy); font-weight: 600; }
.indice p { font-size: 8pt; color: var(--gris); margin-top: 2px; line-height: 1.45; }
"""


NAVY, ORO, MARFIL, LINEA, AZUL = "141E3C", "B1A542", "F7F3E7", "DCD8CB", "0000FF"
CJ, CP = "Canje único", "Compra única"
F_PESOS, F_NUM, F_PCT = '"$"#,##0;-"$"#,##0;"-"', '#,##0;-#,##0;"-"', "0%"
RECALC = Path("/root/.claude/skills/synced/bc307280-4611-44d6-aa94-f2bad7ad32ae_766667a6-21fa-41c9-a3ab-adb5c42c724e/xlsx/scripts/recalc.py")


def excel(precios, selecciones, cuerpos, directorio, nom, resp, condiciones):
    """Versión en Excel de la propuesta final: mismos datos, con fórmulas."""
    sin_html = lambda t: re.sub(r"<[^>]+>", "", t)
    fuente = lambda **k: Font(name="Arial", size=k.pop("size", 10), **k)
    borde = Border(bottom=Side(style="thin", color=LINEA))
    wb = openpyxl.Workbook()
    res, det, pre, cond = wb.active, wb.create_sheet("Detalle"), wb.create_sheet("Precios"), wb.create_sheet("Condiciones")
    res.title = "Resumen"

    def titulo(ws, texto, sub):
        ws["A1"], ws["A2"], ws["A3"] = texto, sub, "Valores en pesos chilenos con IVA incluido. El canje y la compra son únicos para las temporadas 2027-2028 y 2028-2029, y el canje es proporcional a la compra."
        ws["A1"].font = fuente(size=14, bold=True, color=NAVY)
        ws["A2"].font, ws["A3"].font = fuente(color=ORO, bold=True), fuente(size=9, italic=True, color="6E7280")

    def cabecera(ws, fila, textos):
        for c, t in enumerate(textos, 1):
            x = ws.cell(fila, c, t)
            x.font, x.fill = fuente(size=9, bold=True, color="FFFFFF"), PatternFill("solid", fgColor=NAVY)
            x.alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if c == 1 else "center")
        ws.row_dimensions[fila].height = 30

    def celda(ws, fila, col, valor, fmt=None, entrada=False, negrita=False):
        x = ws.cell(fila, col, valor)
        x.font, x.border = fuente(bold=negrita, color=AZUL if entrada else None), borde
        if fmt:
            x.number_format = fmt
        return x

    def resaltar(ws, fila, ncol, relleno=MARFIL, color=None):
        for c in range(1, ncol + 1):
            x = ws.cell(fila, c)
            x.fill, x.font = PatternFill("solid", fgColor=relleno), fuente(bold=True, color=color)

    # Precios
    usadas = {i["prenda"] for bs in [b for _t, x in selecciones for b in x] + cuerpos + directorio for i in bs[3]}
    lista = [p for p in precios if p["prenda"] in usadas] + [{"prenda": POLERON[0], "publico": POLERON[1], "descuento": None}]
    titulo(pre, "Precios por prenda", "Precio general y precio federación")
    cabecera(pre, 5, ["Prenda", "Precio general", "Descuento federación", "Precio federación", "Unidades en canje único",
                      "Unidades de compra", "Precio árbitros federados"])
    p0, p1 = 6, 5 + len(lista)
    n_det = sum(len(b[3]) for _t, x in selecciones for b in x) + sum(len(b[3]) for b in cuerpos + directorio)
    d0, d1 = 6, 5 + n_det
    for k, p in enumerate(lista):
        r = p0 + k
        celda(pre, r, 1, p["prenda"])
        celda(pre, r, 2, p["publico"], F_PESOS, entrada=True)
        celda(pre, r, 3, p["descuento"], F_PCT, entrada=True)
        celda(pre, r, 4, f'=IF(C{r}="","Solo canje",ROUND(B{r}*(1-C{r}),0))', F_PESOS, negrita=True)
        pre.cell(r, 4).alignment = Alignment(horizontal="right")
        for col, cj in ((5, CJ), (6, CP)):
            celda(pre, r, col, f'=SUMIFS(Detalle!$H${d0}:$H${d1},Detalle!$C${d0}:$C${d1},$A{r},Detalle!$E${d0}:$E${d1},"{cj}")', F_NUM)
    t = p1 + 1
    celda(pre, t, 1, "Total")
    for col in (5, 6):
        celda(pre, t, col, f"=SUM({chr(64 + col)}{p0}:{chr(64 + col)}{p1})", F_NUM)
    resaltar(pre, t, 7, NAVY, "FFFFFF")
    pre.cell(t + 2, 1, "Mismo precio para todas las tallas. El polerón institucional solo se entrega en canje (directorio y equipo administrativo).").font = fuente(size=9, italic=True, color="6E7280")
    arb = p1 + 4
    celda(pre, arb, 1, "Descuento de los árbitros federados sobre el precio general")
    celda(pre, arb, 3, DESC_ARB, F_PCT, entrada=True)
    for k in range(len(lista)):
        r = p0 + k
        celda(pre, r, 7, f'=IF(C{r}="","",ROUND(B{r}*(1-$C${arb}),0))', F_PESOS)
    for col, w in zip("ABCDEFG", (36, 15, 14, 15, 15, 17, 15)):
        pre.column_dimensions[col].width = w
    pre.freeze_panes = "B6"

    # Detalle
    titulo(det, "Detalle por grupo y prenda", "Selecciones, cuerpos técnicos, directorio y administración")
    cabecera(det, 5, ["Grupo", "Categoría", "Prenda", "Colores", "Condición", "Personas", "Por persona", "Unidades",
                      "Precio general", "Precio federación", "Precio unitario", "Valor canje",
                      "Valor compra", "Descuento sobre la compra"])
    bloques = []  # (grupo, categoría, primera fila, condiciones presentes)
    for t_sel, bs in selecciones:
        for cat, per, _cj, items in bs:
            c = cat if cat.startswith("U") else {"ADULTO": "Adultos"}.get(cat, cat.capitalize())
            bloques.append((f"Selección {nom[t_sel].lower()}", c, per, items))
    bloques += [(f"Cuerpo técnico {b[0].lower()}", "Cuerpo técnico", b[1], b[3]) for b in cuerpos]
    bloques += [(b[0], "Directorio y administración", b[1], b[3]) for b in directorio]
    r, primeras = d0, []
    rp = f"Precios!$A${p0}:$A${p1}"
    for grupo, cat, per, items in bloques:
        primeras.append((grupo, cat, r, {CJ if i["canje"] else CP for i in items}))
        for i in items:
            celda(det, r, 1, grupo); celda(det, r, 2, cat); celda(det, r, 3, i["prenda"]); celda(det, r, 4, i["colores"])
            celda(det, r, 5, CJ if i["canje"] else CP)
            celda(det, r, 6, per, F_NUM, entrada=True); celda(det, r, 7, i["por"], F_NUM, entrada=True)
            celda(det, r, 8, f"=F{r}*G{r}", F_NUM)
            celda(det, r, 9, f"=INDEX(Precios!$B${p0}:$B${p1},MATCH(C{r},{rp},0))", F_PESOS)
            celda(det, r, 10, f"=INDEX(Precios!$D${p0}:$D${p1},MATCH(C{r},{rp},0))", F_PESOS)
            det.cell(r, 10).alignment = Alignment(horizontal="right")
            celda(det, r, 11, f'=IF(E{r}="{CJ}",I{r},J{r})', F_PESOS)
            celda(det, r, 12, f'=IF(E{r}="{CJ}",H{r}*K{r},0)', F_PESOS)
            celda(det, r, 13, f'=IF(E{r}="{CJ}",0,H{r}*K{r})', F_PESOS, negrita=True)
            celda(det, r, 14, f'=IF(E{r}="{CJ}",0,H{r}*(I{r}-J{r}))', F_PESOS)
            r += 1
    assert r - 1 == d1
    t_det = d1 + 1
    celda(det, t_det, 1, "Total")
    for col, fmt in ((8, F_NUM), (12, F_PESOS), (13, F_PESOS), (14, F_PESOS)):
        L = chr(64 + col)
        celda(det, t_det, col, f"=SUM({L}{d0}:{L}{d1})", fmt)
    resaltar(det, t_det, 14, NAVY, "FFFFFF")
    det.cell(t_det + 2, 1, "Celdas en azul: datos de entrada (personas y prendas por persona; los precios están en la hoja Precios). El resto se calcula con fórmulas.").font = fuente(size=9, italic=True, color="6E7280")
    for col, w in zip("ABCDEFGHIJKLMN", (30, 16, 32, 18, 19, 9, 9, 10, 12, 12, 12, 13, 14, 13)):
        det.column_dimensions[col].width = w
    det.freeze_panes = "D6"
    det.auto_filter.ref = f"A5:N{d1}"

    # Resumen
    titulo(res, "Propuesta final FEVOCHI, convenio 2027-2029", f"Selecciones Nacionales de Vóleibol. Playmaker SpA, {FECHA}")
    rd = lambda col: f"Detalle!${col}${d0}:${col}${d1}"
    cifras = [
        ("Valor del canje único (precio general)", f"=Detalle!L{t_det}", F_PESOS),
        ("Prendas en canje único", f'=SUMIFS({rd("H")},{rd("E")},"{CJ}")', F_NUM),
        ("Compra única de la federación (precio federación)", f"=Detalle!M{t_det}", F_PESOS),
        ("Prendas de compra", f'=SUMIFS({rd("H")},{rd("E")},"{CP}")', F_NUM),
        ("Compra, neto sin IVA", "=ROUND(B9/1.19,0)", F_PESOS),
        ("IVA de la compra", "=B9-B11", F_PESOS),
        ("Temporadas que cubren el canje y la compra", 2, F_NUM),
        ("Prendas en total, canje y compra", "=B8+B10", F_NUM),
        ("Descuento sobre la compra", f"=Detalle!N{t_det}", F_PESOS),
        ("Beneficio para la federación en el convenio", "=B7+B15", F_PESOS),
    ]
    res.cell(6, 1, "CIFRAS DEL CONVENIO").font = fuente(size=9, bold=True, color=ORO)
    for k, (et, v, fmt) in enumerate(cifras):
        celda(res, 7 + k, 1, et)
        celda(res, 7 + k, 2, v, fmt, entrada=isinstance(v, int), negrita=(k in (0, 9)))
    resaltar(res, 16, 2)
    res["B16"].number_format = F_PESOS
    # canje proporcional a las compras: relación y ejemplo
    res.cell(6, 9, "CANJE PROPORCIONAL A LAS COMPRAS").font = fuente(size=9, bold=True, color=ORO)
    celda(res, 7, 9, "Canje por cada $1.000.000 en compras")
    celda(res, 7, 11, "=ROUND(B7/B9*1000000,-2)", F_PESOS, negrita=True)
    cabecera_ej = ["Compra realizada (% de lo proyectado)", "Monto de la compra", "Canje que recibe la federación"]
    for c, t in enumerate(cabecera_ej, 9):
        x = res.cell(9, c, t)
        x.font, x.fill = fuente(size=9, bold=True, color="FFFFFF"), PatternFill("solid", fgColor=NAVY)
        x.alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if c == 9 else "center")
    res.row_dimensions[9].height = 30
    for k, pc in enumerate((1, 0.9, 0.75)):
        r = 10 + k
        celda(res, r, 9, pc, F_PCT, entrada=True)
        celda(res, r, 10, f"=ROUND($B$9*I{r},0)", F_PESOS)
        celda(res, r, 11, f"=ROUND($B$7*I{r},0)", F_PESOS, negrita=True)
    res.cell(14, 9, "Celdas en azul: cambia el porcentaje para ver otro caso.").font = fuente(size=9, italic=True, color="6E7280")
    for col, w in zip("HIJK", (3, 34, 18, 20)):
        res.column_dimensions[col].width = w
    h = 18
    cabecera(res, h, ["Grupo", "Detalle", "Condición", "Personas", "Prendas", "Valor canje", "Valor compra"])
    secciones = [
        ("CANJE ÚNICO, TEMPORADAS 2027-2028 Y 2028-2029", CJ),
        ("COMPRA ÚNICA A PRECIO FEDERACIÓN, TEMPORADAS 2027-2028 Y 2028-2029", CP),
    ]
    detalle_txt = {CJ: {"Cuerpo técnico": "Poleras de presentación", "Directorio y administración": "2 poleras de presentación y 1 polerón"},
                   CP: {"Cuerpo técnico": "Buzo, entrenamiento y shorts"}}
    r, subtotales = h + 1, {}
    for nombre, cj in secciones:
        res.cell(r, 1, nombre).font = fuente(size=9, bold=True, color=ORO)
        r += 1
        ini = r
        grupos = []
        for grupo, cat, fila, conds in primeras:
            if cj in conds:
                if grupos and grupos[-1][0] == grupo:
                    grupos[-1][2].append((cat, fila))
                else:
                    grupos.append((grupo, cat, [(cat, fila)]))
        for grupo, cat, filas in grupos:
            cats = [c for c, _f in filas]
            txt = detalle_txt[cj].get(cat) or (", ".join(cats[:-1]) + " y " + cats[-1] if len(cats) > 1 else cats[0])
            txt = txt if txt.startswith("U") else txt[0] + txt[1:].lower()
            celda(res, r, 1, grupo); celda(res, r, 2, txt); celda(res, r, 3, cj)
            celda(res, r, 4, "=" + "+".join(f"Detalle!F{f}" for _c, f in filas), F_NUM)
            for col, src in ((5, "H"), (6, "L"), (7, "M")):
                celda(res, r, col, f'=SUMIFS({rd(src)},{rd("A")},$A{r},{rd("E")},$C{r})', F_NUM if col == 5 else F_PESOS)
            r += 1
        celda(res, r, 1, "Total canje único" if cj == CJ else "Total compra única")
        for col in (4, 5, 6, 7):
            L = chr(64 + col)
            celda(res, r, col, f"=SUM({L}{ini}:{L}{r - 1})", F_NUM if col < 6 else F_PESOS)
        resaltar(res, r, 7)
        subtotales[cj] = r
        r += 2
    sc, sp = subtotales[CJ], subtotales[CP]
    celda(res, r, 1, "Total del convenio 2027-2029 (canje único y compra única)")
    celda(res, r, 5, f"=E{sc}+E{sp}", F_NUM); celda(res, r, 6, f"=F{sc}", F_PESOS); celda(res, r, 7, f"=G{sp}", F_PESOS)
    resaltar(res, r, 7, NAVY, "FFFFFF")
    res.cell(r + 2, 1, "Las cantidades corresponden a la proyección de la federación y se confirman antes de producir. Celda en azul: dato de entrada.").font = fuente(size=9, italic=True, color="6E7280")
    for col, w in zip("ABCDEFG", (46, 38, 20, 10, 10, 15, 17)):
        res.column_dimensions[col].width = w
    r_fin = r

    # Beneficios para la federación
    ben = wb.create_sheet("Beneficios", 1)
    titulo(ben, "Beneficios para la federación", "Valor a precio general, lo que paga la federación y su beneficio")
    rr = lambda col: f"Resumen!${col}${h + 1}:${col}${r_fin}"
    cabecera(ben, 5, ["Grupo", "Detalle", "Condición", "Personas", "Prendas", "Valor a precio general", "Paga la federación", "Beneficio para la federación"])
    r, sub_b = 6, {}
    for nombre, cj in (("1. CANJE: LA FEDERACIÓN LO RECIBE SIN COSTO", CJ), ("2. COMPRA: LA FEDERACIÓN PAGA PRECIO FEDERACIÓN", CP)):
        ben.cell(r, 1, nombre).font = fuente(size=9, bold=True, color=ORO)
        r += 1
        ini = r
        vistos = []
        for grupo, cat, _f, conds in primeras:
            if cj in conds and grupo not in vistos:
                vistos.append(grupo)
        for grupo in vistos:
            cat = next(c for g, c, _f, cs in primeras if g == grupo and cj in cs)
            if cat == "Cuerpo técnico":
                txt = "Poleras de presentación" if cj == CJ else "Buzo, entrenamiento y shorts"
            elif cat == "Directorio y administración":
                txt = "2 poleras de presentación y 1 polerón"
            else:
                txt = "Adultos" if cj == CJ else "Series menores y juveniles"
            celda(ben, r, 1, grupo); celda(ben, r, 2, txt); celda(ben, r, 3, cj)
            celda(ben, r, 4, f'=SUMIFS({rr("D")},{rr("A")},$A{r},{rr("C")},$C{r})', F_NUM)
            celda(ben, r, 5, f'=SUMIFS({rd("H")},{rd("A")},$A{r},{rd("E")},$C{r})', F_NUM)
            if cj == CJ:
                celda(ben, r, 6, f'=SUMIFS({rd("L")},{rd("A")},$A{r},{rd("E")},$C{r})', F_PESOS)
                celda(ben, r, 7, 0, F_PESOS)
            else:
                celda(ben, r, 6, f'=SUMIFS({rd("M")},{rd("A")},$A{r},{rd("E")},$C{r})+SUMIFS({rd("N")},{rd("A")},$A{r},{rd("E")},$C{r})', F_PESOS)
                celda(ben, r, 7, f'=SUMIFS({rd("M")},{rd("A")},$A{r},{rd("E")},$C{r})', F_PESOS)
            celda(ben, r, 8, f"=F{r}-G{r}", F_PESOS, negrita=True)
            r += 1
        celda(ben, r, 1, "Total canje" if cj == CJ else "Total compra")
        for col in range(4, 9):
            L = chr(64 + col)
            celda(ben, r, col, f"=SUM({L}{ini}:{L}{r - 1})", F_NUM if col < 6 else F_PESOS)
        resaltar(ben, r, 8)
        sub_b[cj] = r
        r += 2
    bc, bp = sub_b[CJ], sub_b[CP]
    celda(ben, r, 1, "Beneficio total para la federación")
    for col in range(5, 9):
        L = chr(64 + col)
        celda(ben, r, col, f"={L}{bc}+{L}{bp}", F_NUM if col < 6 else F_PESOS)
    resaltar(ben, r, 8, NAVY, "FFFFFF")
    t_b = r
    celda(ben, r + 1, 1, "Beneficio sobre el valor a precio general")
    celda(ben, r + 1, 8, f"=H{t_b}/F{t_b}", F_PCT, negrita=True)
    celda(ben, r + 2, 1, "Control: coincide con el beneficio de la hoja Resumen")
    celda(ben, r + 2, 8, f'=IF(H{t_b}=Resumen!B16,"Coincide","Revisar")')
    ben.cell(r + 2, 8).alignment = Alignment(horizontal="right")
    r += 5
    ben.cell(r, 1, "BENEFICIOS ADICIONALES (NO INCLUIDOS EN EL TOTAL)").font = fuente(size=9, bold=True, color=ORO)
    r += 1
    cabecera(ben, r, ["Beneficio", "Condición", "", "", "", "Dato del ejemplo", "Porcentaje o tope", "Resultado del ejemplo"])
    r += 1
    celda(ben, r, 1, "Participación en ventas nuevas"); celda(ben, r, 2, "Venta neta de un club presentado por la federación")
    celda(ben, r, 6, 2000000, F_PESOS, entrada=True); celda(ben, r, 7, COMISION, F_PCT, entrada=True)
    celda(ben, r, 8, f"=ROUND(F{r}*G{r},0)", F_PESOS, negrita=True)
    r += 1
    celda(ben, r, 1, "Descuento para árbitros federados"); celda(ben, r, 2, "Compra a precio general; resultado: lo que paga el árbitro")
    celda(ben, r, 6, 100000, F_PESOS, entrada=True); celda(ben, r, 7, f"=Precios!C{arb}", F_PCT)
    celda(ben, r, 8, f"=ROUND(F{r}*(1-G{r}),0)", F_PESOS, negrita=True)
    r += 1
    celda(ben, r, 1, "Aporte a actividades"); celda(ben, r, 2, "Tope anual en prendas a precio general; resultado: tope en el convenio")
    celda(ben, r, 6, "=Resumen!B13", F_NUM); celda(ben, r, 7, TOPE_ACTIVIDADES, F_PESOS, entrada=True)
    celda(ben, r, 8, f"=F{r}*G{r}", F_PESOS, negrita=True)
    ben.cell(r + 2, 1, "Celdas en azul: datos del ejemplo; cámbialos para ver otro caso. Valores con IVA incluido, salvo la participación, que se calcula sobre la venta neta.").font = fuente(size=9, italic=True, color="6E7280")
    for col, w in zip("ABCDEFGH", (34, 44, 20, 10, 10, 18, 17, 20)):
        ben.column_dimensions[col].width = w

    # Condiciones
    titulo(cond, "Respuesta a la contrapropuesta y condiciones", "Contrapropuesta de la federación del 23 de diciembre de 2026 y carta complementaria")
    cabecera(cond, 5, ["Tema", "Solicitud de la federación", "Propuesta final de Playmaker"])
    anchos = (30, 55, 65)
    alto = lambda txt, w: 13 * max(1, math.ceil(len(txt) / (w * 1.05)))
    r = 6
    for a, b, c in resp:
        a, b, c = sin_html(a), sin_html(b), sin_html(c)
        for col, v in enumerate((a, b, c), 1):
            x = celda(cond, r, col, v, negrita=(col == 1))
            x.alignment = Alignment(wrap_text=True, vertical="top")
        cond.row_dimensions[r].height = max(alto(b, anchos[1]), alto(c, anchos[2])) + 4
        r += 1
    r += 1
    cond.cell(r, 1, "CONDICIONES DEL CONVENIO").font = fuente(size=11, bold=True, color=NAVY)
    r += 1
    for tit, xs in condiciones:
        cond.cell(r, 1, tit.capitalize()).font = fuente(bold=True, color=ORO)
        for x in xs:
            cond.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
            celda(cond, r, 2, sin_html(x)).alignment = Alignment(wrap_text=True, vertical="top")
            cond.cell(r, 1).alignment = Alignment(vertical="top", wrap_text=True)
            cond.row_dimensions[r].height = alto(sin_html(x), anchos[1] + anchos[2]) + 4
            r += 1
        r += 1
    for col, w in zip("ABC", anchos):
        cond.column_dimensions[col].width = w

    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.title, wb.properties.creator = "Propuesta final FEVOCHI 2027-2029", "Playmaker SpA"
    wb.save(XLSX)
    if RECALC.exists():
        out = subprocess.run(["python3", str(RECALC), str(XLSX), "90"], capture_output=True, text=True)
        print("  recálculo:", out.stdout.strip().replace("\n", " ")[:300])


def main():
    precios, selecciones, cuerpos, directorio = datos()
    adultos = [b for _t, bs in selecciones for b in bs if b[2]]
    menores = [b for _t, bs in selecciones for b in bs if not b[2]]
    s_ad, s_dir, s_men = sumas(adultos), sumas(directorio), sumas(menores)
    todo = sumas(adultos + directorio + menores + cuerpos)
    canje, compra = todo["canje"], todo["compra"]
    ahorro_conv, compra_conv = todo["ahorro"], compra  # la compra, como el canje, es única para las dos temporadas
    beneficio = canje + ahorro_conv  # canje único más el descuento sobre la compra única
    todos = adultos + directorio + menores + cuerpos
    u_canje = sum(i["unidades"] for b in todos for i in b[3] if i["canje"])
    u_compra = sum(i["unidades"] for b in todos for i in b[3] if not i["canje"])
    parte = lambda bs, cj: [(b[0], b[1], cj, [i for i in b[3] if i["canje"] == cj]) for b in bs]
    ct_canje, ct_compra = parte(cuerpos, True), parte(cuerpos, False)
    s_ctc, s_ctv = sumas(ct_canje), sumas(ct_compra)
    neto = round(compra / 1.19)
    paginas = []
    li_ = lambda xs: "<ul class=\"puntos\">" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"

    nom = {"SELECCIÓN MASCULINA PISO": "Masculina de piso", "SELECCIÓN FEMENINA PISO": "Femenina de piso",
           "SELECCIÓN MASCULINA VÓLEIBOL PLAYA": "Masculina de playa", "SELECCIÓN FEMENINA VÓLEIBOL PLAYA": "Femenina de playa"}
    # 1. portada
    paginas.append(f"""<section class="page portada">
  <div class="logos"><img class="pm" src="../_recursos/playmaker_logo_horizontal_blanco.png" alt="Playmaker"><i></i>
    <img class="fev" src="logo_fevochi.png" alt="Federación de Vóleibol de Chile"></div>
  <div class="kicker">PROPUESTA FINAL, CONVENIO 2027-2029</div>
  <h1>Selecciones Nacionales<br>de Vóleibol</h1>
  <p class="sub">Respuesta a la contrapropuesta de la Federación de Vóleibol de Chile del 23 de diciembre de 2026 y a su carta complementaria</p>
  <div class="regla"></div>
  <div class="ligas"><div><b>{num(u_canje)}</b><span>prendas en canje único</span></div><div><b>{num(u_compra)}</b><span>prendas de compra</span></div><div><b>{pesos(beneficio)}</b><span>beneficio del convenio</span></div></div>
  <div class="firma"><small>PRESENTADA POR</small><b>Sean Duarte</b><span>Gerente General, Playmaker SpA</span><span>sduarte@playmaker.cl, +56 9 3928 3323</span><span>{FECHA}</span></div>
  {pie(1)}
</section>""")

    # 2. índice
    titulo_sel = lambda t: f"Selección {nom[t].lower().replace('de playa', 'de vóleibol playa')}"
    indice = [
        ("Propuesta final", "Respuesta punto por punto a la contrapropuesta de la federación y cifras principales."),
        ("Beneficios para la federación", f"De dónde sale el beneficio de {pesos(beneficio)} y cómo se calcula."),
        ("Beneficios adicionales", "Ventas nuevas, árbitros y actividades, con ejemplos. Preguntas frecuentes."),
        ("Valorización del convenio", "Canje único y compra única por grupo: personas, prendas y valores."),
        ("Un canje que acompaña a la compra", "Canje proporcional a la compra, con un ejemplo simple."),
        ("Precios por prenda", "Precio general, precio federación y precio para árbitros, con las unidades del canje y de la compra."),
    ] + [(titulo_sel(t), "Detalle por categoría y prenda.") for t, _bs in selecciones] + [
        ("Cuerpos técnicos, directorio y administración", "Detalle del canje y de la compra de cada grupo."),
        ("Condiciones del convenio", "Participación en ventas, árbitros, actividades, canje único, compra y contrapartidas de la federación."),
        ("De la propuesta a la cancha", "Próximos pasos: reunión de trabajo, aceptación, firma, diseños y tallas, producción y entrega."),
    ]
    filas_ind = "".join(f'<a href="#p{k}"><em>{k:02d}</em><div><b>{t}</b><p>{d}</p></div></a>' for k, (t, d) in enumerate(indice, 3))
    paginas.append(f"""<section class="page">
  {cab("ÍNDICE")}
  <h1>Índice</h1>
  <p class="intro">Respuesta a la contrapropuesta de la Federación de Vóleibol de Chile del 23 de diciembre de 2026 y a su carta complementaria.</p>
  <div class="indice">{filas_ind}</div>
  {pie(2)}
</section>""")

    # 3. respuesta punto por punto
    resp = [
        ("Selecciones adultas", "Canje del 100%: 3 camisetas, 2 shorts o calzas, 2 poleras de presentación, 3 poleras "
         "de entrenamiento y 1 buzo por deportista.",
         f"<b>Aceptado,</b> en un canje único para las dos temporadas: esas 11 prendas para las 4 selecciones adultas, "
         f"{num(s_ad['personas'])} deportistas y {num(s_ad['unidades'])} prendas."),
        ("Directorio y equipo administrativo", "2 poleras de presentación y 1 polerón institucional por persona, para "
         f"{num(s_dir['personas'])} personas.", f"<b>Aceptado,</b> dentro del canje único: {num(s_dir['unidades'])} prendas."),
        ("Selecciones menores y juveniles", "Compra directa a valores preferenciales (carta complementaria).",
         "<b>Precio federación:</b> 15% de descuento sobre el precio general, y 20% en poleras de entrenamiento."),
        ("Cuerpos técnicos", "Canje del 100%: 3 poleras de entrenamiento, 3 de presentación, 3 shorts y 1 buzo por "
         "persona.", f"<b>Canje de las 3 poleras de presentación</b> por persona, dentro del canje único "
         f"({num(s_ctc['unidades'])} prendas). El buzo, las poleras de entrenamiento y los shorts se compran a "
         "<b>precio federación</b>."),
        ("Comisión sobre ventas", "8% sobre las ventas en asociaciones, clubes afiliados y tiendas en eventos de la "
         "federación.", f"<b>{pct(COMISION)} de la venta neta</b> de cada venta nueva que nazca de la gestión de la "
         "federación: asociaciones y clubes que nos presente, stands en sus eventos y ventas online con su código "
         f"(página {10 + len(selecciones)})."),
        ("Árbitros federados", "50% de descuento en su indumentaria oficial.",
         f"<b>{pct(DESC_ARB)} de descuento</b> sobre el precio general en toda su indumentaria."),
        ("Actividades de la federación", "Participación en eventos solidarios, ayuda a deportistas y otras actividades.",
         f"<b>Hasta {pesos(TOPE_ACTIVIDADES)} al año</b> en prendas, valorizadas a precio general."),
        ("Vigencia", "Dos años, de enero de 2027 al 1 de enero de 2029.", "<b>Aceptado:</b> temporadas 2027-2028 y 2028-2029, con un canje único y una compra única, y el canje proporcional a la compra."),
    ]
    filas = "".join(f'<tr><td>{a}</td><td>{b}</td><td class="ok">{c}</td></tr>' for a, b, c in resp)
    paginas.append(f"""<section class="page">
  {cab("RESPUESTA A LA CONTRAPROPUESTA")}
  <h1>Propuesta final</h1>
  <p class="intro">Para Playmaker, vestir a la Selección Chilena de Vóleibol es un hito y un orgullo, y queremos hacerlo con una alianza de largo plazo, buena para ambas partes. Agradecemos la contrapropuesta del 23 de diciembre y la carta en que la federación confirma la compra directa de la indumentaria de sus selecciones menores y juveniles. Recogemos sus solicitudes en esta propuesta final: aceptamos en canje, en los términos pedidos, la indumentaria de las selecciones adultas, el directorio y el equipo administrativo, y sumamos las poleras de presentación de los cuerpos técnicos. El canje y la compra son únicos para las temporadas 2027-2028 y 2029-2029, y el canje es proporcional a la compra de la federación (página 7). El detalle de los beneficios para la federación está en las páginas 4 y 5.</p>
  <div class="cifras">
    <div><small>VALOR DEL CANJE</small><b>{pesos(canje)}</b><span>único para las temporadas 2027-2028 y 2028-2029, a precio general</span></div>
    <div><small>PRENDAS EN CANJE</small><b>{num(u_canje)}</b><span>adultos, directorio, administración y presentación de cuerpos técnicos</span></div>
    <div><small>COMPRA DE LA FEDERACIÓN</small><b>{pesos(compra)}</b><span>compra única de series menores y cuerpos técnicos, a precio federación</span></div>
    <div><small>BENEFICIO TOTAL</small><b>{pesos(beneficio)}</b><span>en el convenio: canje más descuento sobre la compra (página 4)</span></div>
  </div>
  <h2>PUNTO POR PUNTO</h2>
  <table class="tabla resp"><tr><th>TEMA</th><th>SOLICITUD DE LA FEDERACIÓN</th><th>PROPUESTA FINAL DE PLAYMAKER</th></tr>{filas}</table>
  {pie(3)}
</section>""")

    # 3. beneficios para la federación
    valor_total = canje + compra + ahorro_conv  # todo a precio general
    def fb(nombre, s, cj, sub=False):
        general = s["canje"] if cj else s["compra"] + s["ahorro"]
        paga = 0 if cj else s["compra"]
        clase = ' class="sub"' if sub else ""
        return (f'<tr{clase}><td>{nombre}</td><td class="n">{num(s["personas"])}</td><td class="n">{num(s["unidades"])}</td>'
                f'<td class="n">{pesos(general)}</td><td class="n">{"Sin costo" if cj else pesos(paga)}</td>'
                f'<td class="canje">{pesos(general - paga)}</td></tr>')
    sec6 = lambda t: f'<tr class="sec"><td colspan="6">{t}</td></tr>'
    fb_filas = [sec6("1. CANJE: LA FEDERACIÓN LO RECIBE SIN COSTO")]
    fb_filas += [fb(f"Selección {nom[t].lower()}, adultos", sumas([b for b in bs if b[2]]), True) for t, bs in selecciones]
    fb_filas.append(fb("Cuerpos técnicos, presentación", s_ctc, True))
    fb_filas += [fb(n_, sumas([b]), True) for n_, b in zip([d[0] for d in DIRECTORIO], directorio)]
    fb_filas.append(fb("Total canje", sumas(adultos + ct_canje + directorio), True, True))
    fb_filas.append(sec6("2. COMPRA: LA FEDERACIÓN PAGA PRECIO FEDERACIÓN"))
    fb_filas += [fb(f"Selección {nom[t].lower()}, menores", sumas([b for b in bs if not b[2]]), False) for t, bs in selecciones]
    fb_filas.append(fb("Cuerpos técnicos, buzo, entrenamiento y shorts", s_ctv, False))
    fb_filas.append(fb("Total compra", sumas(menores + ct_compra), False, True))
    fb_filas.append(f'<tr class="total"><td>BENEFICIO TOTAL PARA LA FEDERACIÓN</td><td class="n"></td><td class="n">{num(u_canje + u_compra)}</td>'
                    f'<td class="n">{pesos(valor_total)}</td><td class="n">{pesos(compra)}</td><td class="n">{pesos(beneficio)}</td></tr>')
    paginas.append(f"""<section class="page ben-pag">
  {cab("BENEFICIOS PARA LA FEDERACIÓN")}
  <h1>Beneficios para la federación</h1>
  <p class="intro">Queremos que la federación tenga total claridad sobre lo que recibe. Con el canje y la compra recibe {num(u_canje + u_compra)} prendas que, a precio general, valen {pesos(valor_total)}, y paga solo la compra, a precio federación: {pesos(compra)}. La diferencia, {pesos(beneficio)}, es su beneficio en el convenio.</p>
  <div class="cifras">
    <div><small>VALOR A PRECIO GENERAL</small><b>{pesos(valor_total)}</b><span>{num(u_canje + u_compra)} prendas del canje y de la compra</span></div>
    <div><small>PAGA LA FEDERACIÓN</small><b>{pesos(compra)}</b><span>solo la compra, a precio federación</span></div>
    <div><small>BENEFICIO TOTAL</small><b>{pesos(beneficio)}</b><span>el {pct(beneficio / valor_total)} del valor a precio general</span></div>
    <div><small>ADEMÁS, HASTA</small><b>{pesos(2 * TOPE_ACTIVIDADES)}</b><span>para actividades, más el {pct(COMISION)} de ventas nuevas y el {pct(DESC_ARB)} para árbitros (página 5)</span></div>
  </div>
  <h2>DE DÓNDE SALE EL BENEFICIO</h2>
  <table class="tabla val ben"><tr><th>GRUPO</th><th class="n">PERSONAS</th><th class="n">PRENDAS</th><th class="n">VALOR A PRECIO GENERAL</th><th class="n">PAGA LA FEDERACIÓN</th><th class="n">BENEFICIO</th></tr>{"".join(fb_filas)}</table>
  <h2>CÓMO SE CALCULA</h2>
  {li_([f"<b>Canje, {pesos(canje)}.</b> La federación recibe {num(u_canje)} prendas sin costo. Su valor es lo que costarían a precio general, el precio de lista de cada prenda.",
        f"<b>Descuento en la compra, {pesos(ahorro_conv)}.</b> Las {num(u_compra)} prendas de la compra valen {pesos(compra + ahorro_conv)} a precio general. A precio federación, con 15% de descuento y 20% en las poleras de entrenamiento, la federación paga {pesos(compra)}.",
        f"<b>Beneficio total, {pesos(beneficio)}.</b> Los {pesos(canje)} del canje más los {pesos(ahorro_conv)} de descuento. Valores con IVA incluido; precios por prenda en la página 8 y detalle por selección en las páginas 9 a 13."])}
  {pie(4)}
</section>""")

    # 4. beneficios adicionales y preguntas frecuentes
    venta_ej, compra_arb = 2000000, 100000
    preguntas = [
        ("¿El canje tiene algún costo para la federación?",
         f"No. La federación recibe las {num(u_canje)} prendas del canje sin costo. Los {pesos(canje)} son su valor a precio general, la referencia para medir el beneficio."),
        ("¿Qué diferencia hay entre el precio general y el precio federación?",
         "El precio general es el precio de lista de cada prenda. El precio federación es el que paga la federación en su compra: 15% menos, y 20% menos en las poleras de entrenamiento (página 8)."),
        ("¿Qué pasa si la federación compra menos de lo proyectado?",
         f"El canje se ajusta en la misma proporción. Si compra el 90%, recibe el 90% del canje: {pesos(round(canje * 0.9))} (página 7)."),
        ("¿Cuándo se entregan las prendas del canje?",
         "Por partes, según el calendario de competencias de la federación, para que cada selección tenga su indumentaria a tiempo."),
        ("¿Qué ventas generan la participación del 5%?",
         "Las ventas nuevas que nazcan de la gestión de la federación. No incluye las compras propias de la federación ni las prendas del canje (página 14)."),
        ("¿Cómo recibe la federación su participación?",
         "Cada trimestre enviamos un informe con las ventas pagadas. La federación la recibe en dinero, contra factura, o en indumentaria valorizada a precio general."),
        ("¿Los valores incluyen IVA?", "Sí. Todos los valores de esta propuesta incluyen IVA, salvo la participación del 5%, que se calcula sobre la venta neta."),
    ]
    faq = "".join(f'<tr><td class="b">{q}</td><td>{a}</td></tr>' for q, a in preguntas)
    paginas.append(f"""<section class="page">
  {cab("BENEFICIOS PARA LA FEDERACIÓN")}
  <h1>Beneficios adicionales</h1>
  <p class="intro">Además del canje y del descuento, el convenio suma beneficios que crecen con la actividad de la federación. No están incluidos en los {pesos(beneficio)} de la página 4, porque su monto depende de cada temporada.</p>
  <div class="pilares">
    <div><em>{pct(COMISION)}</em><b>Participación en ventas nuevas</b><p>De la venta neta de cada venta nueva que nazca de la gestión de la federación: asociaciones y clubes que nos presente, stands en sus eventos y ventas online con su código.</p><span>EJEMPLO: SI UN CLUB QUE NOS PRESENTA COMPRA {pesos(venta_ej)} NETO, LA FEDERACIÓN RECIBE {pesos(round(venta_ej * COMISION))}</span></div>
    <div><em>{pct(DESC_ARB)}</em><b>Descuento para árbitros federados</b><p>Sobre el precio general en toda su indumentaria, en compra directa a Playmaker o a través de la federación, con la acreditación de árbitro vigente.</p><span>EJEMPLO: UNA COMPRA DE {pesos(compra_arb)} A PRECIO GENERAL QUEDA EN {pesos(round(compra_arb * (1 - DESC_ARB)))}</span></div>
    <div><em>{pesos(TOPE_ACTIVIDADES)}</em><b>Aporte a actividades</b><p>Hasta {pesos(TOPE_ACTIVIDADES)} al año en prendas, valorizadas a precio general, para eventos solidarios, apoyo a deportistas y otras actividades de la federación.</p><span>HASTA {pesos(2 * TOPE_ACTIVIDADES)} EN LAS TEMPORADAS 2027-2028 Y 2028-2029</span></div>
  </div>
  <h2>TAMBIÉN INCLUIDO EN EL CONVENIO</h2>
  {li_(["Diseños propios para las selecciones, con los diseños y colores aprobados por la federación antes de producir.",
        "Confección en planta propia en Santiago y entregas por selección, según el calendario de competencias.",
        "Mismo precio para todas las tallas."])}
  <h2>PREGUNTAS FRECUENTES</h2>
  <table class="tabla faq"><tr><th>PREGUNTA</th><th>RESPUESTA</th></tr>{faq}</table>
  {pie(5)}
</section>""")

    # 3. valorización por grupo
    def fila(nombre, s, sub=False):
        clase = ' class="sub"' if sub else ""
        return (f'<tr{clase}><td>{nombre}</td><td class="n">{num(s["personas"])}</td><td class="n">{num(s["unidades"])}</td>'
                f'<td class="canje">{pesos(s["canje"]) if s["canje"] else ""}</td>'
                f'<td class="n b">{pesos(s["compra"]) if s["compra"] else ""}</td></tr>')
    sec = lambda t: f'<tr class="sec"><td colspan="5">{t}</td></tr>'
    filas = [sec("CANJE ÚNICO, TEMPORADAS 2027-2028 Y 2028-2029")]
    filas += [fila(f"Selección {nom[t].lower()}, adultos", sumas([b for b in bs if b[2]])) for t, bs in selecciones]
    filas += [fila(f"Cuerpo técnico {b[0].lower()}, poleras de presentación", sumas([b])) for b in ct_canje]
    filas += [fila(f"{n}", sumas([b])) for n, b in zip([d[0] for d in DIRECTORIO], directorio)]
    filas.append(fila("Total canje", sumas(adultos + ct_canje + directorio), True))
    filas.append(sec("COMPRA ÚNICA A PRECIO FEDERACIÓN: SERIES MENORES Y JUVENILES"))
    def cats(bs):
        nombres = [b[0] if b[0].startswith("U") else b[0].lower() for b in bs if not b[2]]
        return ", ".join(nombres[:-1]) + " y " + nombres[-1] if len(nombres) > 1 else nombres[0]
    filas += [fila(f"Selección {nom[t].lower()}, {cats(bs)}", sumas([b for b in bs if not b[2]])) for t, bs in selecciones]
    filas.append(fila("Total series menores y juveniles", s_men, True))
    filas.append(sec("COMPRA ÚNICA A PRECIO FEDERACIÓN: CUERPOS TÉCNICOS"))
    filas += [fila(f"Cuerpo técnico {b[0].lower()}, buzo, entrenamiento y shorts", sumas([b])) for b in ct_compra]
    filas.append(fila("Total cuerpos técnicos", s_ctv, True))
    filas.append(fila("Total compra única", sumas(menores + ct_compra), True))
    filas.append(f'<tr class="total"><td>TOTAL DEL CONVENIO 2027-2029</td><td class="n"></td>'
                 f'<td class="n">{num(u_canje + u_compra)}</td><td class="n">{pesos(canje)}</td><td class="n">{pesos(compra_conv)}</td></tr>')
    paginas.append(f"""<section class="page">
  {cab("VALORIZACIÓN DEL CONVENIO")}
  <h1>Valorización del convenio</h1>
  <p class="intro">Las selecciones adultas, el directorio y el equipo administrativo reciben su indumentaria en un canje único para las dos temporadas, valorizado a precio general, y los cuerpos técnicos sus poleras de presentación. Las series menores y juveniles, y el resto de la indumentaria de los cuerpos técnicos, se compran a precio federación, en una compra única para las dos temporadas. Las cantidades corresponden a la proyección de la federación.</p>
  <table class="tabla val res"><tr><th>GRUPO</th><th class="n">PERSONAS</th><th class="n">PRENDAS</th><th class="n">VALOR CANJE</th><th class="n">VALOR COMPRA</th></tr>{"".join(filas)}</table>
  <p class="leyenda">Valores en pesos chilenos con IVA incluido. La compra suma {pesos(neto)} neto más {pesos(compra - neto)} de IVA. Beneficio total para la federación en el convenio: {pesos(beneficio)}, que suma el canje ({pesos(canje)}) y el descuento sobre la compra ({pesos(ahorro_conv)}).</p>
  {pie(6)}
</section>""")

    # 6. canje proporcional a las compras
    relacion = round(canje / compra_conv * 1000000, -2)
    ejemplos = "".join(
        f'<tr><td>{pct(x)} de lo proyectado</td><td class="n">{pesos(round(compra_conv * x))}</td>'
        f'<td class="canje">{pesos(round(canje * x))}</td><td>{pct(x)} del canje</td></tr>' for x in (1, 0.9, 0.75))
    paginas.append(f"""<section class="page">
  {cab("CANJE Y COMPRA")}
  <h1>Un canje que acompaña a la compra</h1>
  <p class="intro">Vestir a la Selección Chilena es un hito para Playmaker, y queremos que esta alianza sea sostenible para ambas partes durante las temporadas 2027-2028 y 2028-2029. Por eso, el canje y la compra de la federación se planificaron juntos: el canje de {pesos(canje)} es posible gracias a la compra proyectada de las series menores y juveniles y de los cuerpos técnicos, de {pesos(compra_conv)}, también única para las dos temporadas. Así, el canje es proporcional a esa compra.</p>
  <div class="cifras">
    <div><small>CANJE ÚNICO</small><b>{pesos(canje)}</b><span>temporadas 2027-2028 y 2028-2029, a precio general</span></div>
    <div><small>COMPRA PROYECTADA</small><b>{pesos(compra_conv)}</b><span>compra única, a precio federación</span></div>
    <div><small>RELACIÓN</small><b>{pesos(relacion)}</b><span>en canje por cada $1.000.000 de compra</span></div>
    <div><small>PRENDAS EN CANJE</small><b>{num(u_canje)}</b><span>para selecciones adultas, directorio, administración y cuerpos técnicos</span></div>
  </div>
  <h2>UN EJEMPLO SIMPLE</h2>
  <p class="intro">Si la federación compra el 100% de lo proyectado, recibe el 100% del canje. Si compra el 90%, recibe el 90% del canje: {pesos(round(canje * 0.9))} en lugar de {pesos(canje)}. Siempre en la misma proporción.</p>
  <table class="tabla val"><tr><th>COMPRA DE LA FEDERACIÓN</th><th class="n">MONTO DE LA COMPRA</th><th class="n">CANJE QUE RECIBE</th><th>PROPORCIÓN</th></tr>{ejemplos}</table>
  <h2>CÓMO SE APLICA</h2>
  {li_(["El canje se entrega por partes, según el calendario de competencias que acordemos con la federación, para que cada selección tenga su indumentaria a tiempo.",
        "Antes de la última entrega del canje revisamos juntos la compra realizada. Si alcanza lo proyectado, el canje se entrega completo; si es menor, esa última entrega se ajusta en la misma proporción.",
        "Las cantidades proyectadas se confirman con la federación antes de producir, para que el canje y la compra partan de una base acordada por ambas partes."])}
  {pie(7)}
</section>""")

    # 7. precios por prenda
    uso = {}
    for b in adultos + directorio + menores + cuerpos:
        for i in b[3]:
            u = uso.setdefault(i["prenda"], {"canje": 0, "compra": 0})
            u["canje" if i["canje"] else "compra"] += i["unidades"]
    filas = []
    for p in precios + [{"prenda": POLERON[0], "publico": POLERON[1], "descuento": None, "federacion": None}]:
        u = uso.get(p["prenda"])
        if not u:
            continue
        fed = f'{pesos(p["federacion"])} <span class="suave">({pct(p["descuento"])})</span>' if p["federacion"] else "Solo canje"
        arb = pesos(round(p["publico"] * (1 - DESC_ARB))) if p["federacion"] else ""
        filas.append(f'<tr><td>{p["prenda"]}</td><td class="n">{pesos(p["publico"])}</td><td class="n b">{fed}</td><td class="n">{arb}</td>'
                     f'<td class="canje">{num(u["canje"]) if u["canje"] else ""}</td><td class="n b">{num(u["compra"]) if u["compra"] else ""}</td></tr>')
    filas.append(f'<tr class="total"><td colspan="4">TOTAL</td><td class="n">{num(u_canje)}</td><td class="n">{num(u_compra)}</td></tr>')
    paginas.append(f"""<section class="page">
  {cab("PRECIOS POR PRENDA")}
  <h1>Precios por prenda</h1>
  <p class="intro">El precio general valoriza el canje. El precio federación es el que pagan las series menores y juveniles y los cuerpos técnicos. Los árbitros federados compran con {pct(DESC_ARB)} de descuento sobre el precio general.</p>
  <table class="tabla val precios"><tr><th>PRENDA</th><th class="n">PRECIO GENERAL</th><th class="n">PRECIO FEDERACIÓN</th><th class="n">PRECIO ÁRBITROS</th><th class="n">UNIDADES EN CANJE ÚNICO</th><th class="n">UNIDADES DE COMPRA</th></tr>{"".join(filas)}</table>
  <p class="leyenda">Precios unitarios en pesos chilenos con IVA incluido. Mismo precio para todas las tallas.</p>
  <div class="nota-caja"><b>CONDICIONES DE LA PROPUESTA</b>El convenio es por dos temporadas, 2027-2028 y 2028-2029. El canje y la compra de las series menores y juveniles y de los cuerpos técnicos son únicos para las dos temporadas, y el canje es proporcional a la compra. Las cantidades, colores y diseños se confirman con la federación antes de producir, y el valor final se ajusta a las cantidades confirmadas. En las prendas de canje que pasan de 3 a 2 unidades, los colores se definen con la federación.</div>
  {pie(8)}
</section>""")

    # 8 a 11: detalle por selección; 12: cuerpos técnicos y directorio
    n = 9
    for titulo, bloques in selecciones:
        persona = "jugador" if "MASCULINA" in titulo else "jugadora"
        paginas.append(f"""<section class="page detalle">
  {cab("DETALLE POR SELECCIÓN")}
  <h1>Selección {nom[titulo].lower().replace("de playa", "de vóleibol playa")}</h1>
  {tabla_detalle(bloques, persona)}
  <p class="leyenda">Canje único para el convenio, valorizado a precio general. Las demás categorías compran a precio federación, en una compra única para las dos temporadas. Valores con IVA incluido.</p>
  {pie(n)}
</section>""")
        n += 1
    cuerpo = "".join(f'<h2>CUERPO TÉCNICO {b[0].upper()} ({num(b[1])} PERSONAS)</h2>' + tabla_detalle([b], "persona", False)
                     for b in cuerpos)
    dire = "".join(f'<h2>{b[0].upper()} ({num(b[1])} PERSONAS), EN CANJE ÚNICO</h2>' + tabla_detalle([b], "persona", False)
                   for b in directorio)
    paginas.append(f"""<section class="page detalle">
  {cab("DETALLE POR GRUPO")}
  <h1>Cuerpos técnicos, directorio y administración</h1>
  {cuerpo}{dire}
  <p class="leyenda">Cuerpos técnicos: canje único de las poleras de presentación, valorizado a precio general; el resto se compra a precio federación. Directorio y equipo administrativo: canje único para el convenio, valorizado a precio general. Valores con IVA incluido.</p>
  {pie(n)}
</section>""")
    n += 1

    # condiciones comerciales
    condiciones = [
        ("PARTICIPACIÓN EN LAS VENTAS QUE IMPULSE LA FEDERACIÓN", [
            f"Queremos crecer junto a la federación. Por eso, cada venta nueva que nazca de su gestión le reporta un <b>{pct(COMISION)} de la venta neta</b>, sin IVA, desde la firma del convenio.",
            "Son ventas impulsadas por la federación las que se generan en las asociaciones y clubes afiliados que nos presente, en los stands de sus eventos y en la tienda online con su código o enlace propio.",
            "Para que ninguna venta quede fuera, llevaremos juntos un registro simple de las asociaciones y clubes que la federación nos presente.",
            "Cada trimestre enviaremos un informe con las ventas pagadas del período y el monto que corresponde a la federación, que puede recibir en dinero, contra factura, o en indumentaria valorizada a precio general.",
            "Este beneficio considera las ventas nuevas: no incluye las compras propias de la federación (series menores y juveniles, cuerpos técnicos y árbitros), las prendas del canje ni a los clientes con los que Playmaker ya trabaja."]),
        ("ÁRBITROS FEDERADOS", [
            f"{pct(DESC_ARB)} de descuento sobre el precio general en toda su indumentaria.",
            "Compra directa a Playmaker o a través de la federación, con la acreditación de árbitro vigente."]),
        ("ACTIVIDADES DE LA FEDERACIÓN", [
            f"Hasta {pesos(TOPE_ACTIVIDADES)} al año en prendas, valorizadas a precio general, para eventos solidarios, apoyo a deportistas y otras actividades de la federación.",
            "Cada actividad se acuerda por escrito con anticipación."]),
        ("CANJE ÚNICO", [
            f"Un solo canje para las temporadas 2027-2028 y 2028-2029: {num(u_canje)} prendas para las selecciones adultas, el directorio, el equipo administrativo y las poleras de presentación de los cuerpos técnicos, valorizadas en {pesos(canje)} a precio general.",
            "Las entregas se coordinan con la federación según su calendario de competencias.",
            "El canje es proporcional a la compra de la federación indicada en esta propuesta, como se explica con un ejemplo en la página 7."]),
        ("COMPRA A PRECIO FEDERACIÓN", [
            "Compra directa a Playmaker, a precio federación, de la indumentaria indicada en esta propuesta, en una compra única para las temporadas 2027-2028 y 2028-2029: la de las series menores y juveniles, y el buzo, las poleras de entrenamiento y los shorts de los cuerpos técnicos."]),
        ("CONTRAPARTIDAS DE LA FEDERACIÓN", [
            "Playmaker como proveedor oficial y exclusivo de indumentaria de las selecciones nacionales de piso y playa durante el convenio.",
            "Logo de Playmaker en los uniformes de juego, entrenamiento y presentación de las selecciones.",
            "Presencia de marca en las competencias que organice la federación, con espacio para stand sin costo.",
            "Activaciones y publicaciones en las redes sociales de la federación, y uso de la imagen de las selecciones en la comunicación de Playmaker.",
            "Presentación formal de Playmaker a las asociaciones y clubes afiliados."]),
    ]
    li = lambda xs: "<ul class=\"puntos\">" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    cuerpo_cond = "".join(f"<h2>{t}</h2>{li(xs)}" for t, xs in condiciones)
    paginas.append(f"""<section class="page cond">
  {cab("CONDICIONES COMERCIALES")}
  <h1>Condiciones del convenio</h1>
  {cuerpo_cond}
  {pie(n)}
</section>""")
    n += 1

    # cierre
    paginas.append(f"""<section class="page portada cierre">
  <div class="kicker">PRÓXIMOS PASOS</div>
  <h1>De la propuesta a la cancha</h1>
  <p class="sub">Vestir a la Selección Chilena es un hito para Playmaker. Queremos que Chile entre a cada cancha con una identidad propia, diseñada y fabricada en Chile.</p>
  <div class="pasos-cierre">
    <div><em>01</em><div><b>Reunión de trabajo</b><p>Nos reunimos con la federación, según su disponibilidad, para revisar juntos esta propuesta, precisar las cantidades por plantel y acordar los detalles operativos.</p></div></div>
    <div><em>02</em><div><b>Aceptación de la propuesta</b><p>La federación confirma esta propuesta final, las cantidades del canje y de la compra.</p></div></div>
    <div><em>03</em><div><b>Firma del convenio</b><p>Las condiciones de esta propuesta se formalizan en un convenio firmado por ambas partes.</p></div></div>
    <div><em>04</em><div><b>Diseños y tallas</b><p>Playmaker presenta los diseños y colores para su aprobación, y la federación entrega la curva de tallas por categoría.</p></div></div>
    <div><em>05</em><div><b>Producción y entrega</b><p>Confección en planta propia en Santiago y entrega por selección, según el calendario de competencias.</p></div></div>
  </div>
  <p class="lema">"Un club, una familia."</p>
  <div class="firma"><b>Sean Duarte</b><span>Gerente General, Playmaker SpA</span><span>sduarte@playmaker.cl, +56 9 3928 3323, www.playmaker.cl</span></div>
  {pie(n)}
</section>""")

    css = (DIR / "estilo_valorizacion.css").read_text(encoding="utf-8")
    HTML.write_text(f"""<!doctype html>
<!-- Generado por generar_propuesta_final.py: no editar a mano. -->
<html lang="es"><head><meta charset="utf-8"><title>Propuesta final FEVOCHI 2027-2029 | Playmaker</title>
<style>
{css}{CSS_EXTRA}</style></head><body>
{chr(10).join(p.replace('<section class="page', f'<section id="p{k}" class="page', 1) for k, p in enumerate(paginas, 1))}
</body></html>
""", encoding="utf-8")
    PDF.parent.mkdir(exist_ok=True)
    subprocess.run(["bash", str(DIR.parent / "html_a_pdf.sh"), str(HTML), str(PDF)], check=True, stdout=subprocess.DEVNULL)
    print(f"OK  {PDF.name}  ({n} páginas)")
    excel(precios, selecciones, cuerpos, directorio, nom, resp, condiciones)
    print(f"OK  {XLSX.name}")
    for k, s in (("adultos", s_ad), ("directorio", s_dir), ("menores", s_men), ("ct canje", s_ctc), ("ct compra", s_ctv), ("total", todo)):
        print(f"  {k:10} personas {s['personas']:4} prendas {s['unidades']:5} canje {s['canje']:>11,} compra {s['compra']:>11,} ahorro {s['ahorro']:>11,}")
    print(f"  beneficio convenio {beneficio:,}  neto compra {neto:,}  compra convenio {compra_conv:,}")


if __name__ == "__main__":
    main()
