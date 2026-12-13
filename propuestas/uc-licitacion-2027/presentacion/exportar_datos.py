"""Cifras de la presentación para la UC, leídas de la planilla Propuesta_Licitacion_UC_2027-2029.xlsm.

Lee los valores calculados (la planilla debe estar recalculada) y escribe datos_presentacion.json, que usa
generar_presentacion.js. Así la presentación y el Excel dicen lo mismo.

Uso: python3 propuestas/uc-licitacion-2027/presentacion/exportar_datos.py
"""
import json
from pathlib import Path

import openpyxl

DIR = Path(__file__).resolve().parent
XLSM = DIR.parent / "Propuesta_Licitacion_UC_2027-2029.xlsm"
SALIDA = DIR / "datos_presentacion.json"

wb = openpyxl.load_workbook(XLSM, data_only=True)
cf, ca, pr, rs = wb["CONFIGURACIÓN"], wb["CANASTA ANEXO 5"], wb["PRECIOS"], wb["RESUMEN"]


def fila(ws, texto, col=2, desde=1):
    """Primera fila (desde `desde`) cuya columna `col` empieza con `texto`."""
    for r in range(desde, ws.max_row + 1):
        v = ws.cell(r, col).value
        if isinstance(v, str) and v.strip().startswith(texto):
            return r
    raise KeyError(f"{ws.title}: no se encontró '{texto}'")


def conf(texto):
    return cf.cell(fila(cf, texto), 3).value


def canasta(texto, col=5):
    return ca.cell(fila(ca, texto), col).value


def numero(v):
    if not isinstance(v, (int, float)):
        raise ValueError(f"Valor no numérico: {v!r}. ¿Está recalculada la planilla?")
    return v


# Anexo 5: los seis lotes de la canasta
r0 = fila(ca, "LOTE / CATEGORÍA DE PRENDA") + 1
r_tot = fila(ca, "TOTAL NETO CANASTA ANUAL")
lotes = [{"lote": ca.cell(r, 2).value, "cantidad": numero(ca.cell(r, 3).value),
          "precio": numero(ca.cell(r, 4).value), "subtotal": numero(ca.cell(r, 5).value)} for r in range(r0, r_tot)]

# RESUMEN: valor del requerimiento por temporada (columnas C a F: 2027, 2028, 2029 y total 36 meses)
r_rs = {k: fila(rs, t) for k, t in [("prendas", "Prendas (kits"), ("neto", "Valor neto"),
                                     ("netoCanasta", "Prendas de la canasta"), ("netoFuera", "Prendas fuera de la canasta"),
                                     ("desc", "Descuento fijo"), ("netoDesc", "Valor neto con descuento fijo"),
                                     ("iva", "IVA"), ("total", "TOTAL CON IVA"), ("op1Desc", "Opción 1, compra directa"),
                                     ("op1Neto", "Opción 1: valor neto"), ("op1", "Opción 1: total"),
                                     ("op2", "Opción 2, compras en varias")]}
contrato = {k: [numero(rs.cell(r, c).value) for c in (3, 4, 5, 6)] for k, r in r_rs.items()}

# PRECIOS: rango de precios por producto, en el orden de los lotes
productos = {}
for r in range(9, pr.max_row + 1):
    prod, lote, neto, iva = (pr.cell(r, c).value for c in (5, 6, 7, 9))
    if prod and isinstance(neto, (int, float)) and isinstance(iva, (int, float)):
        p = productos.setdefault(prod, {"producto": prod, "lote": lote, "neto": [], "iva": []})
        p["neto"].append(neto)
        p["iva"].append(iva)
orden_lotes = [l["lote"] for l in lotes]
precios = sorted(productos.values(), key=lambda p: (orden_lotes.index(p["lote"]) if p["lote"] in orden_lotes else 99,
                                                    p["producto"]))
for p in precios:
    p["neto"] = [min(p["neto"]), max(p["neto"])]
    p["iva"] = [min(p["iva"]), max(p["iva"])]

