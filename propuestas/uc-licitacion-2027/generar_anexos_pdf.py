"""Genera dos PDF separados para la licitación UC 2027-2029:

  Anexo_5_Oferta_Economica_UC_2027-2029.pdf  (con los valores del Excel de propuesta)
  Anexo_6_Fichas_Tecnicas_UC_2027-2029.pdf   (estado del anexo y supuestos de trabajo)

Lee los valores ya calculados de Propuesta_Licitacion_UC_2027-2029.xlsm (recalcular el
Excel antes si cambió) y imprime el HTML con el Chromium de Playwright vía node.

Uso: python3 generar_anexos_pdf.py
"""
import html
import json
import subprocess
import tempfile
from collections import OrderedDict
from pathlib import Path

import openpyxl

AQUI = Path(__file__).resolve().parent
RECURSOS = AQUI.parent / "_recursos"
EXCEL = AQUI / "Propuesta_Licitacion_UC_2027-2029.xlsm"
SALIDA_5 = AQUI / "Anexo_5_Oferta_Economica_UC_2027-2029.pdf"
SALIDA_6 = AQUI / "Anexo_6_Fichas_Tecnicas_UC_2027-2029.pdf"
FECHA = "7 de diciembre de 2026"

LOTES = [
    "Buzo institucional (chaqueta y pantalón)",
    "Polera de competencia sublimada",
    "Short de competencia",
    "Polera de entrenamiento",
    "Peto de entrenamiento",
    "Prendas especiales por disciplina",
]
FUERA = "Fuera de la canasta del Anexo 5"


def pesos(n):
    return "$" + f"{round(n):,}".replace(",", ".")


def num(n):
    return f"{round(n):,}".replace(",", ".")


def pct(x):
    v = x * 100
    return (f"{v:.0f}" if abs(v - round(v)) < 1e-9 else f"{v:.1f}".replace(".", ",")) + "%"


def e(t):
    return html.escape(str(t))


# ----------------------------------------------------------------------------- datos

def leer_excel():
    wb = openpyxl.load_workbook(EXCEL, data_only=True)
    can = wb["CANASTA ANEXO 5"]
    pre = wb["PRECIOS"]
    req = wb["REQUERIMIENTO 2027-2029"]

    if can["E13"].value is None:
        raise SystemExit("El Excel no tiene valores calculados: recalcularlo antes.")

    precios = {}
    for r in range(9, pre.max_row + 1):
        prod, lote, p = pre.cell(r, 2).value, pre.cell(r, 3).value, pre.cell(r, 4).value
        if prod and isinstance(p, (int, float)):
            precios[prod] = {"lote": lote, "precio": p, "obs": pre.cell(r, 9).value}

    detalle = OrderedDict((l, OrderedDict()) for l in LOTES + [FUERA])
    for r in range(7, req.max_row + 1):
        disc, prod, lote, q = (req.cell(r, c).value for c in (2, 4, 5, 6))
        if not prod or lote not in detalle or str(disc).upper() == "TOTAL":
            continue
        detalle[lote][prod] = detalle[lote].get(prod, 0) + (q or 0)
    # El peto está en la canasta pero no en la planilla: se muestra con su precio.
    detalle["Peto de entrenamiento"].setdefault("Peto de entrenamiento", 0)

    canasta = []
    for r in range(7, 13):
        canasta.append({
            "lote": can.cell(r, 2).value,
            "cant": can.cell(r, 3).value or 0,
            "precio": can.cell(r, 4).value or 0,
            "subtotal": can.cell(r, 5).value or 0,
        })
    fuera = []
    for r in range(21, 28):
        fuera.append({
            "prenda": can.cell(r, 2).value,
            "cant": can.cell(r, 3).value or 0,
            "precio": can.cell(r, 4).value or 0,
            "subtotal": can.cell(r, 5).value or 0,
        })

    return {
        "canasta": canasta,
        "cant_total": can["C13"].value,
        "neto": can["E13"].value,
        "descuento_pct": can["D14"].value or 0,
        "descuento": can["E14"].value or 0,
        "neto_desc": can["E15"].value,
        "iva_pct": can["D16"].value,
        "iva": can["E16"].value,
        "total": can["E17"].value,
        "fuera": fuera,
        "fuera_cant": can["C28"].value,
        "fuera_total": can["E28"].value,
        "req_cant": can["C29"].value,
        "req_total": can["E29"].value,
        "comp_desc": can["E32"].value or 0,
        "comp_plazo": can["E33"].value,
        "comp_stock": can["E34"].value,
        "comp_repos": can["E35"].value,
        "comp_rechazo": can["E36"].value,
        "comp_garantia": can["E37"].value,
        "comp_vigencia": can["E38"].value,
        "patrocinio": can["E41"].value or 0,
        "precio_patrocinio": can["E42"].value,
        "contraprestaciones": can["E43"].value,
        "incentivo_pct": can["E46"].value,
        "incentivo": can["E47"].value,
        "incentivo_texto": can["B49"].value,
        "precios": precios,
        "detalle": detalle,
    }


