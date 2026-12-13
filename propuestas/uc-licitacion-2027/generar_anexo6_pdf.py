"""Genera el Anexo 6 de la oferta a la UC, para firmar, en tamaño carta vertical:

  entrega/anexos/Playmaker_UC_Anexo_6_Fichas_Tecnicas.pdf

El Anexo 6 de las bases (fichas técnicas, tolerancias y canasta de evaluación) llegó con los valores en blanco. Aquí
Playmaker SpA lo completa con su oferta: los seis lotes de la canasta del Anexo 5 con sus cantidades por año, la tela
de cada lote y los parámetros técnicos, plazos e inspección.

Las cantidades salen de la hoja REQUERIMIENTO 2027-2029 del Excel (recalcularlo antes si cambió algo). Las telas vienen
de las fichas Playmaker de las mismas prendas en otras propuestas. Los valores técnicos que aún no están definidos
(gramajes, tolerancias, solidez, encogimiento, ciclos, muestras) se escriben con P("...") y salen en rojo como
"Pendiente"; al tenerlos, se reemplazan aquí por el texto definitivo.

Uso: python3 generar_anexo6_pdf.py
"""
import json
from collections import OrderedDict
from pathlib import Path

import openpyxl

from generar_anexos_pdf import EXCEL, cabecera, css, e, num
from generar_archivo1_pdf import CSS_A1, P, Pendiente, a_pdf
from generar_archivo3_pdf import EXTRA_CSS, firma

AQUI = Path(__file__).resolve().parent
DATOS = AQUI / "presentacion" / "datos_presentacion.json"
SALIDA = AQUI / "entrega" / "anexos" / "Playmaker_UC_Anexo_6_Fichas_Tecnicas.pdf"
PIE = "Playmaker SpA. Anexo 6: Fichas técnicas, tolerancias y canasta de evaluación. Licitación UC 2027 a 2029"
HOJA_RQ = "REQUERIMIENTO 2027-2029"

# Lotes del Anexo 5, en su orden: prendas y disciplinas que forman cada lote
PRENDAS = OrderedDict([
    ("Buzo institucional (chaqueta y pantalón)", "Todas las selecciones."),
    ("Polera de competencia sublimada",
     "Camisetas de juego de fútbol, fútbol sala, hockey césped y vóleibol; rugby; básquetbol y básquetbol 3x3; "
     "atletismo y cross country; tenis y tenis de mesa; vóleibol playa."),
    ("Short de competencia",
     "Shorts de juego de fútbol, fútbol sala, balonmano, vóleibol, tenis de mesa y escalada; rugby; básquetbol y "
     "básquetbol 3x3; tenis, con bolsillos; vóleibol playa."),
    ("Polera de entrenamiento", "Todas las selecciones."),
    ("Peto de entrenamiento", "Selecciones, para entrenamiento. La planilla de la UC no trae cantidad."),
    ("Prendas especiales por disciplina",
     "Camiseta reforzada de balonmano; polera manga larga de arquero (fútbol, fútbol sala y balonmano) y pantalón "
     "largo de arquero (fútbol sala y balonmano); calza de competencia (atletismo, cross country, escalada y "
     "vóleibol); falda con calza interior (hockey césped y tenis), falda (tenis de mesa) y calzón de vóleibol playa; "
     "polera de algodón de escalada; camiseta de líbero de vóleibol, sin cantidad en la planilla."),
])

