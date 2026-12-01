"""Exporta a datos_ppt.json lo que va en la presentación para el club (sin costos, márgenes ni supuestos internos).

Uso:
    python3 propuestas/stade-francais-2027/exportar_datos_ppt.py
    node propuestas/stade-francais-2027/generar_ppt.js

Lee Propuesta_Comercial_Stade_Francais_2027.xlsm ya recalculada (valores guardados) y toma solo las hojas que ve el
club: RESUMEN, CANJE POR VOLUMEN, PRECIOS, PRIMER EQUIPO 2027, SEVEN 2027, CATEGORÍAS 2027 y TIENDA OFICIAL 2027.
"""

import json
from pathlib import Path

import openpyxl

DIR = Path(__file__).parent
EXCEL = DIR / "Propuesta_Comercial_Stade_Francais_2027.xlsm"
SALIDA = DIR / "datos_ppt.json"
DESTACADOS = ("primer equipo local", "primer equipo visita")

wb = openpyxl.load_workbook(EXCEL, data_only=True)


def n(v):
    return round(v) if isinstance(v, (int, float)) else 0


def fila_de(ws, texto, col=2, desde=1):
    for r in range(desde, ws.max_row + 1):
        v = ws.cell(r, col).value
        if isinstance(v, str) and v.strip().startswith(texto):
            return r
    raise KeyError(f"{ws.title}: no está «{texto}»")


# precios
pr = wb["PRECIOS"]
productos, linea = [], None
for r in range(fila_de(pr, "PRODUCTO") + 1, pr.max_row + 1):
    nom, pub = pr.cell(r, 2).value, pr.cell(r, 3).value
    if not nom:
        break
    if pub is None:
        linea = nom.strip().capitalize()
        continue
    productos.append({"nombre": nom, "linea": linea, "publico": n(pub), "primer_equipo": n(pr.cell(r, 5).value),
                      "categorias": n(pr.cell(r, 7).value), "observacion": pr.cell(r, 8).value or "",
                      "destacado": any(d in nom.lower() for d in DESTACADOS)})


def hoja_canje(nombre):
    ws = wb[nombre]
    secciones, actual = [], None
    for r in range(6, ws.max_row + 1):
        b, c = ws.cell(r, 2).value, ws.cell(r, 3).value
        if isinstance(b, str) and b.isupper() and c is None and not b.startswith("TOTAL"):
            actual = {"seccion": b.capitalize(), "personas": 0, "filas": []}
            secciones.append(actual)
        elif isinstance(b, str) and b.startswith("Total"):
            actual = None
        elif actual is not None and b:
            actual["personas"] = actual["personas"] or n(c)
            actual["filas"].append({"producto": b, "por_persona": n(ws.cell(r, 4).value),
                                    "unidades": n(ws.cell(r, 5).value), "semestre": ws.cell(r, 6).value,
                                    "precio": n(ws.cell(r, 7).value),
                                    "valor": n(ws.cell(r, 8).value) + n(ws.cell(r, 9).value)})
    tot = fila_de(ws, "TOTAL CANJE")
    return {"secciones": secciones, "unidades": n(ws.cell(tot, 5).value),
            "valor": n(ws.cell(tot, 8).value) + n(ws.cell(tot, 9).value)}


# categorías: jugadores y productos de cada una (de la hoja), unidades y compras (del resumen)
ct = wb["CATEGORÍAS 2027"]
jugadores, kits, cat = {}, {}, None
for r in range(6, ct.max_row + 1):
    b, c = ct.cell(r, 2).value, ct.cell(r, 3).value
    if isinstance(b, str) and c and not b.startswith("Total"):
        cat = b.strip()
        jugadores[cat] = n(ct.cell(r, 4).value)
        kits[cat] = []
    if isinstance(b, str) and b.startswith("Total"):
        cat = None
    if cat and c and n(ct.cell(r, 5).value):
        kits[cat].append(f"{c} x{n(ct.cell(r, 5).value)}")
