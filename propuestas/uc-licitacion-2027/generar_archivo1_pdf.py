"""Genera el Archivo 1 de la oferta a la UC, en tamaño carta vertical:

  entrega/Playmaker_UC_Archivo1_Antecedentes_Administrativos.pdf

y los Anexos 1 a 4 sueltos, para firmarlos por separado, en entrega/anexos/, más los respaldos del Anexo 4
(índice y facturas) en un PDF aparte, para adjuntarlos como documento propio.

Contiene los Anexos 1, 2, 3 y 4 de las bases, cada uno con su firma, y el índice de los documentos legales que se
adjuntan (sección 4 de las bases). Los datos que aún faltan quedan marcados en rojo como "Pendiente".

El RUT y el correo de la representante legal y los contactos de las referencias están en privado/archivo1.json, que
no se sube al repositorio (es público); el PDF resultante tampoco. Sin ese archivo, esos datos salen como pendientes.
En el JSON, un dato que falta se escribe {"pendiente": "qué falta"}; un contacto puede ser una lista de partes.

Uso: python3 generar_archivo1_pdf.py
"""
import json
import re
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter, Transformation

from generar_anexos_pdf import css, cabecera, e
from generar_archivo3_pdf import EXTRA_CSS, FECHA, NODE_CARTA, REP_LEGAL, firma, kv

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "entrega" / "Playmaker_UC_Archivo1_Antecedentes_Administrativos.pdf"
ANEXOS = AQUI / "entrega" / "anexos"
SUELTOS = {  # Anexos que también salen en un PDF propio, para firmar por separado
    1: ("Playmaker_UC_Anexo_1_Identificacion_del_Oferente.pdf", "Anexo 1: Identificación del oferente"),
    2: ("Playmaker_UC_Anexo_2_Aceptacion_de_Bases.pdf", "Anexo 2: Declaración de aceptación de bases"),
    3: ("Playmaker_UC_Anexo_3_Integridad_y_Probidad.pdf", "Anexo 3: Conflictos de interés, integridad y probidad"),
    4: ("Playmaker_UC_Anexo_4_Experiencia_y_Capacidad.pdf", "Anexo 4: Experiencia comercial y capacidad operativa"),
}
RESPALDOS_PDF = "Playmaker_UC_Anexo_4_Respaldos.pdf"  # índice y facturas del Anexo 4, en un PDF propio
PRIVADO = AQUI / "privado" / "archivo1.json"
PIE = "Playmaker SpA. Archivo 1: Antecedentes administrativos y requisitos de participación. Licitación UC 2027 a 2029"


class Pendiente(str):
    """Dato que falta: se imprime destacado en rojo."""


def P(t):
    return Pendiente(t)


def cargar(x):
    """Convierte los datos del JSON privado: {"pendiente": ...} pasa a Pendiente; las listas se conservan."""
    if isinstance(x, dict) and "pendiente" in x:
        return P(x["pendiente"])
    if isinstance(x, dict):
        return {k: cargar(y) for k, y in x.items()}
    if isinstance(x, list):
        return [cargar(y) for y in x]
    return x


PRIV = json.loads(PRIVADO.read_text()) if PRIVADO.exists() else {}
REP_RUT = cargar(PRIV.get("rep_rut", {"pendiente": "RUT de la representante legal"}))
REP_CORREO = cargar(PRIV.get("rep_correo", {"pendiente": "correo de la representante legal"}))