# REQUERIMIENTO: valorización de las tres temporadas por lote y prenda (cantidades F a H, valores K a M)
rq = wb["REQUERIMIENTO 2027-2029"]
r_rq = fila(rq, "TOTAL", desde=7)
por_lote = {}
for r in range(7, r_rq):
    disc, prod, lote = (rq.cell(r, c).value for c in (2, 4, 5))
    cant = [rq.cell(r, c).value or 0 for c in (6, 7, 8)]
    valor = [rq.cell(r, c).value or 0 for c in (11, 12, 13)]
    precio = rq.cell(r, 10).value
    if not any(cant):
        continue
    l = por_lote.setdefault(lote, {"lote": lote, "prendas": [0, 0, 0], "valor": [0, 0, 0], "productos": {}})
    nombre = prod or f"Sin prenda indicada ({disc})"
    p = l["productos"].setdefault(nombre, {"producto": nombre, "prendas": [0, 0, 0], "valor": [0, 0, 0], "precio": []})
    for i in range(3):
        for x in (l, p):
            x["prendas"][i] += cant[i]
            x["valor"][i] += valor[i]
    if precio:
        p["precio"].append(precio)
valorizacion = sorted(por_lote.values(), key=lambda l: orden_lotes.index(l["lote"]) if l["lote"] in orden_lotes
                      else (98 if l["lote"] else 99))
for l in valorizacion:
    l["productos"] = sorted(l["productos"].values(), key=lambda p: p["producto"])
    for p in l["productos"]:
        p["precio"] = [min(p["precio"]), max(p["precio"])] if p["precio"] else None
for i in range(3):
    if (sum(l["prendas"][i] for l in valorizacion), sum(l["valor"][i] for l in valorizacion)) != \
            (contrato["prendas"][i], contrato["neto"][i]):
        raise ValueError(f"La valorización de la temporada {2027 + i} no cuadra con el RESUMEN")

tramos = []
for k in (1, 2, 3):
    tramos.append({"hasta": numero(conf(f"Tramo {k}: órdenes de hasta")), "dias": numero(conf(f"Tramo {k}: plazo"))})

datos = {
    "iva": conf("IVA"),
    "descIncond": conf("Descuento fijo en las prendas de la canasta"),
    "desc": conf("Opción 1, compra directa"),
    "royalty": conf("Opción 2, compras durante el año"),
    "plazoIni": conf("Plazo de entrega inicial"),
    "stock": conf("Stock en reserva local"),
    "plazoRep": conf("Plazo de reposición"),
    "incentivo": conf("Incentivos a deportistas"),
    "recTalla": conf("Recargo tallas XXXL"),
    "tramos": tramos,
    "lotes": lotes,
    "canasta": {
        "cantidad": numero(ca.cell(r_tot, 3).value), "neto": numero(ca.cell(r_tot, 5).value),
        "iva": numero(canasta("IVA", 5)), "total": numero(canasta("TOTAL GENERAL CON IVA")),
        "descuento": -numero(canasta("Descuento incondicional: descuento fijo")),
        "evaluado": numero(canasta("PRECIO NETO DE LA CANASTA PARA LA EVALUACIÓN")),
        "fuera2027": numero(canasta("Prendas fuera de la canasta: compra 2027")),
        "fueraOp1": numero(canasta("Neto de las prendas fuera de la canasta con la opción 1")),
        "fueraRoyalty": numero(canasta("Royalty sobre las prendas fuera de la canasta")),
        "incentivoValor": numero(canasta("Valor anual garantizado en prendas")),
        "stockCanasta": numero(canasta("Stock en reserva local: prendas, sobre la cantidad referencial")),
        "stockPlanilla": numero(canasta("Stock en reserva local: prendas, sobre la compra 2027")),
        "rechazadas": numero(canasta("Reposición de prendas rechazadas")),
    },
    "contrato": contrato,
    "precios": precios,
    "valorizacion": valorizacion,
}
# Precio evaluado con IVA, redondeado al peso como en Excel
c = datos["canasta"]
c["evaluadoIva"] = int(c["evaluado"] * datos["iva"] + 0.5)
c["evaluadoTotal"] = c["evaluado"] + c["evaluadoIva"]
if c["neto"] - c["descuento"] != c["evaluado"]:
    raise ValueError("El precio evaluado no cuadra con el descuento fijo")
SALIDA.write_text(json.dumps(datos, ensure_ascii=False, indent=1))
print(SALIDA)