# Ficha resumida de cada lote: tela y composición, gramaje y técnica de personalización
FICHAS = OrderedDict([
    ("Buzo institucional (chaqueta y pantalón)", (
        ["Poliéster técnico: chaqueta con cierre completo y pantalón con cintura elasticada. 100% poliéster."],
        P("gramaje"),
        "Escudo y logos UC bordados o con estampado vinílico.")),
    ("Polera de competencia sublimada", (
        ["Línea PRO de Playmaker: tejido técnico sublimable, de secado rápido y con protección solar UV. 100% "
         "poliéster. La camiseta de rugby, en tela de mayor gramaje."],
        P("gramaje"),
        "Sublimación digital en alta definición: diseño, escudo, logos, nombre y número.")),
    ("Short de competencia", (
        ["Microfibra técnica de secado rápido. 100% poliéster."],
        P("gramaje"),
        "Sublimación o estampado vinílico de logos y número.")),
    ("Polera de entrenamiento", (
        ["Poliéster deportivo liviano y respirable, de secado rápido. 100% poliéster."],
        P("gramaje"),
        "Sublimación o estampado vinílico de escudo y logos.")),
    ("Peto de entrenamiento", (
        ["Malla de poliéster liviana y respirable. 100% poliéster."],
        P("gramaje"),
        "Estampado vinílico o sublimación de número y logos.")),
    ("Prendas especiales por disciplina", (
        ["Camisetas de balonmano, arquero y líbero: Línea PRO, 100% poliéster. Calzas, faldas y calzón: poliéster "
         "con elastano, ", P("% de elastano"), ". Polera de escalada: algodón, ", P("composición"), "."],
        P("gramaje por prenda"),
        "Sublimación digital en las camisetas; estampado vinílico en calzas, faldas, calzón y polera de algodón.")),
])


def v(x):
    """Texto escapado; un dato pendiente sale en rojo. Una lista de partes se concatena."""
    if isinstance(x, list):
        return "".join(v(y) for y in x)
    if isinstance(x, Pendiente):
        return f"<span class='blanco'>Pendiente: {e(x)}</span>"
    return e(x)


def cantidades():
    """Prendas por lote y año (2027, 2028, 2029) según la hoja REQUERIMIENTO del Excel."""
    wb = openpyxl.load_workbook(EXCEL, data_only=True, read_only=True)
    q = OrderedDict((lote, [0, 0, 0]) for lote in PRENDAS)
    por_producto = {}
    encabezado = False
    for fila in wb[HOJA_RQ].iter_rows(values_only=True):
        if fila[1] == "DISCIPLINA":
            encabezado = True
            continue
        if not encabezado or not fila[1] or fila[4] not in q:
            continue
        for i in range(3):
            if fila[5 + i] is not None and not isinstance(fila[5 + i], (int, float)):
                raise SystemExit(f"Cantidad no numérica en {HOJA_RQ}: {fila}")
            q[fila[4]][i] += fila[5 + i] or 0
        por_producto[fila[3]] = por_producto.get(fila[3], 0) + (fila[5] or 0)
    datos = json.loads(DATOS.read_text())
    total1 = sum(x[0] for x in q.values())
    if total1 != datos["canasta"]["cantidad"]:
        raise SystemExit(f"La canasta del Excel suma {total1} prendas y la del Anexo 5 {datos['canasta']['cantidad']}. "
                         "¿Está recalculado el Excel y exportados los datos?")
    datos["balonmano"] = por_producto.get("Camiseta de juego balonmano reforzada", 0)
    return q, datos


