"""Genera el Archivo 3 de la oferta a la UC, listo para enviar, en tamaño carta vertical:

  entrega/Playmaker_UC_Archivo3_Propuesta_Economica.pdf

Contiene el Anexo 5 para firma, los descuentos según la forma de compra, la valorización 2027 a 2029, los precios
unitarios de todas las prendas de la planilla de la UC por disciplina y las condiciones comerciales. Los precios de la
canasta ya incluyen el descuento fijo de 5%: hay un solo valor en todo el documento. No lleva notas internas, costos ni
márgenes.

Lee el Excel de la propuesta (recalcularlo antes si cambió algo): primero corre presentacion/exportar_datos.py, que
deja los datos en presentacion/datos_presentacion.json (los mismos de la presentación), y toma del Anexo 5 del Excel
los textos de canje, garantía y vigencia.

Uso: python3 generar_archivo3_pdf.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl

from generar_anexos_pdf import EXCEL, css, cabecera, e, num, pct
from generar_anexos_pdf import pesos as _pesos

AQUI = Path(__file__).resolve().parent
DATOS = AQUI / "presentacion" / "datos_presentacion.json"
SALIDA = AQUI / "entrega" / "Playmaker_UC_Archivo3_Propuesta_Economica.pdf"
SALIDA_A5 = AQUI / "entrega" / "anexos" / "Playmaker_UC_Anexo_5_Oferta_Economica.pdf"
PIE_A5 = "Playmaker SpA. Anexo 5: Oferta económica, canje y patrocinio. Licitación UC 2027 a 2029"
FECHA = "15 de diciembre de 2026"
REP_LEGAL = "Silvia Emilia Urbina Sánchez"
PIE = "Playmaker SpA. Archivo 3: Propuesta económica, canje y patrocinio. Licitación UC 2027 a 2029"

def pesos(n):
    return ("-" if n < 0 else "") + _pesos(abs(n))


NODE_CARTA = r"""
const { chromium } = require('playwright');
(async () => {
  const t = JSON.parse(process.argv[1]);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + t.html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({
    path: t.pdf, format: 'Letter', printBackground: true,
    margin: { top: '16mm', bottom: '18mm', left: '18mm', right: '18mm' },
    displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: `<div style="width:100%;font-family:Helvetica,Arial,sans-serif;font-size:7px;color:#6E7280;
      padding:0 18mm;display:flex;justify-content:space-between;">
      <span>${t.pie}</span><span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>`,
  });
  await browser.close();
})();
"""

EXTRA_CSS = """
.portada h1 { font-size: 26pt; margin-bottom: 4mm; }
.indice { margin: 3mm 0 2mm; border-top: 0.6pt solid var(--linea); }
.indice div { display: grid; grid-template-columns: 9mm 1fr; padding: 1.5mm 0; border-bottom: 0.6pt solid var(--linea); }
.indice b { color: var(--oro); font-weight: 600; }
.indice span { color: var(--navy); font-weight: 600; }
.nueva { break-before: page; }
.cond td:first-child { width: 27%; font-weight: 600; color: var(--navy); }
.cond td:last-child { color: var(--suave); font-weight: 400; }
.campos td:first-child { width: 58%; }
.opciones { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 3mm; margin: 3mm 0 3mm; }
.opciones div { border: 0.6pt solid var(--linea); background: var(--panel); padding: 3mm 3.4mm; break-inside: avoid; }
.opciones span { display: block; font-size: 6.6pt; letter-spacing: 1.6px; text-transform: uppercase; color: var(--oro);
                 font-weight: 600; }
.opciones b { display: block; font-family: Playfair, serif; font-size: 22pt; color: var(--navy); line-height: 1.1;
              margin: 1mm 0 0.6mm; }
