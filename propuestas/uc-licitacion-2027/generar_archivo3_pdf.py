"""Genera el Archivo 3 de la oferta a la UC, listo para enviar:

  entrega/Playmaker_UC_Archivo3_Propuesta_Economica.pdf

Contiene el Anexo 5 para firma, los precios unitarios por prenda y talla, el detalle de la
canasta, las prendas adicionales de la planilla, la valorización 2027-2029 y las condiciones
comerciales. No lleva notas internas, costos ni márgenes.

Lee los valores calculados de Propuesta_Licitacion_UC_2027-2029.xlsm (recalcular el Excel
antes si cambió un precio o un compromiso en CONFIGURACIÓN).

Uso: python3 generar_archivo3_pdf.py
"""
import json
import subprocess
import tempfile
from pathlib import Path

import openpyxl

from generar_anexos_pdf import (EXCEL, FUERA, LOTES, NODE, css, cabecera, e, leer_excel, num, pct,
                                pesos)

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "entrega" / "Playmaker_UC_Archivo3_Propuesta_Economica.pdf"
FECHA = "15 de diciembre de 2026"
PIE = "Playmaker SpA, Archivo 3: Propuesta económica, canje y patrocinio. Licitación UC 2027 a 2029"

EXTRA_CSS = """
.portada { padding-top: 2mm; }
.portada h1 { font-size: 27pt; margin-bottom: 4mm; }
.indice { margin: 5mm 0 2mm; border-top: 0.6pt solid var(--linea); }
.indice div { display: grid; grid-template-columns: 9mm 1fr; padding: 1.6mm 0; border-bottom: 0.6pt solid var(--linea); }
.indice b { color: var(--oro); font-weight: 600; }
.indice span { color: var(--navy); font-weight: 600; }
.indice i { display: block; font-style: normal; font-weight: 400; color: var(--suave); font-size: 7.8pt; }
.nueva { break-before: page; }
.cond td:first-child { width: 30%; font-weight: 600; color: var(--navy); }
.cond td:last-child { color: var(--suave); }
table.precios { table-layout: fixed; }
table.precios th:first-child { width: 37%; }
table.precios th.n { white-space: normal; text-align: right; }
tr.grp { break-after: avoid; }
"""


def datos_extra():
    """Precios por talla, recargos y valorización por año, que no lee leer_excel()."""
    wb = openpyxl.load_workbook(EXCEL, data_only=True)
    pre, res = wb["PRECIOS"], wb["RESUMEN"]
    r_talla, r_bv, umbral = pre["C4"].value, pre["C5"].value, pre["C6"].value
    filas = []
    for r in range(9, pre.max_row + 1):
        prod, lote, base = pre.cell(r, 2).value, pre.cell(r, 3).value, pre.cell(r, 4).value
        if not prod or not isinstance(base, (int, float)):
            continue
        grande = pre.cell(r, 5).value
        filas.append({
            "prod": prod, "lote": lote, "base": base, "grande": grande,
            "bv": pre.cell(r, 6).value,
            "bv_grande": round(grande * (1 + r_bv) / 100) * 100,
            "iva": pre.cell(r, 7).value,
        })
    anios = {}
    for r in range(7, 13):
        anios[res.cell(r, 2).value] = [res.cell(r, c).value or 0 for c in range(3, 7)]
    return {"r_talla": r_talla, "r_bv": r_bv, "umbral": umbral, "filas": filas, "anios": anios}


def kv(rows, clase="kv"):
    return f"<table class='{clase}'>" + "".join(
        f"<tr><td>{e(a)}</td><td>{b}</td></tr>" for a, b in rows) + "</table>"


def firma():
    return f"""<div class="firma">
  <div><b>Sean Duarte</b>Representante legal, Playmaker SpA</div>
  <div><b>{FECHA}</b>Fecha</div>
</div>"""