# ----------------------------------------------------------------------------- estilo

def css():
    f = RECURSOS / "fonts"
    return f"""
@font-face {{ font-family: Poppins; font-weight: 400; src: url("{(f / 'Poppins-Regular.ttf').as_uri()}"); }}
@font-face {{ font-family: Poppins; font-weight: 600; src: url("{(f / 'Poppins-SemiBold.ttf').as_uri()}"); }}
@font-face {{ font-family: Playfair; font-weight: 700; src: url("{(f / 'PlayfairDisplay-Bold.ttf').as_uri()}"); }}
:root {{
  --navy: #141E3C; --oro: #B1A542; --marfil: #F7F3E7; --panel: #FAF9F5;
  --texto: #1C2233; --suave: #3A3F52; --gris: #6E7280; --linea: #DCD8CB;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ background: #fff; }}
body {{ font-family: Poppins, sans-serif; color: var(--texto); font-size: 8.6pt; line-height: 1.45;
        -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.cab {{ display: flex; justify-content: space-between; align-items: center;
        border-bottom: 1.2pt solid var(--navy); padding-bottom: 3mm; margin-bottom: 6mm; }}
.cab img {{ height: 9mm; }}
.cab .lic {{ text-align: right; font-size: 6.6pt; letter-spacing: 1.6px; color: var(--gris);
             text-transform: uppercase; line-height: 1.5; }}
.cab .lic b {{ color: var(--navy); font-weight: 600; }}
.eyebrow {{ font-size: 7pt; letter-spacing: 3px; text-transform: uppercase; color: var(--oro); font-weight: 600; }}
h1 {{ font-family: Playfair, serif; font-weight: 700; font-size: 22pt; color: var(--navy);
      line-height: 1.15; margin: 1mm 0 2.5mm; }}
h2 {{ font-size: 10pt; font-weight: 600; color: var(--navy); text-transform: uppercase;
      letter-spacing: 1.2px; margin: 7mm 0 2.5mm; padding-bottom: 1.2mm; border-bottom: 0.6pt solid var(--oro);
      break-after: avoid; }}
h3 {{ font-size: 8.8pt; font-weight: 600; color: var(--navy); margin: 4.5mm 0 1.8mm; break-after: avoid; }}
p {{ margin: 0 0 2mm; color: var(--suave); }}
.lead {{ font-size: 9.2pt; color: var(--suave); max-width: 165mm; }}
.ficha {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 0; margin: 4mm 0 2mm;
          border: 0.6pt solid var(--linea); background: var(--panel); }}
.ficha div {{ padding: 2.2mm 3mm; border-right: 0.6pt solid var(--linea); }}
.ficha div:last-child {{ border-right: none; }}
.ficha span {{ display: block; font-size: 6.4pt; letter-spacing: 1.2px; text-transform: uppercase; color: var(--gris); }}
.ficha b {{ font-weight: 600; color: var(--navy); font-size: 8.4pt; }}
table {{ width: 100%; border-collapse: collapse; margin: 1mm 0 2mm; break-inside: auto; }}
tr {{ break-inside: avoid; }}
thead {{ display: table-header-group; }}
th {{ background: var(--navy); color: #fff; font-weight: 600; font-size: 6.8pt; letter-spacing: 0.8px;
      text-transform: uppercase; text-align: left; padding: 2mm 2.4mm; vertical-align: bottom; }}
td {{ padding: 1.9mm 2.4mm; border-bottom: 0.5pt solid var(--linea); vertical-align: top; }}
td.n, th.n {{ text-align: right; white-space: nowrap; }}
tr.sub td {{ background: var(--marfil); font-weight: 600; color: var(--navy); }}
tr.tot td {{ background: var(--navy); color: #fff; font-weight: 600; border-bottom: none; }}
tr.iva td {{ color: var(--suave); }}
tr.grp td {{ background: var(--panel); font-weight: 600; color: var(--navy); font-size: 7.4pt;
             letter-spacing: 0.6px; text-transform: uppercase; padding-top: 2.4mm; }}
td.ind {{ padding-left: 6mm; }}
.nota {{ font-size: 7.4pt; color: var(--gris); margin-top: 1mm; }}
.kv td:first-child {{ width: 62%; color: var(--suave); }}
.kv td:last-child {{ font-weight: 600; color: var(--navy); }}
.firma {{ display: grid; grid-template-columns: 1.4fr 1fr; gap: 12mm; margin-top: 14mm; break-inside: avoid; }}
.firma div {{ border-top: 0.8pt solid var(--navy); padding-top: 1.6mm; font-size: 7.6pt; color: var(--suave); }}
.firma b {{ display: block; color: var(--navy); font-weight: 600; font-size: 8.4pt; }}
.trabajo {{ break-before: page; }}
.aviso {{ background: var(--marfil); border-left: 2.4pt solid var(--oro); padding: 3mm 4mm; margin: 2mm 0 4mm;
          font-size: 8.2pt; color: var(--suave); break-inside: avoid; }}
.aviso b {{ color: var(--navy); }}
.blanco {{ background: #F3E1DF; color: #8E2F27; font-weight: 600; padding: 0 1.2mm; border-radius: 1mm; white-space: nowrap; }}
.chip {{ display: inline-block; font-size: 6.6pt; font-weight: 600; letter-spacing: 0.6px; text-transform: uppercase;
         padding: 0.6mm 2mm; border-radius: 3mm; white-space: nowrap; }}
.chip.b {{ background: #F3E1DF; color: #8E2F27; }}
.chip.p {{ background: #F4ECCF; color: #7A5F00; }}
.chip.d {{ background: #E1EEE4; color: #2B6239; }}
.conteo {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 3mm; margin: 4mm 0 2mm; }}
.conteo div {{ border: 0.6pt solid var(--linea); padding: 3mm 4mm; background: var(--panel); }}
.conteo b {{ display: block; font-family: Playfair, serif; font-size: 20pt; line-height: 1; color: var(--navy); }}
.conteo span {{ font-size: 7.4pt; color: var(--suave); }}
.t6 td:nth-child(1) {{ width: 17%; font-weight: 600; color: var(--navy); }}
.t6 td:nth-child(2) {{ width: 31%; }}
.t6 td:nth-child(3) {{ width: 11%; }}
.t6 td:nth-child(4) {{ width: 31%; }}
.t6 td:nth-child(5) {{ width: 10%; text-align: center; font-weight: 600; color: var(--navy); }}
.trabajo td {{ padding: 1.2mm 2.4mm; }}
.trabajo tr.grp td {{ padding-top: 1.8mm; }}
.trabajo h2 {{ margin-top: 5mm; }}
ul.imp {{ margin: 1mm 0 0 4.5mm; color: var(--suave); }}
ul.imp li {{ margin-bottom: 1.8mm; }}
ul.imp b {{ color: var(--navy); }}
"""