OFERENTE = {
    "razon": "Playmaker SpA",
    "rut": "78.333.711-8",
    "domicilio": "Chiloé 1240, comuna de Santiago, Región Metropolitana",
    "personeria": "Estatuto actualizado vigente de Playmaker SpA (se adjunta)",
    "contacto": "Sean Duarte, Gerente General",
    "correo": "sduarte@playmaker.cl",
    "telefono": "+56 9 3928 3323",
    "pais": "Chile",
    "marca": "Playmaker, marca propia del oferente",
    "marca_doc": "Certificado de registro de la marca Playmaker en INAPI (se adjunta)",
    "propietarios": f"{REP_LEGAL}, única accionista (100%)",
    "facturacion": "Factura electrónica emitida en Chile por Playmaker SpA contra cada orden de compra. Atención "
                   "comercial en Chiloé 1240, Santiago, con el Gerente General como contacto directo.",
    # Anexo 4, capacidad operativa
    "capacidad": "6.000 prendas por mes",
    "talleres": "Fábrica propia de Playmaker SpA en Chiloé 1240, Santiago, con un equipo de aproximadamente 15 "
                "confeccionistas y una diseñadora de vestuario, y más de 30 máquinas de costura.",
    "bodega": "Chiloé 1240, Santiago, en el mismo recinto de la fábrica",
    "importacion": "No aplica: fabricación en Chile, en talleres propios.",
}
# Respaldos del Anexo 4 (facturas): van a continuación del anexo, primero un índice y luego cada factura en su página,
# con el documento original incrustado sin modificar (reducido si no cabe). El PDF del respaldo está en privado/;
# "recorte" es el área útil de su página, en puntos PDF [x0, y0, x1, y1]; "emisor" es el RUT de quien la emitió.
RESPALDOS = PRIV.get("respaldos", [])
# Si alguna factura la emitió otra sociedad, el índice declara su relación con el oferente.
RELACION = (cargar(PRIV.get("relacion_emisor", {"pendiente": "relación de la sociedad emisora con el oferente y "
                                                              "documento que la acredite"}))
            if any(r["emisor"] != OFERENTE["rut"] for r in RESPALDOS) else None)
REFERENCIAS = [cargar(r) for r in PRIV.get("referencias", [])] or [
    {"cliente": P("cliente"), "objeto": P("objeto"), "prendas": P("número de prendas"), "periodo": P("período"),
     "contacto": P("nombre, cargo y teléfono o correo")}]

CSS_A1 = """
.a1 h1 { font-size: 20pt; }
.a1 .kv td:first-child { width: 38%; }
.a1 .decl { margin: 2mm 0 0 0; padding: 0; list-style: none; counter-reset: d; }
.a1 .decl li { counter-increment: d; position: relative; padding: 0 0 2.6mm 8mm; color: var(--suave);
               break-inside: avoid; }
.a1 .decl li::before { content: counter(d) "."; position: absolute; left: 0; color: var(--oro); font-weight: 600; }
.a1 .decl b { color: var(--navy); }
.a1 p.intro { font-size: 9pt; color: var(--texto); margin: 3mm 0 3mm; }
.a1 table.ref { table-layout: fixed; }
.a1 table.ref td { font-size: 8pt; }
.a1 .docs td:first-child { width: 7%; color: var(--oro); font-weight: 600; }
.a1 .docs td:nth-child(2) { width: 53%; color: var(--navy); font-weight: 600; }
.a1 .docs td:last-child { color: var(--suave); font-weight: 400; }
.blanco { white-space: normal; }
.hueco { position: relative; margin-top: 5mm; }
.marca { position: absolute; top: 0; left: 0; font-size: 2pt; color: #fff; }
.compacto td { padding-top: 1mm; padding-bottom: 1mm; line-height: 1.36; }
.compacto table.ref td { font-size: 7.6pt; }
.compacto .kv td { font-size: 8pt; }
.compacto .kv td:first-child { width: 33%; }
.compacto p.intro { margin: 2mm 0 2mm; }
.compacto h2 { margin: 4.5mm 0 1.8mm; }
.compacto .firma { margin-top: 8mm; }
.a1 table.respaldos td.monto { text-align: right; white-space: nowrap; }
.a1.respaldo h1 { font-size: 16pt; }
.a1.respaldo p.intro { margin: 1.5mm 0 0; }
.a1.respaldo .hueco { margin-top: 3mm; }
"""


def v(x):
    """Texto escapado; si es un dato pendiente, destacado en rojo. Una lista se une con comas."""
    if isinstance(x, list):
        return ", ".join(v(y) for y in x)
    if isinstance(x, Pendiente):
        return f"<span class='blanco'>Pendiente: {e(x)}</span>"
    return e(x)


def telefonos(html):
    """Evita que un teléfono (+56 9 1234 5678) quede cortado entre dos líneas."""
    return re.sub(r"\+\d+(?: \d+)+", lambda m: m.group(0).replace(" ", "&nbsp;"), html)


def tramos(numeros):
    """[1, 2, 3, 5] pasa a "4.1 a 4.3 y 4.5"."""
    grupos = []
    for n in numeros:
        if grupos and n == grupos[-1][1] + 1:
            grupos[-1][1] = n
        else:
            grupos.append([n, n])
    partes = [f"4.{a}" if a == b else (f"4.{a} y 4.{b}" if b == a + 1 else f"4.{a} a 4.{b}") for a, b in grupos]
    return partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " y " + partes[-1]


