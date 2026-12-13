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
          "precio": numero(ca.cell(r, 4).value), "subtotal": numero(ca.cell(r, 5).value),
          "lista": numero(ca.cell(r, 6).value), "descuento": numero(ca.cell(r, 7).value)} for r in range(r0, r_tot)]
for l in lotes:  # el precio con descuento es el de lista menos el descuento por unidad
    if l["lista"] - l["descuento"] != l["precio"]:
        raise SystemExit(f"Lote {l['lote']}: lista {l['lista']} menos descuento {l['descuento']} no da {l['precio']}")

# RESUMEN: valor del requerimiento por temporada (columnas C a F: 2027, 2028, 2029 y total 36 meses)
r_rs = {k: fila(rs, t) for k, t in [("prendas", "Prendas (kits"), ("neto", "Valor neto"),
                                     ("netoCanasta", "Prendas de la canasta"), ("netoFuera", "Prendas fuera de la canasta"),
                                     ("iva", "IVA"), ("total", "TOTAL CON IVA"), ("op1Desc", "Opción 1, compra directa"),
                                     ("op1Neto", "Opción 1: valor neto"), ("op1", "Opción 1: total"),
                                     ("op2", "Opción 2, compras en varias")]}
contrato = {k: [numero(rs.cell(r, c).value) for c in (3, 4, 5, 6)] for k, r in r_rs.items()}

# REQUERIMIENTO: detalle de las tres temporadas por disciplina y prenda, línea por línea de la planilla de la UC
# (prenda B a D, lote E, cantidades F a H, precio neto J, valores K a M). Un kit va separado en sus prendas.
nombres_lotes = [l["lote"] for l in lotes]
FUERA = "Fuera de la canasta del Anexo 5"
rq = wb["REQUERIMIENTO 2027-2029"]
r_rq = fila(rq, "TOTAL", desde=7)
por_disc = {}
for r in range(7, r_rq):
    disc, prenda, prod, lote = (rq.cell(r, c).value for c in (2, 3, 4, 5))
    cant = [rq.cell(r, c).value or 0 for c in (6, 7, 8)]
    valor = [rq.cell(r, c).value or 0 for c in (11, 12, 13)]
    precio, obs = rq.cell(r, 10).value, rq.cell(r, 15).value or ""
    if not any(cant):
        continue
    if obs.startswith("Kit separado en prendas: "):
        prenda = prenda.split(" (")[0] + ", " + obs.split(": ", 1)[1].split(".")[0]
    en_canasta = True if lote in nombres_lotes else False if lote == FUERA else None
    d = por_disc.setdefault(disc, {"disciplina": disc, "prendas": [0, 0, 0], "valor": [0, 0, 0], "lineas": []})
    d["lineas"].append({"prenda": prenda, "producto": prod, "canasta": en_canasta, "precio": precio or None,
                        "prendas": cant, "valor": valor})
    for i in range(3):
        d["prendas"][i] += cant[i]
        d["valor"][i] += valor[i]
detalle = list(por_disc.values())  # en el orden de la planilla de la UC
lineas = [x for d in detalle for x in d["lineas"]]
for i in range(3):
    total = (sum(x["prendas"][i] for x in lineas), sum(x["valor"][i] for x in lineas))
    canasta_i = sum(x["valor"][i] for x in lineas if x["canasta"])
    fuera_i = sum(x["valor"][i] for x in lineas if x["canasta"] is False)
    if total != (contrato["prendas"][i], contrato["neto"][i]) or canasta_i != contrato["netoCanasta"][i] \
            or fuera_i != contrato["netoFuera"][i]:
        raise ValueError(f"El detalle de la temporada {2027 + i} no cuadra con el RESUMEN")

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
    "detalle": detalle,
}
# Los precios de la canasta ya incluyen el descuento fijo: el total neto del Anexo 5 es el precio evaluado
c = datos["canasta"]
if c["neto"] != c["evaluado"] or c["neto"] + c["iva"] != c["total"]:
    raise ValueError("El precio evaluado no cuadra con el total del Anexo 5")
SALIDA.write_text(json.dumps(datos, ensure_ascii=False, indent=1))
print(SALIDA)