def html(q, d):
    tot = [sum(x[i] for x in q.values()) for i in range(3)]
    anios23 = tot[1] + tot[2]
    tr = d["tramos"]

    filas_lotes = "".join(
        f"<tr><td class='c'>{i}</td><td><b>{e(lote)}</b><span class='det'>{e(PRENDAS[lote])}</span></td>"
        + "".join(f"<td class='n'>{num(x) if x else 'Sin cantidad'}</td>" for x in q[lote])
        + "</tr>"
        for i, lote in enumerate(PRENDAS, 1))
    filas_fichas = "".join(
        f"<tr><td class='c'>{i}</td><td><b>{e(lote)}</b></td><td>{v(tela)}</td><td>{v(gram)}</td><td>{e(pers)}</td></tr>"
        for i, (lote, (tela, gram, pers)) in enumerate(FICHAS.items(), 1))

    matriz = [
        ("Identificación de lote y disciplina",
         "Seis lotes, los mismos de la canasta del Anexo 5, con las prendas y disciplinas de la sección 1."),
        ("Cantidades referenciales",
         f"Año 1: {num(tot[0])} prendas. Proyección años 2 y 3: {num(anios23)} prendas ({num(tot[1])} en 2028 y "
         f"{num(tot[2])} en 2029)."),
        ("Tabla de tallas y medidas",
         ["Tallas desde XXS a XXXXL en todas las prendas, con el mismo precio. Tabla de medidas en la ficha técnica de "
          "cada muestra. Tolerancia dimensional máxima: ", P("cm"), "."]),
        ("Composición textil y gramaje",
         ["Composición y gramaje de cada lote en la sección 2. Tolerancia de gramaje: ", P("%"), "."]),
        ("Resistencia de costuras y tejido",
         "Costuras reforzadas de seguridad, de doble o triple pespunte, en las zonas de mayor exigencia de cada "
         "prenda. Camiseta de balonmano con costuras reforzadas en hombros y sisas, para resistir agarres."),
        ("Solidez de color y lavado",
         ["Solidez del color al lavado: grado ", P("grado"), " según norma ISO. Encogimiento máximo tras 10 lavados: ",
          P("%"), ". En las prendas sublimadas, el diseño queda en la fibra: no se despega ni se agrieta."]),
        ("Técnicas de personalización",
         ["Sublimación digital en alta definición, estampado vinílico y bordado institucional, según el lote "
          "(sección 2). Escudo y logos UC, nombre y número incluidos en el precio. Resistencia mínima: ",
          P("ciclos de lavado"), "."]),
        ("Diseño y colores oficiales UC",
         "Pantones oficiales de la UC, fijados en el diseño digital y en la muestra patrón con visto bueno de la UC. "
         "Ajustes menores de tono, ubicación o tamaño de las aplicaciones: solo con aprobación escrita de la UC."),
        ("Prendas especiales por disciplina",
         f"Camiseta reforzada de balonmano ({num(d['balonmano'])} prendas el año 1). Vestuario de arqueros: polera manga larga y "
         f"pantalón largo, en colores distintos a los del equipo. Camiseta sublimada de líbero en vóleibol, en color "
         f"contrastante según el reglamento, sin cantidad en la planilla: su precio está en el lote 6."),
        ("Plazo máximo de entrega e hitos",
         f"Hitos: visto bueno de la UC al diseño y a la muestra patrón, orden de compra, producción y entrega. "
         f"Entrega inicial máxima, canasta 2027: {d['plazoIni']} días hábiles desde la orden de compra con los diseños "
         f"y la muestra patrón aprobados. Otras órdenes según su tamaño: hasta {num(tr[0]['hasta'])} prendas, "
         f"{tr[0]['dias']} días hábiles; hasta {num(tr[1]['hasta'])}, {tr[1]['dias']}; hasta {num(tr[2]['hasta'])}, "
         f"{tr[2]['dias']}. Reposiciones: {d['plazoRep']} días hábiles."),
        ("Protocolo de ensayos y muestras",
         ["Muestras físicas de las prendas de cada lote, rotuladas y con su ficha técnica, para las pruebas mecánicas "
          "y de lavado de la UC. Cantidad por categoría: ", P("número de muestras"), "."]),
        ("Criterios de inspección técnica",
         ["Recepción conforme por la UC dentro de 5 días hábiles desde cada entrega. Defecto crítico: impide el uso o "
          "altera la identidad UC (talla distinta de la pedida, escudo, nombre o número errado, rotura o costura "
          "abierta). Defecto mayor: visible, afecta la presentación (mancha, tono distinto de la muestra patrón, "
          "aplicación desplazada o despegada). Defecto menor: no afecta el uso ni la presentación (hilo suelto, "
          "irregularidad leve de terminación). Prendas con defecto crítico o mayor: rechazo y reposición en "
          f"{d['canasta']['rechazadas']} días hábiles, sin costo para la UC. Plan de muestreo: ",
          P("plan de muestreo"), "."]),
        ("Garantía técnica",
         "12 meses por prenda desde la recepción conforme, por defectos de insumos, desteñido, costuras, encogimiento "
         "o desprendimiento de la personalización."),
        ("Origen y fabricación",
         "Fabricación en Chile, en talleres propios de Playmaker SpA. Sin cambios de materiales, insumos, talleres ni "
         "país de origen sin autorización escrita de la UC."),
    ]
    filas_matriz = "".join(f"<tr><td>{e(a)}</td><td>{v(b)}</td></tr>" for a, b in matriz)

    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Playmaker UC Anexo 6 Fichas Técnicas</title>