def cabecera():
    logo = (RECURSOS / "playmaker_logo_horizontal_navy.png").as_uri()
    return f"""<div class="cab"><img src="{logo}" alt="Playmaker">
<div class="lic"><b>Licitación privada de indumentaria deportiva</b><br>Dirección de Deportes UC, 2027 a 2029</div></div>"""


def documento(titulo, cuerpo):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{e(titulo)}</title>
<style>{css()}</style></head><body>{cabecera()}{cuerpo}</body></html>"""


# ----------------------------------------------------------------------------- anexo 5

def html_anexo5(d):
    filas = []
    for c in d["canasta"]:
        lote = c["lote"]
        if lote == "Peto de entrenamiento" and not c["cant"]:
            precio = pesos(d["precios"]["Peto de entrenamiento"]["precio"])
            cant = "Sin cantidad"
        else:
            precio = pesos(c["precio"])
            cant = num(c["cant"])
        filas.append(f"<tr><td>{e(lote)}</td><td class='n'>{cant}</td><td class='n'>{precio}</td>"
                     f"<td class='n'>{pesos(c['subtotal'])}</td></tr>")
    filas.append(f"<tr class='sub'><td>Total neto canasta anual</td><td class='n'>{num(d['cant_total'])}</td>"
                 f"<td class='n'></td><td class='n'>{pesos(d['neto'])}</td></tr>")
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
        ("Plazo de entrega inicial comprometido", f"{d['comp_plazo']} días hábiles"),
        ("Porcentaje de stock en reserva local acreditado", pct(d["comp_stock"])),
        ("Plazo de reposición garantizado", f"{d['comp_repos']} días hábiles"),
    ]
    otros = [
        ("Reposición de prendas rechazadas en la inspección", f"{d['comp_rechazo']} días hábiles"),
        ("Garantía técnica textil por prenda, desde la recepción conforme", d["comp_garantia"]),
        ("Vigencia de la oferta, desde el cierre de recepción", d["comp_vigencia"]),
        ("Precios", "Fijos 12 meses, luego reajuste anual por IPC"),
    ]

    def kv(rows):
        return "<table class='kv'>" + "".join(
            f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in rows) + "</table>"

    canje = [
        ("Precio total con esquema de patrocinio o canje publicitario (CLP neto)", pesos(d["precio_patrocinio"])),
        ("Valor monetario de prendas aportadas a título de patrocinio anual (CLP)", pesos(d["patrocinio"])),
        ("Contraprestaciones publicitarias solicitadas a la UC",
         "Ninguna en esta oferta" if not d["patrocinio"] else d["contraprestaciones"]),
        ("Valor asignado a cada espacio o contraprestación solicitada",
         "No aplica" if not d["patrocinio"] else "Por definir con la UC"),
    ]

    incentivo = (f"Playmaker destina el {pct(d['incentivo_pct'])} del costo neto anual de la canasta, "
                 f"{pesos(d['incentivo'])} al año, a prendas sin costo para deportistas destacados. "
                 f"{d['incentivo_texto']}")

    # detalle de trabajo
    det = []
    for lote in LOTES:
        prods = d["detalle"][lote]
        det.append(f"<tr class='grp'><td colspan='4'>{e(lote)}</td></tr>")
        tot_q = tot_v = 0
        for prod, q in prods.items():
            p = d["precios"][prod]["precio"]
            tot_q += q
            tot_v += q * p
            det.append(f"<tr><td class='ind'>{e(prod)}</td><td class='n'>{num(q) if q else 'Sin cantidad'}</td>"
                       f"<td class='n'>{pesos(p)}</td><td class='n'>{pesos(q * p)}</td></tr>")
        if len(prods) > 1:
            det.append(f"<tr class='sub'><td class='ind'>Subtotal del lote</td><td class='n'>{num(tot_q)}</td>"
                       f"<td class='n'>{pesos(tot_v / tot_q) if tot_q else ''}</td><td class='n'>{pesos(tot_v)}</td></tr>")

    fuera = "".join(
        f"<tr><td>{e(f['prenda'])}</td><td class='n'>{num(f['cant'])}</td><td class='n'>{pesos(f['precio'])}</td>"
        f"<td class='n'>{pesos(f['subtotal'])}</td></tr>" for f in d["fuera"])
    fuera += (f"<tr class='sub'><td>Total neto fuera de la canasta</td><td class='n'>{num(d['fuera_cant'])}</td>"
              f"<td></td><td class='n'>{pesos(d['fuera_total'])}</td></tr>"
              f"<tr class='tot'><td>Requerimiento 2027 completo (canasta y otras prendas)</td>"
              f"<td class='n'>{num(d['req_cant'])}</td><td></td><td class='n'>{pesos(d['req_total'])}</td></tr>")

    supuestos = [
        ("2", "Cantidades de la canasta", "Se usa la compra inicial 2027 de la planilla de reposición mientras el Anexo 6 no fije las cantidades referenciales."),
        ("4", "Prendas fuera de los lotes", f"Poleras de presentación, medias, calcetas, parkas, polerones, bolsos y mochilas ({pesos(d['fuera_total'])} neto en 2027) quedan fuera del precio evaluado. Calzas, faldas, prendas de arquero y escalada se cargaron en Prendas especiales."),
        ("5", "Peto y líbero sin cantidad", "El peto se oferta a su precio unitario con cantidad cero; la camiseta de líbero no suma a la canasta."),
        ("6", "Estructura de precios", "Precio único de XXS a XXL, recargo de 10% en XXXL y XXXXL y de 15% en reposiciones de menos de 10 unidades por prenda."),
        ("7", "Personalización y embalaje", "Los precios incluyen escudo y logos UC, nombre y número, embalaje por disciplina, categoría y talla, y flete a Campus San Joaquín."),
        ("8", "Stock en reserva", "El 15% se calcula sobre las cantidades anuales de la canasta, en prendas terminadas."),
        ("9", "Plazo inicial", "Los 45 días hábiles se cuentan desde la orden de compra."),
        ("10", "Incentivos", "El 1% se calcula sobre el valor neto de la canasta y se entrega en prendas."),
    ]
    sup = "".join(f"<tr><td style='width:9%;text-align:center;font-weight:600;color:var(--navy)'>{a}</td>"
                  f"<td style='width:24%;font-weight:600;color:var(--navy)'>{e(b)}</td><td>{e(c)}</td></tr>"
                  for a, b, c in supuestos)

    cuerpo = f"""