def indice_respaldos():
    if not RESPALDOS:
        return ""
    filas = "".join(
        f"<tr><td><b>4.{i}</b></td><td><b>{e(r['cliente'])}</b><br>RUT {e(r['rut_cliente'])}</td>"
        f"<td>N° {e(r['factura'])}<br>{e(r['fecha'])}</td><td>{e(r['detalle'])}</td>"
        f"<td class='monto'>{e(r['neto'])}</td></tr>" for i, r in enumerate(RESPALDOS, 1))
    por_emisor = {}
    for i, r in enumerate(RESPALDOS, 1):
        por_emisor.setdefault(r["emisor"], []).append(i)
    emisores = "; ".join(
        f"{'las facturas' if len(ns) > 1 else 'la factura'} {tramos(ns)}, por "
        f"{'el oferente, ' if rut == OFERENTE['rut'] else ''}Playmaker SpA, RUT {e(rut)}"
        for rut, ns in por_emisor.items())
    relacion = ("" if RELACION is None else
                f"<p class='intro'><b>Continuidad de la marca:</b> {v(RELACION)}</p>")
    return f"""
<section class="nueva a1 compacto">
<div class="eyebrow">Anexo 4, respaldos</div>
<h1>Índice de respaldos de la experiencia comercial</h1>
<p class="intro">Facturas electrónicas a los clientes declarados en el Anexo 4, en el orden de la tabla de referencias.
Cada una va en la página siguiente con su número de respaldo, tal como fue emitida.</p>
<table class="ref respaldos">
<colgroup><col style="width:7%"><col style="width:25%"><col style="width:17%"><col style="width:37%">
<col style="width:14%"></colgroup>
<thead><tr><th>N°</th><th>Cliente</th><th>Factura y fecha</th><th>Detalle</th><th>Monto neto</th></tr></thead>
{filas}</table>
<p class="intro">Emisión: {emisores}. Todas son documentos tributarios electrónicos con timbre del SII, verificables
en www.sii.cl con el RUT del emisor, el folio, la fecha y el monto total.</p>
{relacion}
</section>"""


def anexo(n, titulo, cuerpo, clase=""):
    return f"""
<section class="nueva a1{clase}">
<div class="eyebrow">Anexo {n}</div>
<h1>{e(titulo)}</h1>
{cuerpo}
{firma()}
</section>"""