def html(d, x):
    plazo = f"{d['comp_plazo']} días hábiles"
    repos = f"{d['comp_repos']} días hábiles"

    # ------------------------------------------------------------------ portada
    resumen = [
        ("Total neto de la canasta anual evaluada", pesos(d["neto_desc"])),
        ("Total con IVA de la canasta anual evaluada", pesos(d["total"])),
        ("Descuento incondicional", pct(d["comp_desc"])),
        ("Plazo de entrega inicial, desde la orden de compra", e(plazo)),
        ("Stock en reserva local", e(pct(d["comp_stock"]) + " de las cantidades anuales")),
        ("Plazo de reposición garantizado", e(repos)),
        ("Incentivos a deportistas destacados", e(f"{pct(d['incentivo_pct'])} de la canasta, {pesos(d['incentivo'])} al año en prendas")),
        ("Vigencia de la oferta", e(d["comp_vigencia"] + " desde el cierre de recepción")),
    ]
    indice = [
        ("1", "Anexo 5: oferta económica, canje y patrocinio", "Formulario de las bases, firmado por el representante legal"),
        ("2", "Precios unitarios por prenda y talla", "Las prendas cotizadas, con recargo de tallas grandes y de reposición de bajo volumen"),
        ("3", "Detalle de la canasta por prenda", "Cómo se forma el precio de cada lote del Anexo 5"),
        ("4", "Prendas adicionales de la planilla de reposición", "Prendas que la UC pide y no calzan en los seis lotes"),
        ("5", "Valorización referencial 2027 a 2029", "La planilla de reposición de la UC completa, a precios de esta oferta"),
        ("6", "Condiciones comerciales", "Qué incluye el precio, reajuste, plazos, pago y garantías"),
    ]
    portada = f"""
<section class="portada">
<div class="eyebrow">Archivo 3 de 3</div>
<h1>Propuesta económica, canje y patrocinio</h1>
<p class="lead">Oferta de Playmaker SpA a la Pontificia Universidad Católica de Chile, Dirección de Deportes UC,
para el suministro de indumentaria deportiva de sus selecciones por 36 meses. Precios en pesos chilenos.</p>
<div class="ficha">
  <div><span>Oferente</span><b>Playmaker SpA</b></div>
  <div><span>RUT</span><b>78.333.711-8</b></div>
  <div><span>Domicilio</span><b>Chiloé 1240, Santiago</b></div>
  <div><span>Fecha</span><b>{FECHA}</b></div>
</div>
<h2>Resumen de la oferta</h2>
{kv(resumen)}
<h2>Contenido</h2>
<div class="indice">{''.join(f"<div><b>{a}</b><span>{e(b)}</span></div>" for a, b, c in indice)}</div>
<p class="nota">Contacto del proceso: Sean Duarte, CEO, +56 9 3928 3323, sduarte@playmaker.cl, www.playmaker.cl</p>
</section>"""

    # ------------------------------------------------------------------ 1. anexo 5
    filas = []
    for c in d["canasta"]:
        if c["lote"] == "Peto de entrenamiento" and not c["cant"]:
            precio, cant = pesos(d["precios"]["Peto de entrenamiento"]["precio"]), "Sin cantidad"
        else:
            precio, cant = pesos(c["precio"]), num(c["cant"])
        filas.append(f"<tr><td>{e(c['lote'])}</td><td class='n'>{cant}</td><td class='n'>{precio}</td>"
                     f"<td class='n'>{pesos(c['subtotal'])}</td></tr>")
    filas.append(f"<tr class='sub'><td>Total neto canasta anual</td><td class='n'>{num(d['cant_total'])}</td>"
                 f"<td></td><td class='n'>{pesos(d['neto'])}</td></tr>")
    if d["descuento"]:
        filas.append(f"<tr class='iva'><td>Descuento incondicional ({pct(d['descuento_pct'])})</td><td></td><td></td>"
                     f"<td class='n'>{pesos(-d['descuento'])}</td></tr>")
        filas.append(f"<tr class='sub'><td>Total neto con descuento</td><td></td><td></td>"
                     f"<td class='n'>{pesos(d['neto_desc'])}</td></tr>")
    filas.append(f"<tr class='iva'><td>IVA {pct(d['iva_pct'])}</td><td class='n'>-</td><td class='n'>-</td>"
                 f"<td class='n'>{pesos(d['iva'])}</td></tr>")
    filas.append(f"<tr class='tot'><td>Total general con IVA (CLP)</td><td class='n'>-</td><td class='n'>-</td>"
                 f"<td class='n'>{pesos(d['total'])}</td></tr>")

    compromisos = [
        ("Descuento incondicional ofrecido", pct(d["comp_desc"])),
        ("Plazo de entrega inicial comprometido, desde la orden de compra", e(plazo)),
        ("Porcentaje de stock en reserva local acreditado", pct(d["comp_stock"])),
        ("Plazo de reposición garantizado", e(repos)),
        ("Reposición de prendas rechazadas en la inspección", e(f"{d['comp_rechazo']} días hábiles")),
        ("Garantía técnica textil por prenda, desde la recepción conforme", e(d["comp_garantia"])),
        ("Vigencia de la oferta, desde el cierre de recepción", e(d["comp_vigencia"])),
    ]
    con_patrocinio = bool(d["patrocinio"])
    canje = [
        ("Precio total con esquema de patrocinio o canje publicitario (CLP neto)", pesos(d["precio_patrocinio"])),
        ("Valor monetario de prendas aportadas a título de patrocinio anual (CLP)", pesos(d["patrocinio"])),
        ("Contraprestaciones publicitarias solicitadas a la UC",
         e(d["contraprestaciones"]) if con_patrocinio else "Ninguna en esta oferta"),
        ("Valor asignado a cada espacio o contraprestación solicitada",
         "Según el detalle de contraprestaciones" if con_patrocinio else "No aplica"),
    ]
    incentivo = (f"Playmaker destina el {pct(d['incentivo_pct'])} del costo neto anual de la canasta, "
                 f"{pesos(d['incentivo'])} al año, a prendas sin costo para deportistas destacados. "
                 f"{d['incentivo_texto']}")

    anexo5 = f"""
<section class="nueva">
<div class="eyebrow">1. Anexo 5</div>
<h1>Oferta económica, canje y patrocinio</h1>
<p class="lead">Precios netos en pesos chilenos. Las cantidades referenciales son la compra inicial 2027 de la
planilla de reposición de la UC, mientras el Anexo 6 no fije las de la canasta.</p>

<h2>1. Canasta principal de evaluación, suministro ordinario</h2>
<table>
<thead><tr><th>Lote o categoría de prenda</th><th class="n">Cantidad referencial anual</th>
<th class="n">Precio unitario neto (CLP)</th><th class="n">Subtotal neto (CLP)</th></tr></thead>
<tbody>{''.join(filas)}</tbody></table>
<p class="nota">En los lotes con más de una prenda, el precio unitario es el promedio ponderado por cantidad;
el detalle por prenda está en la sección 3 de este documento y los precios por talla, en la sección 2.</p>

<h3>Compromisos de la oferta</h3>
{kv(compromisos)}

<h2>2. Propuesta opcional de canje o patrocinio publicitario</h2>
<p>No forma parte del ranking: la UC la analiza por separado del precio de suministro ordinario.</p>
{kv(canje)}
<h3>Programa de incentivos a deportistas destacados</h3>
<p>{e(incentivo)}</p>
{firma()}
</section>"""

    # ------------------------------------------------------------------ 2. precios por talla
    filas_p = []
    for lote in LOTES + [FUERA]:
        grupo = [f for f in x["filas"] if f["lote"] == lote]
        if not grupo:
            continue
        titulo = "Prendas adicionales, fuera de la canasta del Anexo 5" if lote == FUERA else lote
        filas_p.append(f"<tr class='grp'><td colspan='6'>{e(titulo)}</td></tr>")
        for f in grupo:
            filas_p.append(
                f"<tr><td class='ind'>{e(f['prod'])}</td><td class='n'>{pesos(f['base'])}</td>"
                f"<td class='n'>{pesos(f['grande'])}</td><td class='n'>{pesos(f['bv'])}</td>"
                f"<td class='n'>{pesos(f['bv_grande'])}</td><td class='n'>{pesos(f['iva'])}</td></tr>")
    precios = f"""
<section class="nueva">
<div class="eyebrow">2. Precios</div>
<h1>Precios unitarios por prenda y talla</h1>
<p class="lead">Precio neto por unidad, en pesos chilenos. Incluye la personalización, el embalaje, el flete y el
seguro hasta el Campus San Joaquín. Las tallas XXXL y XXXXL llevan un recargo de {pct(x['r_talla'])}, y las órdenes
de reposición con menos de {x['umbral']} unidades de una misma prenda, uno de {pct(x['r_bv'])}.</p>
<table class="precios">
<thead><tr><th>Prenda</th><th class="n">Neto XXS a XXL</th><th class="n">Neto XXXL y XXXXL</th>
<th class="n">Bajo volumen XXS a XXL</th><th class="n">Bajo volumen XXXL y XXXXL</th><th class="n">Con IVA XXS a XXL</th></tr></thead>
<tbody>{''.join(filas_p)}</tbody></table>
</section>"""

    # ------------------------------------------------------------------ 3. detalle de la canasta
    det = []
    for lote in LOTES:
        prods = d["detalle"][lote]
        det.append(f"<tr class='grp'><td colspan='4'>{e(lote)}</td></tr>")
        tq = tv = 0
        for prod, q in prods.items():
            p = d["precios"][prod]["precio"]
            tq, tv = tq + q, tv + q * p
            det.append(f"<tr><td class='ind'>{e(prod)}</td><td class='n'>{num(q) if q else 'Sin cantidad'}</td>"
                       f"<td class='n'>{pesos(p)}</td><td class='n'>{pesos(q * p)}</td></tr>")
        if len(prods) > 1:
            det.append(f"<tr class='sub'><td class='ind'>Subtotal del lote</td><td class='n'>{num(tq)}</td>"
                       f"<td class='n'>{pesos(tv / tq) if tq else ''}</td><td class='n'>{pesos(tv)}</td></tr>")
    detalle = f"""
<section class="nueva">
<div class="eyebrow">3. Canasta</div>
<h1>Detalle de la canasta por prenda</h1>
<p class="lead">Cada línea de la planilla de reposición de la UC asignada a su lote del Anexo 5, con las cantidades
de la compra inicial 2027. Los kits de básquetbol y de arquero se separan en sus prendas.</p>
<table>
<thead><tr><th>Prenda Playmaker</th><th class="n">Cantidad 2027</th><th class="n">Precio neto</th><th class="n">Subtotal neto</th></tr></thead>
<tbody>{''.join(det)}</tbody></table>
</section>"""

    # ------------------------------------------------------------------ 4. prendas adicionales
    fuera = "".join(
        f"<tr><td>{e(f['prenda'])}</td><td class='n'>{num(f['cant'])}</td><td class='n'>{pesos(f['precio'])}</td>"
        f"<td class='n'>{pesos(f['subtotal'])}</td></tr>" for f in d["fuera"])
    fuera += (f"<tr class='sub'><td>Total neto prendas adicionales</td><td class='n'>{num(d['fuera_cant'])}</td>"
              f"<td></td><td class='n'>{pesos(d['fuera_total'])}</td></tr>"
              f"<tr class='tot'><td>Requerimiento 2027 completo (canasta y prendas adicionales)</td>"
              f"<td class='n'>{num(d['req_cant'])}</td><td></td><td class='n'>{pesos(d['req_total'])}</td></tr>")
    adicionales = f"""
<h2>4. Prendas adicionales de la planilla de reposición</h2>
<p>La planilla de la UC pide estas prendas y ninguna calza en los seis lotes del Anexo 5, por lo que se cotizan
aparte y no forman parte del precio de la canasta. Si la UC las incorpora a un lote, se suman a él con estos
mismos precios. Bolso y mochila son accesorios: se cotizan como opcionales, ya que las bases los excluyen salvo
que el Anexo 6 los incorpore.</p>
<table>
<thead><tr><th>Prenda</th><th class="n">Cantidad 2027</th><th class="n">Precio neto</th><th class="n">Subtotal neto</th></tr></thead>
<tbody>{fuera}</tbody></table>"""

    # ------------------------------------------------------------------ 5. valorización por año
    a = x["anios"]
    etiquetas = [("Prendas (kits separados en sus prendas)", False), ("Valor neto", True),
                 ("Descuento incondicional", True), ("Valor neto con descuento", True),
                 ("IVA", True), ("TOTAL CON IVA", True)]
    filas_a = []
    for k, es_pesos in etiquetas:
        if k not in a:
            continue
        v = a[k]
        if k in ("Descuento incondicional", "Valor neto con descuento") and not any(a["Descuento incondicional"]):
            continue
        fmt = pesos if es_pesos else num
        clase = " class='tot'" if k == "TOTAL CON IVA" else (" class='iva'" if k == "IVA" else "")
        nombre = "Total con IVA" if k == "TOTAL CON IVA" else k
        filas_a.append(f"<tr{clase}><td>{e(nombre)}</td>" + "".join(f"<td class='n'>{fmt(z)}</td>" for z in v) + "</tr>")
    valorizacion = f"""
<h2>5. Valorización referencial 2027 a 2029</h2>
<p>La planilla de reposición completa de la UC, canasta y prendas adicionales, a precios de esta oferta.
Es referencial: la UC compra con órdenes de compra, sin compra mínima. Los años 2028 y 2029 se muestran a precios
2027 y se reajustan por IPC desde el mes 13.</p>
<table>
<thead><tr><th>Concepto</th><th class="n">Inicial 2027</th><th class="n">Reposición 2028</th>
<th class="n">Reposición 2029</th><th class="n">Total 36 meses</th></tr></thead>
<tbody>{''.join(filas_a)}</tbody></table>"""

    # ------------------------------------------------------------------ 6. condiciones
    condiciones = [
        ("Moneda e impuestos", "Pesos chilenos. Precios netos, más IVA de 19%. No se cobra ningún rubro fuera de esta oferta."),
        ("Qué incluye el precio", "Personalización con sigla, escudo y logos UC, nombre y número de cada deportista; embalaje individual y por cajas rotuladas por disciplina, categoría, talla, número y nombre, con instrucciones de lavado; flete, seguro y descarga hasta la Dirección de Deportes, Campus San Joaquín, Vicuña Mackenna 4860, Macul."),
        ("Precios por talla", f"Un precio de XXS a XXL y un recargo de {pct(x['r_talla'])} en XXXL y XXXXL."),
        ("Reposición de bajo volumen", f"Órdenes con menos de {x['umbral']} unidades de una misma prenda: recargo de {pct(x['r_bv'])} sobre el precio de su talla."),
        ("Reajuste", "Precios fijos los primeros 12 meses. En los meses 13 y 25 se reajustan por la variación del IPC de los 12 meses anteriores, según el INE. Sin reajustes por tipo de cambio, materias primas ni logística."),
        ("Plazos", f"Entrega inicial en {plazo} desde la orden de compra, emitida con el visto bueno del diseño y de la muestra patrón. Reposición en {repos}. Confirmación de cada orden de compra en 2 días hábiles."),
        ("Stock en reserva", f"{pct(d['comp_stock'])} de las cantidades anuales de la canasta, en prendas terminadas con diseño UC, en bodega en Santiago."),
        ("Rechazos", f"Retiro de las prendas rechazadas en 3 días hábiles y reposición conforme en {d['comp_rechazo']} días hábiles, sin costo para la UC."),
        ("Garantía técnica", f"{d['comp_garantia']} desde la recepción conforme de cada lote, por defectos de insumos, desteñido, costuras, pilling, encogimiento o desprendimiento de la personalización. Las prendas repuestas tienen una nueva garantía de 12 meses."),
        ("Pago", "A 30 días corridos desde la recepción de la factura, con la recepción conforme y la orden de compra de referencia (Ley 19.983). Sin anticipos."),
        ("Garantía de fiel cumplimiento", "Al firmar el contrato: boleta bancaria o póliza a primer requerimiento por el 5% del valor neto estimado del primer año, vigente 36 meses más 90 días."),
        ("Vigencia de la oferta", f"{d['comp_vigencia']} desde el cierre de recepción de ofertas."),
    ]
    cierre = f"""
<section class="nueva">
<div class="eyebrow">4 a 6. Adicionales, valorización y condiciones</div>
<h1>Prendas adicionales y condiciones comerciales</h1>
{adicionales}
{valorizacion}
<h2>6. Condiciones comerciales</h2>
{kv([(a, e(b)) for a, b in condiciones], 'cond')}
{firma()}
</section>"""

    cuerpo = portada + anexo5 + precios + detalle + cierre
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Playmaker UC Archivo 3 Propuesta Económica</title>
<style>{css()}{EXTRA_CSS}</style></head><body>{cabecera()}{cuerpo}</body></html>"""


def main():
    d = leer_excel()
    x = datos_extra()
    SALIDA.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / "archivo3.html"
        h.write_text(html(d, x), encoding="utf-8")
        trabajos = [{"html": str(h), "pdf": str(SALIDA), "pie": PIE}]
        subprocess.run(["node", "-e", NODE, json.dumps(trabajos)], check=True)
    print(SALIDA.relative_to(AQUI))


if __name__ == "__main__":
    main()