<div class="eyebrow">Anexo 5</div>
<h1>Oferta económica, canje y patrocinio</h1>
<p class="lead">Oferta de Playmaker SpA para el suministro de vestuario deportivo de las selecciones UC.
Precios netos en pesos chilenos. Las cantidades referenciales son la compra inicial 2027 de la planilla
de reposición de la UC, mientras el Anexo 6 no fije las de la canasta.</p>
<div class="ficha">
  <div><span>Oferente</span><b>Playmaker SpA</b></div>
  <div><span>RUT</span><b>78.333.711-8</b></div>
  <div><span>Domicilio</span><b>Chiloé 1240, Santiago</b></div>
  <div><span>Versión</span><b>{FECHA}</b></div>
</div>

<h2>1. Canasta principal de evaluación, suministro ordinario</h2>
<table>
<thead><tr><th>Lote o categoría de prenda</th><th class="n">Cantidad referencial anual</th>
<th class="n">Precio unitario neto (CLP)</th><th class="n">Subtotal neto (CLP)</th></tr></thead>
<tbody>{''.join(filas)}</tbody></table>
<p class="nota">En los lotes con más de una prenda, el precio unitario es el promedio ponderado por cantidad.
El detalle por prenda está en las notas de trabajo, al final de este documento.</p>