def secciones():
    o = OFERENTE
    quien = (f"<b>{e(REP_LEGAL)}</b>, RUT {v(REP_RUT)}, en representación legal de <b>{e(o['razon'])}</b>, RUT "
             f"{e(o['rut'])}, con domicilio en Chiloé 1240, Santiago")

    docs = [
        ("1", "Identificación completa de la empresa y RUT", "Anexo 1 y copia del RUT de la sociedad (e-RUT del SII)."),
        ("2", "Constitución jurídica, estatutos y certificado de vigencia",
         "Estatuto actualizado vigente y certificado de vigencia de la sociedad."),
        ("3", "Personería y poderes de representación legal",
         f"Estatuto actualizado vigente, donde consta {REP_LEGAL} como representante legal."),
        ("4", "Estructura de propiedad y controladores relevantes", f"Anexo 1: {REP_LEGAL}, única accionista."),
        ("5", "Declaraciones juradas de los Anexos 2 y 3", "Firmadas por la representante legal."),
        ("6", "Experiencia en dos suministros comparables en los últimos cinco años",
         "Anexo 4, con referencias verificables de clientes institucionales y sus respaldos."),
        ("7", "Licencia de la marca o trazabilidad de origen",
         "Playmaker es marca propia: certificado de registro de la marca en INAPI."),
    ]
    portada = f"""
<section class="a1 portada">
<div class="eyebrow">Archivo 1 de 3</div>
<h1>Antecedentes administrativos y requisitos de participación</h1>
<p class="lead">Oferta de Playmaker SpA a la Pontificia Universidad Católica de Chile, Dirección de Deportes UC, para
el suministro de indumentaria deportiva de sus selecciones por 36 meses.</p>
<div class="ficha">
  <div><span>Oferente</span><b>{e(o['razon'])}</b></div>
  <div><span>RUT</span><b>{e(o['rut'])}</b></div>
  <div><span>Domicilio</span><b>Chiloé 1240, Santiago</b></div>
  <div><span>Fecha</span><b>{e(FECHA)}</b></div>
</div>
<h2>Contenido</h2>
<div class="indice">
  <div><b>1</b><span>Anexo 1: identificación del oferente</span></div>
  <div><b>2</b><span>Anexo 2: declaración de aceptación incondicional de bases</span></div>
  <div><b>3</b><span>Anexo 3: conflictos de interés, integridad y probidad laboral</span></div>
  <div><b>4</b><span>Anexo 4: experiencia comercial y capacidad operativa, con sus respaldos</span></div>
  <div><b>5</b><span>Documentos legales adjuntos</span></div>
</div>
<h2>Antecedentes exigidos en la sección 4 de las bases</h2>
<table class="kv docs">{''.join(f"<tr><td>{a}</td><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in docs)}</table>
<p class="nota">Contacto del proceso: {e(o['contacto'])}, {e(o['telefono'])}, {e(o['correo'])}, playmaker.cl</p>
</section>"""

    a1 = anexo(1, "Identificación del oferente", kv([
        ("Razón social", v(o["razon"])),
        ("RUT", v(o["rut"])),
        ("Domicilio legal y comuna", v(o["domicilio"])),
        ("Representante legal y RUT", f"{e(REP_LEGAL)}, RUT {v(REP_RUT)}"),
        ("Correo de la representante legal", v(REP_CORREO)),
        ("Título o documento de personería", v(o["personeria"])),
        ("Contacto principal del proceso (nombre y cargo)", v(o["contacto"])),
        ("Correo electrónico único de notificaciones", v(o["correo"])),
        ("Teléfono", v(o["telefono"])),
        ("País de fabricación de las prendas", v(o["pais"])),
        ("Marca comercial ofertada", v(o["marca"])),
        ("Documento de autorización de la marca", v(o["marca_doc"])),
        ("Propietarios o controladores relevantes (10% o más de la propiedad)", v(o["propietarios"])),
        ("Mecanismo de facturación y atención comercial en Chile", v(o["facturacion"])),
    ]))

    a2 = anexo(2, "Declaración jurada de aceptación incondicional de bases", f"""
<p class="intro">{quien}, declara bajo juramento:</p>
<ol class="decl">
  <li>Haber revisado minuciosamente las presentes bases de licitación privada, sus anexos y aclaraciones escritas
  emitidas por la UC.</li>
  <li>Aceptar íntegramente y sin reservas todas las condiciones administrativas, técnicas, económicas, de multas y
  contractuales establecidas en el documento.</li>
  <li>Mantener la validez y firmeza de la oferta por el plazo mínimo de 90 días corridos contados desde la fecha de
  cierre de recepción de propuestas.</li>
  <li>Garantizar la veracidad, autenticidad y exactitud de todos los antecedentes y documentos presentados en esta
  licitación.</li>
  <li>Confirmar que la oferta base no contiene condiciones contrapuestas a las bases. Cualquier alternativa comercial
  se presenta en documento separado.</li>
</ol>""")

    a3 = anexo(3, "Declaración jurada de conflictos de interés, integridad y probidad laboral", f"""
<p class="intro">El oferente <b>{e(o['razon'])}</b>, RUT {e(o['rut'])}, representado legalmente por
{e(REP_LEGAL)}, RUT {v(REP_RUT)}, declara expresamente:</p>
<ol class="decl">
  <li><b>Probidad laboral:</b> que la empresa a la que representa no ha sido condenada por prácticas antisindicales o
  por infracción a los derechos fundamentales del trabajador contemplados en el Código del Trabajo durante los dos
  (2) años anteriores a esta fecha.</li>
  <li><b>Inexistencia de conflictos de interés:</b> que no mantiene vínculos personales, familiares (hasta el cuarto
  grado de consanguinidad o segundo de afinidad), comerciales o de propiedad con directivos, profesionales o
  evaluadores de la Dirección de Deportes ni de la Dirección de Compras UC que puedan afectar la imparcialidad de la
  licitación.</li>
  <li><b>Pacto de integridad:</b> que no ha ofrecido, otorgado ni intentado otorgar dádivas, pagos o ventajas
  indebidas a funcionarios de la UC, ni ha participado en acuerdos o conductas colusivas destinadas a alterar la
  libre competencia del proceso.</li>
</ol>""")

    filas = "".join(
        f"<tr><td><b>{v(r['cliente'])}</b></td><td>{v(r['objeto'])}<br>Prendas: {v(r['prendas'])}</td>"
        f"<td>{v(r['periodo'])}</td><td>{telefonos(v(r['contacto']))}</td></tr>" for r in REFERENCIAS)
    contingencia = ("Reserva local de 15% de las cantidades del año para reponer en 10 días hábiles; reposición de "
                    "prendas rechazadas en 3 días hábiles, sin costo para la UC; confirmación de cada orden de compra "
                    "en 2 días hábiles; y aviso a la UC dentro de 48 horas ante caso fortuito o fuerza mayor.")
    lista_respaldos = (f"<p class='nota'>Se adjuntan como respaldo {len(RESPALDOS)} "
                       f"{'factura electrónica' if len(RESPALDOS) == 1 else 'facturas electrónicas'} a los clientes "
                       f"declarados, numeradas desde 4.1 y detalladas en el documento Anexo 4, respaldos de la "
                       f"experiencia comercial.</p>") if RESPALDOS else ""
    respaldos = indice_respaldos() + "".join(f"""
<section class="nueva a1 respaldo">
<div class="eyebrow">Anexo 4, respaldo 4.{i}</div>
<h1>Factura N° {e(r['factura'])} a {e(r['cliente'])}</h1>
<p class="intro">Emitida el {e(r['fecha'])} por Playmaker SpA, RUT {e(r['emisor'])}{
        ', contra la ' + e(r['oc']) if r['oc'] else ''}, por un total de {e(r['total'])} con IVA. Referencia del
Anexo 4: {e(r['referencia'])}.</p>
<div class="hueco" style="height:{alto_mm(r):.0f}mm"><span class="marca">RESPALDO-4-{i}</span></div>
</section>""" for i, r in enumerate(RESPALDOS, 1))
    a4 = anexo(4, "Experiencia comercial y capacidad operativa", clase=" compacto", cuerpo=f"""
<p class="intro">El oferente adjunta la acreditación de suministros de indumentaria deportiva comparables en los
últimos 5 años:</p>
<table class="ref">
<colgroup><col style="width:19%"><col style="width:37%"><col style="width:14%"><col style="width:30%"></colgroup>
<thead><tr><th>Cliente o institución</th><th>Objeto del contrato y número de prendas</th><th>Período de
ejecución</th><th>Contacto verificable (nombre, cargo, teléfono o correo)</th></tr></thead>
{filas}</table>
{lista_respaldos}
<h2>Capacidad operativa declarada</h2>
{kv([
        ("Capacidad mensual de confección y personalización (prendas por mes)", v(o["capacidad"])),
        ("Talleres o fábricas de confección principales", v(o["talleres"])),
        ("Stock permanente o reserva local declarada (lugar de almacenamiento)",
         "Reserva de 15% de las cantidades anuales de la UC, en bodega propia: " + v(o["bodega"]) + "."),
        ("Tiempos promedio de importación y tránsito (días hábiles)", v(o["importacion"])),
        ("Plan de contingencia ante quiebres de stock o emergencias logísticas", e(contingencia)),
    ])}""")

    documentos = """
<section class="nueva a1">
<div class="eyebrow">Sección 5</div>
<h1>Documentos legales adjuntos</h1>
<p class="intro">A continuación de esta página se adjuntan, en este orden:</p>
<ol class="decl">
  <li>Copia del RUT de Playmaker SpA (e-RUT del Servicio de Impuestos Internos).</li>
  <li>Estatuto actualizado vigente de Playmaker SpA, con su constitución, administración y representación legal.</li>
  <li>Certificado de vigencia de la sociedad.</li>
  <li>Certificado de registro de la marca Playmaker en INAPI.</li>
</ol>
</section>"""

    return {"portada": portada, 1: a1, 2: a2, 3: a3, 4: a4, "respaldos": respaldos, "documentos": documentos}