.opciones i { display: block; font-style: normal; font-weight: 600; color: var(--navy); margin-bottom: 1.2mm; }
.opciones p { font-size: 8pt; margin: 0; }
table.val td:first-child { width: 44%; }
.a5 h2 { margin-top: 4mm; }
.a5 td { padding-top: 0.95mm; padding-bottom: 0.95mm; }
table.canasta td { font-size: 8pt; }
table.canasta th { font-size: 6.2pt; letter-spacing: 0.5px; padding-left: 1.6mm; padding-right: 1.6mm; }
table.canasta td.n { padding-left: 1.2mm; padding-right: 1.6mm; }
.a5 { line-height: 1.35; }
.a5 h1 { font-size: 19pt; margin-bottom: 1.5mm; }
.a5 .lead { font-size: 8.4pt; }
.a5 h2 { margin: 3.5mm 0 1.6mm; }
.a5 td { padding-top: 0.6mm; padding-bottom: 0.6mm; }
.a5 th { padding-top: 1.4mm; padding-bottom: 1.4mm; }
.a5 p { margin-bottom: 1.2mm; }
.a5 .firma { margin-top: 5mm; }
.a5 th.n { white-space: normal; }
.a5 .campos td:first-child { width: 50%; }
.a5 .firma { margin-top: 6mm; }
table.det tbody { break-inside: avoid; }
tr.ind td:first-child { padding-left: 6mm; color: var(--suave); }
table.det { table-layout: fixed; font-size: 7pt; }
table.det th { font-size: 6pt; padding: 1.5mm 1.4mm; letter-spacing: 0.4px; }
table.det td { padding: 0.9mm 1.4mm; line-height: 1.3; }
table.det td.ind { padding-left: 3.6mm; }
table.det td.c { text-align: center; }
table.det tr.grp td { font-size: 6.8pt; text-transform: none; letter-spacing: 0; padding-top: 1.4mm; }
table.det tr.sub td { font-size: 7pt; }
"""


CSS_A5_SUELTO = """
.cab { margin-bottom: 4mm; }
"""

def leer_anexo5():
    """Textos y valores del Anexo 5 del Excel, buscados por la etiqueta de la columna B."""
    wb = openpyxl.load_workbook(EXCEL, data_only=True)
    ca = wb["CANASTA ANEXO 5"]
    filas = {}
    for r in range(1, ca.max_row + 1):
        t = ca.cell(r, 2).value
        if isinstance(t, str):
            v = ca.cell(r, 5).value
            filas.setdefault(t.strip(), v if v is not None else ca.cell(r, 3).value)

    def valor(inicio):
        for t, v in filas.items():
            if t.startswith(inicio):
                if v is None:
                    raise SystemExit(f"El Anexo 5 no tiene valor para: {inicio}. ¿Está recalculado el Excel?")
                return v
        raise SystemExit(f"No está en el Anexo 5 del Excel: {inicio}")

    return {
        "desc_texto": valor("Descuento incondicional ofrecido"),
        "precio_canje": valor("Precio total con esquema de patrocinio"),
        "patrocinio": valor("Valor monetario de prendas aportadas"),
        "contraprestaciones": valor("Contraprestaciones publicitarias"),
        "valor_espacio": valor("Valor asignado a cada espacio"),
        "incentivo_texto": valor("Detalle del programa"),
        "garantia": valor("Garantía técnica por prenda"),
        "vigencia": valor("Vigencia de la oferta"),
    }


def kv(rows, clase="kv"):
    return f"<table class='{clase}'>" + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows) + "</table>"


def firma():
    return f"""<div class="firma">
  <div><b>{REP_LEGAL}</b>Representante legal, Playmaker SpA</div>
  <div><b>{FECHA}</b>Fecha</div>