<h3>Compromisos de la oferta</h3>
{kv(compromisos)}
<h3>Otros compromisos exigidos por las bases</h3>
{kv(otros)}

<h2>2. Propuesta opcional de canje o patrocinio publicitario</h2>
<p>No forma parte del ranking: la UC la analiza por separado del precio de suministro ordinario.</p>
{kv(canje)}
<h3>Programa de incentivos a deportistas destacados</h3>
<p>{e(incentivo)}</p>

<div class="firma">
  <div><b>Sean Duarte</b>Firma del representante legal, Playmaker SpA</div>
  <div><b>&nbsp;</b>Fecha</div>
</div>

<section class="trabajo">
<div class="eyebrow">Uso interno</div>
<h1>Notas de trabajo del Anexo 5</h1>
<div class="aviso"><b>No forman parte del anexo que se entrega.</b> Respaldan las cifras de la canasta y
muestran los supuestos que cambian con las respuestas de la UC a las consultas del 9 de diciembre.</div>

<h2>Detalle de la canasta por prenda, compra inicial 2027</h2>
<table>
<thead><tr><th>Prenda Playmaker</th><th class="n">Cantidad 2027</th><th class="n">Precio neto</th><th class="n">Subtotal neto</th></tr></thead>
<tbody>{''.join(det)}</tbody></table>

<h2>Prendas de la planilla fuera de la canasta</h2>
<p>La UC las pide en su planilla, pero no calzan en ninguno de los seis lotes del Anexo 5. Hoy no entran
al precio evaluado; su lote queda por confirmar (pregunta 4).</p>
<table>
<thead><tr><th>Prenda</th><th class="n">Cantidad 2027</th><th class="n">Precio neto</th><th class="n">Subtotal neto</th></tr></thead>
<tbody>{fuera}</tbody></table>