def documento(cuerpo, titulo):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>{e(titulo)}</title>
<style>{css()}{EXTRA_CSS}{CSS_A1}</style></head><body>{cabecera()}{cuerpo}</body></html>"""


PT_MM = 72 / 25.4
ANCHO_MAX, ALTO_MAX = 500, 205 * PT_MM  # espacio para el documento bajo el título del respaldo, en puntos


def escala(r):
    """Reducción del documento del respaldo para que quepa en su página (nunca se amplía)."""
    x0, y0, x1, y1 = r["recorte"]
    return min(1, ANCHO_MAX / (x1 - x0), ALTO_MAX / (y1 - y0))


def alto_mm(r):
    """Alto del hueco que ocupa el documento del respaldo, ya reducido."""
    x0, y0, x1, y1 = r["recorte"]
    return (y1 - y0) * escala(r) / PT_MM + 2


def incrustar_respaldos(salida):
    """Pone cada documento original sobre su hueco, buscando la marca invisible que deja el HTML."""
    if not RESPALDOS:
        return
    bbox = subprocess.run(["pdftotext", "-bbox", str(salida), "-"], capture_output=True, text=True, check=True).stdout
    marcas = {}
    for n, pagina in enumerate(bbox.split("<page ")[1:]):
        for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>RESPALDO-4-(\d+)</word>', pagina):
            marcas[int(m.group(3))] = (n, float(m.group(1)), float(m.group(2)))
    pdf = PdfReader(str(salida))
    out = PdfWriter(clone_from=pdf)
    for i, r in enumerate(RESPALDOS, 1):
        if i not in marcas:
            raise SystemExit(f"No encontré el hueco del respaldo 4.{i} en {salida.name}")
        n, x, y_arriba = marcas[i]
        pagina = out.pages[n]
        alto_pag = float(pagina.mediabox.height)
        ancho_util = float(pagina.mediabox.width) - 2 * x
        x0, y0, x1, y1 = r["recorte"]
        origen = PdfReader(str(PRIVADO.parent / r["archivo"])).pages[r["pagina"] - 1]
        origen.mediabox.lower_left, origen.mediabox.upper_right = (x0, y0), (x1, y1)
        origen.cropbox.lower_left, origen.cropbox.upper_right = (x0, y0), (x1, y1)
        s = escala(r)
        dx = x + (ancho_util - (x1 - x0) * s) / 2 - x0 * s
        dy = (alto_pag - y_arriba) - y1 * s
        pagina.merge_transformed_page(origen, Transformation().scale(s).translate(dx, dy))
    with open(salida, "wb") as f:
        out.write(f)


def a_pdf(html, salida, pie):
    salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / "doc.html"
        h.write_text(html, encoding="utf-8")
        subprocess.run(["node", "-e", NODE_CARTA, json.dumps({"html": str(h), "pdf": str(salida), "pie": pie})],
                       check=True)
    if "RESPALDO-4-" in html:
        incrustar_respaldos(salida)
    print(salida.relative_to(AQUI))


def pendientes():
    def planos(x):
        return [z for y in x for z in planos(y)] if isinstance(x, list) else [x]
    datos = ([REP_RUT, REP_CORREO, RELACION] + list(OFERENTE.values())
             + [x for r in REFERENCIAS for x in planos(list(r.values()))])
    return [x for x in datos if isinstance(x, Pendiente)]


def main():
    s = secciones()
    orden = ["portada", 1, 2, 3, 4, "respaldos", "documentos"]
    a_pdf(documento("".join(s[k] for k in orden), "Playmaker UC Archivo 1 Antecedentes Administrativos"), SALIDA, PIE)
    for n, (nombre, titulo) in SUELTOS.items():
        cuerpo = s[n].replace('<section class="nueva ', '<section class="', 1)  # sin salto de página inicial
        a_pdf(documento(cuerpo, "Playmaker UC " + titulo), ANEXOS / nombre,
              f"Playmaker SpA. {titulo}. Licitación UC 2027 a 2029")
    if RESPALDOS:  # los respaldos del Anexo 4 también salen aparte, para adjuntarlos como documento propio
        titulo = "Anexo 4: Respaldos de la experiencia comercial"
        cuerpo = s["respaldos"].replace('<section class="nueva ', '<section class="', 1)
        a_pdf(documento(cuerpo, "Playmaker UC " + titulo), ANEXOS / RESPALDOS_PDF,
              f"Playmaker SpA. {titulo}. Licitación UC 2027 a 2029")
    faltan = pendientes()
    if faltan:
        print(f"Datos pendientes ({len(faltan)}):")
        for x in faltan:
            print("  " + x)


if __name__ == "__main__":
    main()