rs = wb["RESUMEN"]
grupos, grupo = [], None
for r in range(fila_de(rs, "Total primer equipo") + 1, fila_de(rs, "TOTAL CONVENIO")):
    b, c = rs.cell(r, 2).value, rs.cell(r, 3).value
    if isinstance(b, str) and b.startswith("Total"):
        continue
    if b:
        grupo = {"grupo": b, "categorias": []}
        grupos.append(grupo)
    grupo["categorias"].append({"categoria": c, "jugadores": jugadores.get(c, 0), "kit": kits.get(c, []),
                                "unidades": n(rs.cell(r, 4).value) + n(rs.cell(r, 7).value),
                                "compras": n(rs.cell(r, 11).value)})
for g in grupos:
    g["jugadores"] = sum(x["jugadores"] for x in g["categorias"])
    g["unidades"] = sum(x["unidades"] for x in g["categorias"])
    g["compras"] = sum(x["compras"] for x in g["categorias"])
tc = fila_de(rs, "TOTAL CONVENIO")

# canje por volumen
cj = wb["CANJE POR VOLUMEN"]
tramos = []
for r in range(fila_de(cj, "Tramo 1"), fila_de(cj, "Tramo 1") + 3):
    tramos.append({"tramo": cj.cell(r, 2).value, "desde": n(cj.cell(r, 3).value),
                   "hasta": cj.cell(r, 4).value if isinstance(cj.cell(r, 4).value, str) else n(cj.cell(r, 4).value),
                   "pct": cj.cell(r, 5).value})
v = lambda texto: cj.cell(fila_de(cj, texto), 3).value  # noqa: E731
canje = {"compras": n(v("Compras de las categorías")), "tramo": n(v("Tramo alcanzado")), "pct": v("% de canje del tramo"),
         "ganado": n(v("CANJE GANADO")), "primer_equipo": n(v("Canje del primer equipo")),
         "diferencia": n(v("Diferencia")), "necesarias": n(v("Compras necesarias para cubrir el canje")),
         "faltan": n(v("Compras adicionales que faltan para cubrirlo")), "seven": n(v("Canje del seven")),
         "cobertura_seven": v("Parte del seven") or 0, "necesarias_total": n(v("Compras necesarias para cubrir el primer")),
         "faltan_total": n(v("Compras adicionales que faltan para cubrir también"))}

# tienda oficial
ti = wb["TIENDA OFICIAL 2027"]
tienda = []
tot = fila_de(ti, "TOTAL")
for r in range(6, tot):
    tienda.append({"producto": ti.cell(r, 2).value, "precio": n(ti.cell(r, 4).value), "u1": n(ti.cell(r, 5).value),
                   "u2": n(ti.cell(r, 6).value), "venta": n(ti.cell(r, 10).value)})
t = lambda texto: ti.cell(fila_de(ti, texto), 3).value  # noqa: E731
tienda_tot = {"unidades": n(ti.cell(tot, 7).value), "venta": n(ti.cell(tot, 10).value),
              "venta_neta": n(t("Venta neta de la tienda")), "royalty_pct": t("Royalty para el club (%"),
              "royalty_dinero": n(t("ROYALTY PARA EL CLUB, EN DINERO")),
              "royalty_compras": n(t("ROYALTY PARA EL CLUB, EN COMPRAS"))}
fr = fila_de(rs, "% adicional si el royalty")
tienda_tot["bono_pct"] = rs.cell(fr, 6).value

datos = {"productos": productos, "primer_equipo": hoja_canje("PRIMER EQUIPO 2027"), "seven": hoja_canje("SEVEN 2027"),
         "grupos": grupos, "convenio": {"canje": n(rs.cell(tc, 10).value), "compras": n(rs.cell(tc, 11).value),
                                        "neto": n(rs.cell(tc, 12).value), "iva": n(rs.cell(tc, 13).value)},
         "tramos": tramos, "canje": canje, "tienda": tienda, "tienda_total": tienda_tot}
SALIDA.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"OK  {SALIDA.name}: {len(productos)} productos, {len(grupos)} grupos de categorías, {len(tienda)} productos en tienda")