<h2>Supuestos que dependen de las respuestas de la UC</h2>
<table>
<thead><tr><th style="text-align:center">Pregunta</th><th>Tema</th><th>Supuesto usado en este anexo</th></tr></thead>
<tbody>{sup}</tbody></table>
</section>
"""
    return documento("Anexo 5 Playmaker UC", cuerpo)


# ----------------------------------------------------------------------------- anexo 6

B = "<span class='blanco'>[en blanco]</span>"


def html_anexo6(d):
    canasta_q = num(d["cant_total"])
    filas = [
        ("Identificación de lote y disciplina",
         f"{B} (ejemplo: Lote 1, Selecciones Fútbol, Balonmano, Básquetbol, Vóleibol)", "b",
         "Los seis lotes del Anexo 5, con cada línea de la planilla de reposición asignada a un lote en el Excel.", "4"),
        ("Cantidades referenciales",
         f"Año 1: {B} prendas. Proyección años 2 y 3: {B} prendas.", "b",
         f"Compra inicial 2027 de la planilla: {canasta_q} prendas en los seis lotes. Reposiciones 2028 y 2029 de la misma planilla.", "2 y 5"),
        ("Tabla de tallas y medidas",
         f"Tallas desde XXS a XXXXL. Tolerancia dimensional máxima: {B} cm.", "p",
         "Precio único de XXS a XXL y 10% de recargo en XXXL y XXXXL. Tolerancia según la tabla de medidas Playmaker.", "6"),
        ("Composición textil y gramaje",
         f"Composición: {B} % poliéster, {B} % elastano. Gramaje: {B} g/m² (tolerancia de {B} %).", "b",
         "Telas y gramajes de las fichas técnicas Playmaker de cada prenda; con ellas está costeado el Excel.", "3"),
        ("Resistencia de costuras y tejido",
         "Costuras reforzadas de seguridad: doble o triple pespunte, o hilado elástico de alta tenacidad.", "d",
         "Se declara en la ficha técnica de cada prenda y se verifica en las muestras.", "-"),
        ("Solidez de color y lavado",
         f"Estabilidad de color grado {B} según norma ISO. Encogimiento máximo tras 10 lavados: {B} %.", "b",
         "Se declaran la solidez y el encogimiento de nuestras fichas, sin un mínimo exigido contra el cual comparar.", "3"),
        ("Técnicas de personalización",
         f"Estampado vinílico, sublimación digital en alta definición o bordado institucional. Resistencia mínima: {B} ciclos.", "p",
         "Los precios incluyen escudo y logos UC, nombre y número. Técnica por prenda según nuestra práctica habitual.", "7"),
        ("Diseño y colores oficiales UC",
         f"Pantones oficiales UC: {B}. Ajustes menores permitidos: {B}.", "b",
         "Diseños y colores institucionales actuales; los Pantones se fijan en el visto bueno de diseño de cada orden.", "-"),
        ("Prendas especiales por disciplina",
         "Camisetas reforzadas para balonmano, vestuario de arqueros y camisetas sublimadas de líbero en vóleibol.", "d",
         "Balonmano y arqueros con las cantidades de la planilla. La camiseta de líbero no figura en la planilla: queda sin cantidad.", "5"),
        ("Plazo máximo de entrega e hitos",
         f"Entrega inicial máxima: {B} días hábiles. Reposiciones: {B} días hábiles.", "b",
         f"Ofertamos {d['comp_plazo']} días hábiles de entrega inicial y {d['comp_repos']} de reposición, sin saber el máximo que acepta la UC.", "9"),
        ("Protocolo de ensayos y muestras",
         f"Entrega de {B} muestras físicas por categoría para pruebas mecánicas y de lavado.", "b",
         "Sin dato. Falta definir cuántas muestras preparar para el 15 de diciembre; no está entre las diez preguntas.", "-"),
        ("Criterios de inspección técnica",
         "Plan de muestreo de recepción conforme. Definición de defectos críticos, mayores y menores.", "d",
         "Definido sin detalle. Aplica la inspección de 5 días hábiles y la reposición de rechazos en 3 días hábiles de las bases.", "-"),
    ]
    nombre = {"b": "En blanco", "p": "Parcial", "d": "Definido"}
    conteo = {k: sum(1 for f in filas if f[2] == k) for k in "bpd"}
    tabla = "".join(
        f"<tr><td>{e(a)}</td><td>{b}</td><td><span class='chip {c}'>{nombre[c]}</span></td>"
        f"<td>{e(u)}</td><td>{e(q)}</td></tr>" for a, b, c, u, q in filas)

    cuerpo = f"""