</div>"""


def html(d, a5, solo_anexo5=False):
    """Archivo 3 completo o, con solo_anexo5, el Anexo 5 suelto para firmar."""
    k, c = d["contrato"], d["canasta"]
    plazo = f"{d['plazoIni']} días hábiles"
    repos = f"{d['plazoRep']} días hábiles"
    p5, p10, p7 = pct(d["descIncond"]), pct(d["desc"]), pct(d["royalty"])

    # ------------------------------------------------------------------ portada
    resumen = [
        (f"Precio neto de la canasta anual evaluada, con el {p5} de descuento incondicional incluido", pesos(c["neto"])),
        ("Precio de la canasta anual con IVA", pesos(c["total"])),
        ("Prendas fuera de la canasta, compra directa del pedido de la temporada (opción 1)", f"{p10} de descuento"),
        ("Prendas fuera de la canasta, compras en varias órdenes (opción 2)", f"{p7} en royalty para la UC"),
        ("Plazo de entrega inicial, canasta 2027", e(plazo)),
        ("Pago de cada orden de compra, facturada contra la orden", "A 30 días de la factura"),
        ("Stock en reserva local y plazo de reposición", e(f"{pct(d['stock'])}, reposición en {repos}")),
        ("Incentivos a deportistas destacados", e(f"{pct(d['incentivo'])} de la canasta, {pesos(c['incentivoValor'])} al año en prendas")),
        ("Vigencia de la oferta", e(f"{a5['vigencia']} desde el cierre de recepción")),
    ]
    indice = ["Anexo 5: oferta económica, canje y patrocinio", "Descuentos según la forma de compra",
              "Valorización 2027 a 2029", "Precios unitarios por disciplina y prenda", "Condiciones comerciales"]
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
{kv([(e(a), b) for a, b in resumen])}
<h2>Contenido</h2>
<div class="indice">{''.join(f"<div><b>{i}</b><span>{e(t)}</span></div>" for i, t in enumerate(indice, 1))}</div>
<p class="nota">Contacto del proceso: Sean Duarte, Gerente General, +56 9 3928 3323, sduarte@playmaker.cl, playmaker.cl</p>
</section>"""

    # ------------------------------------------------------------------ 1. anexo 5
    filas = []
    for l in d["lotes"]:
        cant = num(l["cantidad"]) if l["cantidad"] else "Sin cantidad"
        filas.append(f"<tr><td>{e(l['lote'])}</td><td class='n'>{cant}</td><td class='n'>{pesos(l['lista'])}</td>"
                     f"<td class='n'>{pesos(-l['descuento'])}</td><td class='n'><b>{pesos(l['precio'])}</b></td>"
                     f"<td class='n'>{pesos(l['subtotal'])}</td></tr>")
    filas.append(f"<tr class='sub'><td>Total neto canasta anual</td><td class='n'>{num(c['cantidad'])}</td>"
                 f"<td colspan='3'></td><td class='n'>{pesos(c['neto'])}</td></tr>")
    filas.append(f"<tr class='iva'><td colspan='5'>{pct(d['iva'])} IVA</td><td class='n'>{pesos(c['iva'])}</td></tr>")
    filas.append(f"<tr class='tot'><td colspan='5'>Total general con IVA (CLP)</td>"
                 f"<td class='n'>{pesos(c['total'])}</td></tr>")
    campos = [
        ("Descuento incondicional ofrecido (%)", e(a5["desc_texto"])),
        ("Plazo de entrega inicial comprometido (días hábiles)", e(d["plazoIni"])),
        ("Porcentaje de stock en reserva local acreditado (%)", pct(d["stock"])),
        ("Plazo de reposición garantizado (días hábiles)", e(d["plazoRep"])),
    ]
    canje = [
        ("Precio total con esquema de patrocinio/canje publicitario (CLP neto)", pesos(a5["precio_canje"])),
        ("Valor monetario de prendas aportadas a título de patrocinio anual (CLP)", pesos(a5["patrocinio"])),
        ("Contraprestaciones publicitarias solicitadas a la UC", e(a5["contraprestaciones"])),
        ("Valor asignado a cada espacio o contraprestación solicitada", e(a5["valor_espacio"])),
        ("Detalle del Programa de Incentivos a Deportistas Destacados",
         e(f"{pct(d['incentivo'])} del costo neto anual de la canasta, {pesos(c['incentivoValor'])} al año. "
           f"{a5['incentivo_texto']}.")),
    ]
    anexo5 = f"""
<section class="nueva a5">
<div class="eyebrow">1. Anexo 5</div>
<h1>Oferta económica, canje y patrocinio</h1>
<p class="lead">Pesos chilenos, valores netos. Cantidades: compra inicial 2027 de la planilla de la UC. Precio
ofertado: precio de lista menos el {p5} de descuento incondicional. Lotes con varias prendas: promedio ponderado de
sus precios de lista (detalle en la sección 4).</p>
<h2>1. Canasta principal de evaluación, suministro ordinario</h2>
<table class="canasta"><colgroup><col style="width:36%"><col style="width:11%"><col style="width:12%">
<col style="width:11%"><col style="width:14%"><col style="width:16%"></colgroup>
<thead><tr><th>Lote / Categoría de prenda</th><th class="n">Cantidad referencial anual</th>
<th class="n">Precio neto de lista (CLP)</th><th class="n">Descuento {p5} por unidad</th>
<th class="n">Precio neto con {p5} de descuento</th><th class="n">Subtotal neto con {p5} de descuento</th></tr>
</thead>
<tbody>{''.join(filas)}</tbody></table>
{kv(campos, 'kv campos')}
<h2>2. Propuesta opcional de canje / patrocinio publicitario</h2>
<p>Es la opción 2 de la sección 2: royalty de {p7} a favor de la UC sobre sus compras de prendas fuera de la
canasta. La canasta no suma royalty. No forma parte del ranking.</p>
{kv(canje, 'kv campos')}
{firma()}
</section>"""

    # ------------------------------------------------------------------ 2. descuentos
    descuentos = f"""
<section class="nueva">
<div class="eyebrow">2. Descuentos</div>
<h1>Descuentos según la forma de compra</h1>
<p class="lead">Las prendas de la canasta del Anexo 5 llevan siempre el descuento fijo, ya incluido en sus precios.
Para las prendas fuera de la canasta, la UC elige una de dos opciones según cómo compre. Las opciones 1 y 2 no se
suman.</p>
<div class="opciones">
  <div><span>Siempre</span><b>{p5}</b><i>Descuento fijo</i>
    <p>En todas las prendas de la canasta y en cualquier orden de compra. Ya está incluido en sus precios y no suma
    royalty.</p></div>
  <div><span>Opción 1</span><b>{p10}</b><i>Compra directa</i>
    <p>De descuento en las prendas fuera de la canasta si la UC compra el pedido completo de la temporada de una sola
    vez, en una orden de compra.</p></div>
  <div><span>Opción 2</span><b>{p7}</b><i>Compras durante el año</i>
    <p>En royalty para la UC sobre las prendas fuera de la canasta si compra en varias órdenes durante el año. Se
    canjea en cualquier momento desde 30 días después de la última orden.</p></div>
</div>
<p class="nota">El efecto de cada opción por temporada está en la sección 3.</p>"""

    # ------------------------------------------------------------------ 3. valorización
    val = [
        ("Prendas", k["prendas"], num, ""),
        ("Valor neto", k["neto"], pesos, "sub"),
        (f"Prendas de la canasta, con {p5} incluido", k["netoCanasta"], pesos, "ind"),
        ("Prendas fuera de la canasta", k["netoFuera"], pesos, "ind"),
        (f"IVA {pct(d['iva'])}", k["iva"], pesos, "iva"),
        ("Total con IVA", k["total"], pesos, "tot"),
        (f"Opción 1: {p10} de descuento fuera de la canasta", k["op1Desc"], pesos, ""),
        ("Opción 1: valor neto con descuentos", k["op1Neto"], pesos, ""),
        ("Opción 1: total con descuentos e IVA", k["op1"], pesos, "sub"),
        (f"Opción 2: royalty de {p7} fuera de la canasta", k["op2"], pesos, "sub"),
    ]
    filas_v = "".join(f"<tr class='{cl}'><td>{e(t)}</td>" + "".join(f"<td class='n'>{f(z)}</td>" for z in v) + "</tr>"
                      for t, v, f, cl in val)
    valorizacion = f"""
<h2>3. Valorización 2027 a 2029</h2>
<p>La planilla de reposición completa de la UC, a precios de esta oferta. Es referencial: la UC compra con órdenes de
compra, sin compra mínima. 2028 y 2029 se muestran a precios 2027 y se reajustan por IPC desde el mes 13. Opción 1 si
el pedido de la temporada se compra en una sola orden; opción 2 si se compra en varias.</p>
<table class="val">
<thead><tr><th>Concepto</th><th class="n">Inicial 2027</th><th class="n">Reposición 2028</th>
<th class="n">Reposición 2029</th><th class="n">Total 36 meses</th></tr></thead>
<tbody>{filas_v}</tbody></table>
</section>"""

    # ------------------------------------------------------------------ 4. precios por disciplina y prenda
    cant = lambda n: num(n) if n else "-"  # noqa: E731
    det = []
    for g in d["detalle"]:
        det.append(f"<tbody><tr class='grp'><td colspan='4'>{e(g['disciplina'])}</td>"
                   + "".join(f"<td class='n'>{cant(n)}</td>" for n in g["prendas"])
                   + f"<td class='n'>{pesos(sum(g['valor'])) if sum(g['valor']) else '-'}</td></tr>")
        for x in g["lineas"]:
            prenda = "Sin prenda indicada" if x["prenda"] == "(sin descripción)" else x["prenda"]
            canasta = "Sí" if x["canasta"] is True else "No" if x["canasta"] is False else "-"
            det.append(f"<tr><td class='ind'>{e(prenda)}</td><td>{e(x['producto'] or 'Por confirmar con la UC')}</td>"
                       f"<td class='c'>{canasta}</td><td class='n'>{pesos(x['precio']) if x['precio'] else '-'}</td>"
                       + "".join(f"<td class='n'>{cant(n)}</td>" for n in x["prendas"])
                       + f"<td class='n'>{pesos(sum(x['valor'])) if sum(x['valor']) else '-'}</td></tr>")
        det.append("</tbody>")
    det.append("<tbody>")
    lineas = [x for g in d["detalle"] for x in g["lineas"]]
    prendas_de = lambda v: [sum(x["prendas"][i] for x in lineas if x["canasta"] is v) for i in range(3)]  # noqa: E731
    for t, q, v, cl in [("Subtotal prendas de la canasta (Sí)", prendas_de(True), k["netoCanasta"][3], "sub"),
                        ("Subtotal prendas fuera de la canasta (No)", prendas_de(False), k["netoFuera"][3], "sub"),
                        ("Total neto", k["prendas"][:3], k["neto"][3], "tot")]:
        det.append(f"<tr class='{cl}'><td colspan='4'>{e(t)}</td>" + "".join(f"<td class='n'>{cant(n)}</td>" for n in q)
                   + f"<td class='n'>{pesos(v)}</td></tr>")
    det.append("</tbody>")
    sin_prenda = [(2027 + i, sum(x["prendas"][i] for x in lineas if x["canasta"] is None)) for i in range(3)]
    sin_prenda = " y ".join(f"{num(n)} en {a}" for a, n in sin_prenda if n)
    nota_sp = (f" Selecciones no tradicionales ({sin_prenda}) no tiene prenda indicada en la planilla: se valoriza cuando "
               f"la UC la confirme." if sin_prenda else "")
    precios = f"""
<section class="nueva">
<div class="eyebrow">4. Precios</div>
<h1>Precios unitarios por disciplina y prenda</h1>
<p class="lead">Todas las prendas de la planilla de reposición de la UC, en su mismo orden, con el producto
Playmaker, el precio neto por unidad, las cantidades de cada temporada y su valor neto en los 36 meses. Canasta Sí:
el precio ya incluye el {p5} de descuento fijo. Canasta No: opción 1 ({p10}) u opción 2 ({p7} en royalty). Un mismo
precio de XXS a XXXXL, para cualquier volumen y tamaño de orden.</p>
<table class="det">
<colgroup><col style="width:24%"><col style="width:24%"><col style="width:7%"><col style="width:10%">
<col style="width:6.5%"><col style="width:6.5%"><col style="width:6.5%"><col style="width:15.5%"></colgroup>
<thead><tr><th>Prenda en la planilla de la UC</th><th>Producto Playmaker</th><th>Canasta</th><th class="n">Precio neto</th>
<th class="n">2027</th><th class="n">2028</th><th class="n">2029</th><th class="n">Valor neto 36 meses</th></tr></thead>
{''.join(det)}</table>
<p class="nota">Los kits se separan en sus prendas. Cantidades de la planilla de la UC por temporada; el valor por
temporada está en la sección 3.{nota_sp}</p>
</section>"""

    # ------------------------------------------------------------------ 5. condiciones
    tr = d["tramos"]
    tramos = (f"hasta {num(tr[0]['hasta'])} prendas, {tr[0]['dias']} días hábiles; de {num(tr[0]['hasta'] + 1)} a "
              f"{num(tr[1]['hasta'])}, {tr[1]['dias']}; de {num(tr[1]['hasta'] + 1)} a {num(tr[2]['hasta'])}, "
              f"{tr[2]['dias']}; más de {num(tr[2]['hasta'])}, como la canasta 2027, {d['plazoIni']}")
    condiciones = [
        ("Moneda e impuestos", "Pesos chilenos. Precios netos, más IVA de 19%. No se cobra ningún rubro fuera de esta "
                               "oferta."),
        ("Qué incluye el precio", "Personalización con escudo y logos UC, nombre y número de cada deportista; embalaje "
                                  "por disciplina, categoría, talla, número y nombre; flete, seguro y descarga hasta la "
                                  "Dirección de Deportes, Campus San Joaquín, Vicuña Mackenna 4860, Macul."),
        ("Descuento fijo de la canasta", f"{p5}, ya incluido en el precio de cada prenda de la canasta del Anexo 5, en "
                                         f"cualquier orden de compra. Estas prendas no suman royalty."),
        ("Prendas fuera de la canasta", f"Opción 1, compra directa del pedido de la temporada en una orden: {p10} de "
                                        f"descuento. Opción 2, compras en varias órdenes: royalty de {p7} a favor de la "
                                        f"UC, canjeable desde 30 días después de la última orden. No se suman."),
        ("Precio único", "El mismo precio para cualquier volumen y tamaño de orden, sin mínimo por orden ni recargo por "
                         "reposición de bajo volumen, y para todas las tallas, de XXS a XXXXL."),
        ("Reajuste", "Precios fijos los primeros 12 meses. En los meses 13 y 25 se reajustan por la variación del IPC de "
                     "los 12 meses anteriores, según el INE. Sin reajustes por tipo de cambio, materias primas ni "
                     "logística."),
        ("Plazos de entrega", f"Desde la orden de compra con los diseños y la muestra patrón aprobados (visto bueno de la UC), en días "
                              f"hábiles según el tamaño "
                              f"de la orden: {tramos}. Confirmación de cada orden de compra en 2 días hábiles."),
        ("Stock y reposición", f"Reserva local de {pct(d['stock'])} de las cantidades del año, en bodega en Santiago, y "
                               f"reposición garantizada en {repos}."),
        ("Rechazos", f"Reposición de las prendas rechazadas en la inspección de recepción en {c['rechazadas']} días "
                     f"hábiles, sin costo para la UC."),
        ("Garantía técnica", f"{a5['garantia']} por prenda desde la recepción conforme de cada lote, por defectos de "
                             f"insumos, desteñido, costuras, encogimiento o desprendimiento de la personalización. Las "
                             f"prendas repuestas tienen una nueva garantía de 12 meses."),
        ("Facturación y pago", "La factura se emite contra cada orden de compra y la cita expresamente. Cada orden de "
                               "compra se paga a 30 días corridos desde su facturación. Sin anticipos."),
        ("Garantía de fiel cumplimiento", "Al firmar el contrato: boleta bancaria o póliza a primer requerimiento por "
                                          "el 5% del valor neto estimado del primer año, vigente 36 meses más 90 días."),
        ("Vigencia de la oferta", f"{a5['vigencia']} desde el cierre de recepción de ofertas."),
    ]
    cierre = f"""
<section class="nueva">
<div class="eyebrow">5. Condiciones</div>
<h1>Condiciones comerciales</h1>
{kv([(e(a), e(b)) for a, b in condiciones], 'kv cond')}
{firma()}
</section>"""

    titulo = "Playmaker UC Archivo 3 Propuesta Económica"
    cuerpo = portada + anexo5 + descuentos + valorizacion + precios + cierre
    if solo_anexo5:
        titulo = "Playmaker UC Anexo 5 Oferta Económica"
        cuerpo = (anexo5.replace('<section class="nueva a5">', '<section class="a5">', 1)
                  .replace('<div class="eyebrow">1. Anexo 5</div>', '<div class="eyebrow">Anexo 5</div>', 1)
                  .replace("(detalle en la sección 4)", "(detalle en la sección 4 del Archivo 3)", 1)
                  .replace("Es la opción 2 de la sección 2:", "Es la opción 2 de la sección 2 del Archivo 3:", 1))
    compacto = CSS_A5_SUELTO if solo_anexo5 else ""
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>{titulo}</title>
<style>{css()}{EXTRA_CSS}{compacto}</style></head><body>{cabecera()}{cuerpo}</body></html>"""


def main():
    subprocess.run([sys.executable, str(AQUI / "presentacion" / "exportar_datos.py")], check=True)
    d = json.loads(DATOS.read_text())
    a5 = leer_anexo5()
    for salida, pie, solo in [(SALIDA, PIE, False), (SALIDA_A5, PIE_A5, True)]:
        salida.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            h = Path(tmp) / "archivo3.html"
            h.write_text(html(d, a5, solo), encoding="utf-8")
            subprocess.run(["node", "-e", NODE_CARTA, json.dumps({"html": str(h), "pdf": str(salida), "pie": pie})],
                           check=True)
        print(salida.relative_to(AQUI))


if __name__ == "__main__":
    main()