<style>{css()}{EXTRA_CSS}{CSS_A1}{CSS_A6}</style></head><body>{cabecera()}
<section class="a1 a6">
<div class="eyebrow">Anexo 6</div>
<h1>Fichas técnicas, tolerancias y canasta de evaluación</h1>
<p class="intro">Matriz estructurada del Anexo 6 de las bases, completada por <b>Playmaker SpA</b>, RUT 78.333.711-8,
con las especificaciones de su oferta para cada lote de la canasta del Anexo 5.</p>

<h2>1. Lotes, disciplinas y cantidades referenciales</h2>
<table class="lotes">
<colgroup><col style="width:5%"><col style="width:59%"><col style="width:12%"><col style="width:12%"><col style="width:12%"></colgroup>
<thead><tr><th class="c">Lote</th><th>Categoría de prenda, prendas y disciplinas</th><th class="n">Año 1<br>2027</th>
<th class="n">Año 2<br>2028</th><th class="n">Año 3<br>2029</th></tr></thead>
<tbody>{filas_lotes}
<tr class="tot"><td></td><td>Total canasta</td>{''.join(f"<td class='n'>{num(x)}</td>" for x in tot)}</tr>
</tbody></table>
<p class="nota">Cantidades de la planilla de reposición 2027 a 2029 de la UC, asignadas a cada lote. El año 1 es la
cantidad referencial de la canasta del Anexo 5.</p>

<h2>2. Especificaciones por lote</h2>
<table class="fichas">
<colgroup><col style="width:5%"><col style="width:21%"><col style="width:40%"><col style="width:11%"><col style="width:23%"></colgroup>
<thead><tr><th class="c">Lote</th><th>Categoría de prenda</th><th>Tela y composición textil</th><th>Gramaje g/m²</th>
<th>Personalización</th></tr></thead>
<tbody>{filas_fichas}</tbody></table>

<h2>3. Parámetros técnicos, tolerancias, plazos e inspección</h2>
<table class="matriz">
<colgroup><col style="width:25%"><col style="width:75%"></colgroup>
<thead><tr><th>Parámetro del Anexo 6</th><th>Especificación ofertada por Playmaker SpA</th></tr></thead>
<tbody>{filas_matriz}</tbody></table>
{firma()}
</section></body></html>"""


CSS_A6 = """
.blanco { white-space: normal; }
.a6 h2 { margin: 5mm 0 2mm; }
.a6 table { table-layout: fixed; }
.a6 td { font-size: 7.8pt; padding: 1.4mm 2mm; line-height: 1.38; }
.a6 th { padding: 1.6mm 2mm; }
.a6 td.c, .a6 th.c { text-align: center; color: var(--oro); font-weight: 600; }
.a6 th.c { color: #fff; }
.a6 td b { color: var(--navy); font-weight: 600; }
.a6 .lotes .det { display: block; color: var(--suave); font-size: 7.2pt; }
.a6 .lotes td.n { color: var(--navy); font-weight: 600; }
.a6 .lotes tr.tot td { color: #fff; }
.a6 .matriz td:first-child { font-weight: 600; color: var(--navy); }
.a6 .matriz td:last-child { color: var(--suave); }
.a6 .firma { margin-top: 12mm; }
"""


def pendientes():
    datos = [x for tela, gram, _ in FICHAS.values() for x in (tela if isinstance(tela, list) else [tela]) + [gram]]
    return [x for x in datos if isinstance(x, Pendiente)]


def main():
    q, d = cantidades()
    a_pdf(html(q, d), SALIDA, PIE)
    faltan = pendientes()
    print(f"Pendientes en las fichas por lote: {len(faltan)}; más los de la sección 3 (tolerancias, solidez, "
          f"encogimiento, ciclos, muestras y muestreo).")


if __name__ == "__main__":
    main()