<div class="eyebrow">Anexo 6</div>
<h1>Fichas técnicas, tolerancias y canasta de evaluación</h1>
<p class="lead">Según su propia nota, este anexo lo completa la Dirección de Deportes UC antes de enviar las
invitaciones. Llegó con todos los valores en blanco: solo vienen los textos fijos de cada campo. Este documento
muestra el estado de cada campo y lo que usamos en la oferta mientras la UC no lo complete.</p>
<div class="ficha">
  <div><span>Completa</span><b>Dirección de Deportes UC</b></div>
  <div><span>Campos</span><b>{len(filas)}</b></div>
  <div><span>Consultas hasta</span><b>9 de diciembre, 23:59</b></div>
  <div><span>Versión</span><b>{FECHA}</b></div>
</div>

<div class="conteo">
  <div><b>{conteo['b']}</b><span>campos en blanco</span></div>
  <div><b>{conteo['p']}</b><span>campos con una parte definida y otra en blanco</span></div>
  <div><b>{conteo['d']}</b><span>campos definidos, aunque sin cantidades ni detalle</span></div>
</div>

<h2>Campo por campo</h2>
<table class="t6">
<thead><tr><th>Parámetro</th><th>Texto del anexo</th><th>Estado</th><th>Qué usamos mientras tanto</th>
<th style="text-align:center">Pregunta</th></tr></thead>
<tbody>{tabla}</tbody></table>
<p class="nota">La columna Pregunta indica la consulta del correo a la UC que resuelve cada campo.
Un guion indica que ninguna de las diez preguntas lo cubre.</p>

<h2>Qué significa para la oferta</h2>
<ul class="imp">
<li><b>Cantidades.</b> El Anexo 6 debería fijar las cantidades con que se calcula el precio de la canasta, que vale
30% del puntaje. Sin ellas, la canasta se arma con la compra inicial 2027 de la planilla
({canasta_q} prendas, {pesos(d['neto'])} neto). Si la UC usa otras cantidades, el precio evaluado cambia.</li>
<li><b>Especificaciones.</b> No hay composición, gramaje, solidez ni resistencia exigidas. Costeamos con nuestras
fichas y la propuesta técnica tendrá que declarar nuestras propias especificaciones por prenda, que serán las que
la UC use para inspeccionar las entregas.</li>
<li><b>Plazos y muestras.</b> No hay plazo máximo ni número de muestras. El plazo de {d['comp_plazo']} días hábiles
es un supuesto nuestro y la cantidad de muestras para el 15 de diciembre queda por definir.</li>
</ul>
"""
    return documento("Anexo 6 Playmaker UC", cuerpo)


# ----------------------------------------------------------------------------- impresión

NODE = r"""
const { chromium } = require('playwright');
(async () => {
  const trabajos = JSON.parse(process.argv[1]);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (const t of trabajos) {
    await page.goto('file://' + t.html, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.pdf({
      path: t.pdf, format: 'A4', printBackground: true,
      margin: { top: '16mm', bottom: '18mm', left: '17mm', right: '17mm' },
      displayHeaderFooter: true,
      headerTemplate: '<span></span>',
      footerTemplate: `<div style="width:100%;font-family:Helvetica,Arial,sans-serif;font-size:7px;color:#6E7280;
        padding:0 17mm;display:flex;justify-content:space-between;">
        <span>${t.pie}</span><span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>`,
    });
  }
  await browser.close();
})();
"""


def main():
    d = leer_excel()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        h5, h6 = tmp / "anexo5.html", tmp / "anexo6.html"
        h5.write_text(html_anexo5(d), encoding="utf-8")
        h6.write_text(html_anexo6(d), encoding="utf-8")
        trabajos = [
            {"html": str(h5), "pdf": str(SALIDA_5),
             "pie": "Playmaker SpA, Anexo 5: Oferta económica, canje y patrocinio. Licitación UC 2027 a 2029"},
            {"html": str(h6), "pdf": str(SALIDA_6),
             "pie": "Playmaker SpA, Anexo 6: Fichas técnicas, tolerancias y canasta de evaluación. Licitación UC 2027 a 2029"},
        ]
        subprocess.run(["node", "-e", NODE, json.dumps(trabajos)], check=True)
    print(SALIDA_5.name)
    print(SALIDA_6.name)


if __name__ == "__main__":
    main()
