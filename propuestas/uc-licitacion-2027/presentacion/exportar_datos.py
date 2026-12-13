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
        if isinstance(v, str) and v.startswith(texto):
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

# RESUMEN: columna C = 2027
r_rs = {k: fila(rs, t) for k, t in [("prendas", "Prendas (kits"), ("neto", "Valor neto"),
                                     ("op1", "Opción 1, compra única"), ("op2", "Opción 2, compras en varias")]}
pedido = {k: numero(rs.cell(r, 3).value) for k, r in r_rs.items()}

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

# REQUERIMIENTO: valorización del pedido 2027 completo, por prenda y por disciplina (columnas F y K)
rq = wb["REQUERIMIENTO 2027-2029"]
r_rq = fila(rq, "TOTAL", desde=7)
por_producto, por_disciplina = {}, {}
for r in range(7, r_rq):
    disc, prod, lote, cant, precio, valor = (rq.cell(r, c).value for c in (2, 4, 5, 6, 10, 11))
    cant, valor = cant or 0, valor or 0
    if not cant:
        continue
    p = por_producto.setdefault(prod or "", {"producto": prod or "Sin prenda indicada (por confirmar)",
                                             "lote": lote, "prendas": 0, "valor": 0, "precio": []})
    p["prendas"] += cant
    p["valor"] += valor
    if precio:
        p["precio"].append(precio)
    d = por_disciplina.setdefault(disc, {"disciplina": disc, "prendas": 0, "valor": 0})
    d["prendas"] += cant
    d["valor"] += valor
pedido_productos = sorted(por_producto.values(), key=lambda p: (
    orden_lotes.index(p["lote"]) if p["lote"] in orden_lotes else (98 if p["lote"] else 99), p["producto"]))
for p in pedido_productos:
    p["precio"] = [min(p["precio"]), max(p["precio"])] if p["precio"] else None
pedido_disciplinas = list(por_disciplina.values())  # en el orden de la planilla de la UC
for lista in (pedido_productos, pedido_disciplinas):
    if (sum(x["prendas"] for x in lista), sum(x["valor"] for x in lista)) != (pedido["prendas"], pedido["neto"]):
        raise ValueError("El detalle del pedido 2027 no cuadra con el RESUMEN")
pedido["iva"] = numero(rs.cell(fila(rs, "IVA"), 3).value)
pedido["total"] = numero(rs.cell(fila(rs, "TOTAL CON IVA"), 3).value)

tramos = []
for k in (1, 2, 3):
    tramos.append({"hasta": numero(conf(f"Tramo {k}: órdenes de hasta")), "dias": numero(conf(f"Tramo {k}: plazo"))})

datos = {
    "iva": conf("IVA"),
    "descIncond": conf("Descuento incondicional"),
    "desc": conf("Opción 1, compra única"),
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
        "evaluado": numero(canasta("PRECIO NETO DE LA CANASTA PARA LA EVALUACIÓN")),
        "op1Neto": numero(canasta("Precio neto de la canasta con la opción 1")),
        "op1Total": numero(canasta("Total con descuento e IVA")),
        "royalty": numero(canasta("Royalty acumulado sobre la canasta anual")),
        "incentivoValor": numero(canasta("Valor anual garantizado en prendas")),
        "stockCanasta": numero(canasta("Stock en reserva local: prendas, sobre la cantidad referencial")),
        "stockPlanilla": numero(canasta("Stock en reserva local: prendas, sobre la compra 2027")),
        "rechazadas": numero(canasta("Reposición de prendas rechazadas")),
    },
    "pedido2027": pedido,
    "precios": precios,
    "pedidoProductos": pedido_productos,
    "pedidoDisciplinas": pedido_disciplinas,
}
datos["pedido2027"]["op1Neto"] = round(pedido["neto"] * (1 - datos["desc"]))
SALIDA.write_text(json.dumps(datos, ensure_ascii=False, indent=1))
print(SALIDA)
