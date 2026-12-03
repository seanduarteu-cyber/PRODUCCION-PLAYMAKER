"""Contrato de patrocinio y suministro de indumentaria deportiva, temporada 2027, Playmaker y Stade Français.

Uso:
    python3 propuestas/stade-francais-2027/contrato/generar_contrato.py
    node propuestas/stade-francais-2027/contrato/imprimir_pdf.js

Lee Base_Contrato_Stade_Francais_2027.xlsm (la propuesta comercial validada por Sean el 2 de diciembre de 2026:
canje del primer equipo, compras de las categorías, precios y royalty) y escribe contrato.html. imprimir_pdf.js lo
imprime en A4 con número de página: Contrato_Stade_Francais_Playmaker_2027.pdf.
"""

import html
from pathlib import Path

import openpyxl

DIR = Path(__file__).parent
BASE = DIR / "Base_Contrato_Stade_Francais_2027.xlsm"
SALIDA = DIR / "contrato.html"
RECURSOS = "../../_recursos"
ROYALTY = 0.12          # royalty para el club sobre la venta neta de la tienda (presentación enviada al club)
BONO_ROYALTY = 0.20     # adicional si el club recibe el royalty en compras
NOMBRES = {"Camsieta de Seven": "Camiseta de seven sin mangas", "Camiseta de Seven": "Camiseta de seven sin mangas"}

wb = openpyxl.load_workbook(BASE, data_only=True)
pesos = lambda n: "$" + f"{round(n):,}".replace(",", ".")  # noqa: E731
num = lambda n: f"{round(n):,}".replace(",", ".")  # noqa: E731
e = html.escape


def fila_de(ws, texto, col=2):
    return next(r for r in range(1, ws.max_row + 1) if str(ws.cell(r, col).value or "").strip().startswith(texto))


# canje del primer equipo
pe = wb["PRIMER EQUIPO 2027"]
canje, seccion = [], None
for r in range(6, fila_de(pe, "TOTAL CANJE")):
    b = pe.cell(r, 2).value
    if isinstance(b, str) and b.isupper():
        seccion = {"nombre": b.capitalize(), "personas": 0, "filas": []}
        canje.append(seccion)
    elif isinstance(b, str) and b.startswith("Total"):
        continue
    elif b and seccion is not None and (pe.cell(r, 5).value or 0) > 0:
        seccion["personas"] = seccion["personas"] or pe.cell(r, 3).value
        seccion["filas"].append((NOMBRES.get(b.strip(), b.strip()), pe.cell(r, 5).value, pe.cell(r, 6).value.lower(),
                                 pe.cell(r, 7).value, (pe.cell(r, 8).value or 0) + (pe.cell(r, 9).value or 0)))
tc = fila_de(pe, "TOTAL CANJE")
CANJE_U, CANJE_1, CANJE_2 = pe.cell(tc, 5).value, pe.cell(tc, 8).value, pe.cell(tc, 9).value
CANJE = CANJE_1 + CANJE_2

# compras de las categorías
ct = wb["CATEGORÍAS 2027"]
categorias, grupo, cat = [], None, None
for r in range(6, fila_de(ct, "TOTAL CATEGORÍAS")):
    b, c = ct.cell(r, 2).value, ct.cell(r, 3).value
    if isinstance(b, str) and b.isupper() and not c:
        grupo = b.split(" (")[0].capitalize()
    elif isinstance(b, str) and b.startswith("Total"):
        if cat is not None:  # el primer "Total" después de una categoría es el de esa categoría
            cat["monto"] = ct.cell(r, 10).value
            categorias.append(cat)
        cat = None
    elif b and c:
        cat = {"grupo": grupo, "categoria": b.strip(), "jugadores": ct.cell(r, 4).value or 0, "prendas": [], "monto": 0}
    if cat is not None and c and (ct.cell(r, 6).value or 0) > 0:
        corto = c.strip()
        for largo, breve in (("Camiseta de juego ", "camiseta "), ("Short de juego", "short"), ("Medias de juego", "medias")):
            if corto.startswith(largo):
                corto = breve + corto[len(largo):].lower()
        corto = corto.replace("camiseta categorías ", "camiseta ")
        u = ct.cell(r, 5).value
        cat["prendas"].append(corto if u == 1 else f"{corto} ({num(u)})")
categorias = [x for x in categorias if x["jugadores"]]
COMPRAS = ct.cell(fila_de(ct, "TOTAL CATEGORÍAS"), 10).value
assert abs(sum(x["monto"] for x in categorias) - COMPRAS) < 1, (sum(x["monto"] for x in categorias), COMPRAS)
JUGADORES = sum(x["jugadores"] for x in categorias)

# precios
pr = wb["PRECIOS"]
precios, linea = [], None
for r in range(fila_de(pr, "PRODUCTO") + 1, pr.max_row + 1):
    nom, pub = pr.cell(r, 2).value, pr.cell(r, 3).value
    if not nom:
        break
    if pub is None:
        linea = nom.capitalize()
        continue
    precios.append((linea, nom, pub, pr.cell(r, 5).value, pr.cell(r, 7).value))

# tienda
ti = wb["TIENDA OFICIAL 2027"]
tt = fila_de(ti, "TOTAL")
TIENDA_VENTA = ti.cell(tt, 10).value
TIENDA_NETA = round(TIENDA_VENTA / 1.19)
ROY_EST = round(TIENDA_NETA * ROYALTY)

ejemplo_pct = 0.90
ejemplo_canje = round(CANJE * ejemplo_pct)


def tabla(cab, filas, clase=""):
    th = "".join(f"<th>{e(c)}</th>" for c in cab)
    trs = []
    for f in filas:
        if isinstance(f, tuple) and f and f[0] == "__sub__":
            trs.append(f'<tr class="sub"><td colspan="{len(cab)}">{e(f[1])}</td></tr>')
        elif isinstance(f, tuple) and f and f[0] == "__tot__":
            trs.append('<tr class="tot">' + "".join(f"<td>{e(str(x))}</td>" for x in f[1:]) + "</tr>")
        else:
            trs.append("<tr>" + "".join(f"<td>{e(str(x))}</td>" for x in f) + "</tr>")
    return f'<table class="{clase}"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table>'


filas_canje = []
for s in canje:
    filas_canje.append(("__sub__", f"{s['nombre']} ({num(s['personas'])} personas)"))
    for nom, u, sem, p, v in s["filas"]:
        filas_canje.append((nom, num(u), sem, pesos(p), pesos(v)))
filas_canje.append(("__tot__", "Total canje", num(CANJE_U), "", "", pesos(CANJE)))
anexo1 = tabla(["Prenda", "Unidades", "Entrega", "Precio público", "Valor"], filas_canje, "num")

filas_cat, g_ant = [], None
for x in categorias:
    if x["grupo"] != g_ant:
        filas_cat.append(("__sub__", x["grupo"]))
        g_ant = x["grupo"]
    pr_ = x["prendas"]
    lista = pr_[0] if len(pr_) == 1 else ", ".join(pr_[:-1]) + " y " + pr_[-1]
    filas_cat.append((x["categoria"], num(x["jugadores"]), lista[0].upper() + lista[1:], pesos(x["monto"])))
filas_cat.append(("__tot__", "Total categorías", num(JUGADORES), "", pesos(COMPRAS)))
anexo2 = tabla(["Categoría", "Jugadores", "Prendas por jugador (una de cada una)", "Monto (IVA incluido)"], filas_cat,
               "num cat")

filas_pr, l_ant = [], None
for l, nom, pub, ppe, pcat in precios:
    if l != l_ant:
        filas_pr.append(("__sub__", l))
        l_ant = l
    solo_pe = nom.lower().startswith("camiseta") and "primer equipo" in nom.lower()
    filas_pr.append((nom, pesos(pub), pesos(ppe), "No se vende" if solo_pe else pesos(pcat)))
anexo3 = tabla(["Producto", "Precio público", "Precio primer equipo", "Precio categorías"], filas_pr, "num")

hitos = [
    ("Firma del contrato", "Diciembre de 2026", "Ambas partes"),
    ("Confirmación de la cantidad de jugadores de cada categoría", "Hasta el 31 de diciembre de 2026", "Club"),
    ("Emisión de la orden de compra de cada categoría", "Al recibir la confirmación", "Playmaker"),
    ("Aprobación de diseños y aplicaciones", "Hasta el 15 de enero de 2027", "Club"),
    ("Recaudación de fondos y pago único de cada categoría", "Diciembre de 2026 y enero de 2027", "Club y categorías"),
    ("Nómina de cada categoría con jugadores, prendas y tallas", "Hasta el 31 de enero de 2027", "Club"),
    ("Pago del 100% de las compras de las categorías (entrega completa del canje)", "Hasta el 31 de enero de 2027", "Club y categorías"),
    ("Producción de la indumentaria del primer equipo y de las categorías pagadas", "Febrero de 2027", "Playmaker"),
    ("Entrega de la indumentaria de juego del primer equipo", "Hasta el 28 de febrero de 2027", "Playmaker"),
    ("Entrega de las categorías pagadas al 31 de enero", "Desde el 28 de febrero de 2027", "Playmaker"),
    ("Plazo final para pagos atrasados, con entrega proporcional del canje", "Hasta el 31 de marzo de 2027", "Club y categorías"),
    ("Entrega del canje del segundo semestre (camiseta de seven)", "Segundo semestre de 2027, en la fecha que acuerden las partes", "Playmaker"),
    ("Uso o cobro del royalty de la tienda oficial", "Hasta el 31 de diciembre de 2027", "Club"),
]
anexo4 = tabla(["Hito", "Plazo", "Responsable"], hitos)

pct = lambda p: f"{round(p * 100)}%"  # noqa: E731
CONTRATO = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<title>Contrato Playmaker y Stade Français 2027</title>
<style>
  @font-face {{ font-family: "Poppins"; font-weight: 400; src: url("{RECURSOS}/fonts/Poppins-Regular.ttf"); }}
  @font-face {{ font-family: "Poppins"; font-weight: 600; src: url("{RECURSOS}/fonts/Poppins-SemiBold.ttf"); }}
  @font-face {{ font-family: "Playfair"; font-weight: 700; src: url("{RECURSOS}/fonts/PlayfairDisplay-Bold.ttf"); }}
  @font-face {{ font-family: "Playfair"; font-weight: 400; font-style: italic; src: url("{RECURSOS}/fonts/PlayfairDisplay-Italic.ttf"); }}
  :root {{ --navy: #141E3C; --oro: #B1A542; --marfil: #F7F3E7; --texto: #1C2233; --suave: #3A3F52; --gris: #6E7280; --linea: #DCD8CB; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: "Poppins", sans-serif; color: var(--texto); font-size: 9.4pt; line-height: 1.62;
         -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  .encabezado {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 10px;
                border-bottom: 0.6pt solid var(--linea); }}
  .encabezado img.pm {{ height: 26px; }}
  .encabezado img.sf {{ height: 52px; }}
  .kicker {{ margin-top: 20px; font-size: 7.4pt; letter-spacing: 3px; font-weight: 600; color: var(--oro); }}
  h1 {{ font-family: "Playfair"; font-weight: 700; font-size: 21pt; color: var(--navy); line-height: 1.2; margin-top: 6px; }}
  .bajada {{ font-family: "Playfair"; font-style: italic; color: var(--gris); font-size: 11pt; margin-top: 4px; }}
  .comparecen {{ margin-top: 16px; }}
  .comparecen li {{ margin: 6px 0 0 18px; }}
  .blanco {{ color: var(--gris); }}
  .nota {{ margin-top: 14px; background: var(--marfil); padding: 10px 14px; font-size: 8.6pt; color: var(--suave); }}
  h2 {{ font-size: 8.2pt; font-weight: 600; letter-spacing: 2.2px; color: var(--oro); margin-top: 20px; padding-bottom: 4px;
        border-bottom: 0.6pt solid var(--linea); break-after: avoid; }}
  h2 b {{ color: var(--navy); font-weight: 600; }}
  p {{ margin-top: 7px; text-align: justify; }}
  p.c {{ padding-left: 32px; text-indent: -32px; }}
  p.c > b:first-child {{ display: inline-block; width: 32px; text-indent: 0; color: var(--navy); }}
  ul.l {{ margin: 4px 0 0 46px; }}
  ul.l li {{ margin-top: 3px; }}
  .clausula {{ break-inside: auto; }}
  .destacado {{ margin-top: 10px; border: 0.8pt solid var(--oro); padding: 9px 13px; break-inside: avoid; }}
  .destacado b {{ color: var(--navy); }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 8.4pt; line-height: 1.4; }}
  th {{ background: var(--navy); color: #fff; font-weight: 600; font-size: 7.4pt; letter-spacing: 0.6px; text-align: left;
        padding: 6px 7px; }}
  td {{ padding: 5px 7px; border-bottom: 0.5pt solid var(--linea); vertical-align: top; }}
  tr {{ break-inside: avoid; }}
  table.num td:not(:first-child), table.num th:not(:first-child) {{ text-align: right; }}
  table.cat td:nth-child(3), table.cat th:nth-child(3) {{ text-align: left; }}
  table.cat {{ table-layout: fixed; }}
  table.cat th:nth-child(1) {{ width: 24%; }} table.cat th:nth-child(2) {{ width: 11%; }}
  table.cat th:nth-child(3) {{ width: 47%; }} table.cat th:nth-child(4) {{ width: 18%; }}
  tr.sub td {{ background: #EEF0F5; color: var(--navy); font-weight: 600; font-size: 7.8pt; letter-spacing: 0.6px; }}
  tr.tot td {{ background: var(--navy); color: #fff; font-weight: 600; }}
  .anexo {{ break-before: page; }}
  .anexo h1 {{ font-size: 17pt; margin-top: 4px; }}
  .firmas {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10mm; margin-top: 34mm; break-inside: avoid; }}
  .firmas div {{ border-top: 0.7pt solid var(--navy); padding-top: 6px; font-size: 8.6pt; }}
  .firmas b {{ display: block; color: var(--navy); font-size: 9.6pt; }}
  .leyenda {{ font-size: 7.8pt; color: var(--gris); margin-top: 6px; }}
</style></head><body>

<div class="encabezado">
  <img class="pm" src="{RECURSOS}/playmaker_logo_horizontal_navy.png" alt="Playmaker">
  <img class="sf" src="../logos/stade_francais_escudo_negro.png" alt="Stade Français">
</div>
<div class="kicker">CONTRATO PRIVADO</div>
<h1>Contrato de patrocinio y suministro de indumentaria deportiva</h1>
<div class="bajada">Rama de rugby del Club Stade Français, temporada 2027</div>

<div class="comparecen">
<p>En Santiago de Chile, a <span class="blanco">____</span> de diciembre de 2026, comparecen:</p>
<ol>
  <li><b>PLAYMAKER SpA</b>, RUT 78.333.711-8, representada por don <b>Sean Duarte</b>, en su calidad de CEO, cédula de
      identidad 16.471.928-6, ambos con domicilio en Chiloé 1240, Santiago, en adelante <b>"Playmaker"</b>; y</li>
  <li><b>SOC DEPORTIVA STADE FRANCAIS</b>, RUT 71.103.000-K, representada por don <b>Rodrigo del Castillo</b>, cédula de
      identidad 8.734.689-7, en su calidad de presidente de la rama de rugby, ambos con domicilio en Sánchez Fontecilla 498,
      Las Condes, Santiago, en adelante <b>"el Club"</b>.</li>
</ol>
<p>Las partes acuerdan el siguiente contrato de patrocinio y suministro de indumentaria deportiva, en adelante "el Contrato".</p>
</div>
<div class="nota">Este Contrato es un acuerdo privado entre las partes, que lo firman en dos ejemplares del mismo tenor. Sus
anexos forman parte de él. Los valores se expresan en pesos chilenos e incluyen IVA, salvo que se indique otra cosa.</div>

<div class="clausula"><h2><b>PRIMERO.</b> ANTECEDENTES Y OBJETO</h2>
<p class="c"><b>1.1</b>Playmaker diseña, fabrica y comercializa indumentaria deportiva. El Club desarrolla, entre otras
actividades, la rama de rugby, con primeros equipos y categorías formativas, de adultos, galos y galas.</p>
<p class="c"><b>1.2</b>Por este Contrato, Playmaker es patrocinador y proveedor oficial de la indumentaria deportiva de la
rama de rugby del Club, para sus primeros equipos y todas sus categorías, durante la temporada 2027.</p>
<p class="c"><b>1.3</b>El Contrato regula: (a) el canje de indumentaria para el primer equipo masculino; (b) la compra de
indumentaria de todas las categorías; (c) los plazos de confirmación, pago, producción y entrega; (d) la tienda oficial
en modalidad preventa y el royalty a favor del Club; y (e) el uso de la imagen del Club en las acciones comerciales y de
marketing de Playmaker.</p></div>

<div class="clausula"><h2><b>SEGUNDO.</b> VIGENCIA</h2>
<p class="c"><b>2.1</b>El Contrato rige desde su firma hasta el 31 de diciembre de 2027.</p>
<p class="c"><b>2.2</b>Las partes podrán renovarlo para la temporada 2028 de común acuerdo. Antes de contratar a otro
proveedor para 2028, el Club dará a Playmaker la opción de igualar la oferta recibida, dentro de 15 días desde que se la
informe por escrito.</p></div>

<div class="clausula"><h2><b>TERCERO.</b> PATROCINIO, EXCLUSIVIDAD Y USO DE MARCAS</h2>
<p class="c"><b>3.1</b>Playmaker es el proveedor oficial y exclusivo de la indumentaria de juego, entrenamiento y
presentación de la rama de rugby del Club. Durante la vigencia, el Club no contratará a otro proveedor para esas prendas.</p>
<p class="c"><b>3.2</b>Todas las prendas llevarán el isotipo de Playmaker. El Club identificará a Playmaker como proveedor
oficial y patrocinador en su sitio web, redes sociales y comunicaciones de la rama, y en las activaciones de la temporada
(lanzamiento de la camiseta, Día de Francia y eventos del Club), según lo coordinen las partes.</p>
<p class="c"><b>3.3</b>El Club autoriza a Playmaker a usar su nombre, escudo y marcas para producir la indumentaria de este
Contrato, venderla en la tienda oficial y para las acciones comerciales y de marketing de la cláusula cuarta. Playmaker no
venderá productos con las marcas del Club fuera de este Contrato.</p>
<p class="c"><b>3.4</b>Los logos de los auspiciadores del Club que vayan en las prendas son de responsabilidad del Club, que
entregará los archivos y contará con las autorizaciones necesarias.</p></div>

<div class="clausula"><h2><b>CUARTO.</b> USO DE IMAGEN Y ACCIONES DE MARKETING</h2>
<p class="c"><b>4.1</b><b>Autorización.</b> Durante la vigencia, el Club autoriza a Playmaker a usar su nombre, escudo,
colores y la imagen de la rama de rugby (equipos, partidos, eventos e instalaciones) en sus comunicaciones comerciales y de
marketing: sitio web, tienda en línea, redes sociales, catálogos, avisos, material de punto de venta, presentaciones y
propuestas a otros clientes, para dar a conocer que Playmaker es el proveedor oficial del Club.</p>
<p class="c"><b>4.2</b><b>Contenido.</b> El Club facilitará a Playmaker fotos y videos de partidos y eventos de la rama, y
coordinará al menos dos sesiones de fotos y video en la temporada con jugadores y jugadoras vistiendo la indumentaria: una
para el lanzamiento de la camiseta y otra en el segundo semestre. Los jugadores del primer equipo que lo acepten podrán
participar como embajadores de la marca en el lanzamiento de la camiseta y en las preventas.</p>
<p class="c"><b>4.3</b><b>Derechos de imagen de las personas.</b> El Club gestionará las autorizaciones de jugadores, cuerpo
técnico y, en el caso de menores de edad, de sus padres o apoderados, para el uso de su imagen en estas acciones. Playmaker no
usará la imagen de una persona sin esa autorización.</p>
<p class="c"><b>4.4</b><b>Publicaciones conjuntas.</b> El Club publicará y etiquetará a Playmaker en el lanzamiento de la
camiseta, en la apertura y el cierre de cada preventa y en los hitos de la temporada; incluirá el logo de Playmaker, con
enlace a la tienda oficial, en su sitio web; y aceptará publicaciones conjuntas en redes sociales.</p>
<p class="c"><b>4.5</b><b>Presencia en partidos y eventos.</b> Playmaker podrá instalar material de marca (pendones, banderas
o un stand) en los partidos de local del primer equipo y en los eventos del Club, como el Día de Francia y el lanzamiento de la
camiseta, en los lugares que acuerden las partes, para exhibir productos y tomar pedidos de la tienda oficial.</p>
<p class="c"><b>4.6</b><b>Difusión a la comunidad.</b> El Club difundirá las preventas y campañas de Playmaker por sus
propios canales (correo a socios, redes sociales y grupos de cada categoría), al menos al abrir y antes de cerrar cada
preventa. Playmaker no recibirá datos personales de los socios sin su consentimiento.</p>
<p class="c"><b>4.7</b><b>Caso de éxito.</b> Playmaker podrá presentar al Club como cliente y caso de éxito ante otros clubes,
federaciones e instituciones, mostrando la indumentaria y las acciones realizadas, sin revelar las condiciones económicas de
este Contrato.</p>
<p class="c"><b>4.8</b><b>Ediciones especiales.</b> Las partes podrán desarrollar en conjunto productos de edición limitada
para la tienda oficial, como una camiseta del Día de Francia o una línea retro. Sus ventas generan el royalty de la cláusula
décima.</p>
<p class="c"><b>4.9</b><b>Cuidado de la marca.</b> Playmaker usará la imagen del Club respetando su manual de marca. Las piezas
de publicidad pagada que usen la imagen del Club se enviarán antes al coordinador del Club, y se entenderán aprobadas si no hay
respuesta en 3 días hábiles. Al término del Contrato, Playmaker podrá mantener las publicaciones ya hechas, pero no hará
nuevas campañas con la imagen del Club.</p>
<p class="c"><b>4.10</b><b>Sin pagos adicionales.</b> El uso de imagen y las acciones de esta cláusula son parte del
patrocinio y del canje, y no generan pagos adicionales para ninguna de las partes.</p></div>

<div class="clausula"><h2><b>QUINTO.</b> CANJE DE INDUMENTARIA DEL PRIMER EQUIPO MASCULINO</h2>
<p class="c"><b>5.1</b>Playmaker entregará al Club, sin costo y como canje, la indumentaria del primer equipo masculino
(jugadores y cuerpo técnico) detallada en el Anexo 1: {num(CANJE_U)} prendas valorizadas a precio público en
<b>{pesos(CANJE)}</b>.</p>
<p class="c"><b>5.2</b>El canje se otorga en consideración a la compra de la indumentaria de todas las categorías del Club
establecida en la cláusula sexta, y queda sujeto al cumplimiento de los plazos de la cláusula séptima.</p>
<p class="c"><b>5.3</b>La indumentaria de juego del primer equipo estará lista y será entregada a más tardar el 28 de febrero
de 2027. Se entrega completa si al 31 de enero de 2027 está pagado el 100% de las compras de las categorías; si no, se
entrega en proporción a lo comprado y pagado por las categorías, según la cláusula octava. La camiseta de seven se entregará
en el segundo semestre de 2027, en la fecha que acuerden las partes.</p></div>

<div class="clausula"><h2><b>SEXTO.</b> COMPRA DE INDUMENTARIA DE LAS CATEGORÍAS</h2>
<p class="c"><b>6.1</b>El Club exigirá que todas sus categorías compren a Playmaker su indumentaria de juego para la temporada
2027: las categorías menores (de M5 a M18, y galas menores), preintermedia, intermedia, galos y galas. Las cantidades de cada
categoría deben quedar confirmadas antes del término del año 2026. El Anexo 2 detalla los jugadores estimados, las prendas y
el monto de cada categoría, que suman <b>{pesos(COMPRAS)}</b> para {num(JUGADORES)} jugadores.</p>
<p class="c"><b>6.2</b>Las categorías compran al precio categorías del Anexo 3. Estos precios incluyen IVA y se mantienen
fijos durante la temporada 2027. La camiseta de juego del primer equipo no se vende a precio categorías: solo se vende al
primer equipo, a precio primer equipo, y en la tienda oficial, a precio público.</p>
<p class="c"><b>6.3</b>Cada categoría recauda los fondos de sus jugadores y hace un <b>pago único</b> por el total de su
indumentaria, según las cantidades confirmadas. El pago se hace por transferencia a la cuenta que Playmaker indique por
escrito, y Playmaker emite el documento tributario a nombre del Club o de quien indique cada categoría.</p>
<p class="c"><b>6.4</b>El Club es responsable de coordinar, validar y asegurar el cumplimiento de las compras de sus
categorías. Para ello designará un delegado por categoría, que será el contacto con Playmaker para la nómina, las tallas y el
pago.</p></div>

<div class="clausula"><h2><b>SÉPTIMO.</b> CONFIRMACIÓN DE CANTIDADES, PAGOS Y PLAZOS</h2>
<p class="c"><b>7.1</b><b>Confirmación.</b> Antes del término del año 2026, el Club confirmará por escrito la cantidad de
jugadores de cada categoría. Con esa confirmación, Playmaker emitirá la orden de compra de cada categoría con su monto final,
para que cada categoría recaude sus fondos. A más tardar el 31 de enero de 2027, el Club confirmará por escrito la nómina de
cada categoría: cantidad de jugadores, prendas y tallas (de 4 a 4XL). Playmaker pondrá a disposición un set de tallas de
muestra.</p>
<p class="c"><b>7.2</b><b>Diseños.</b> A más tardar el 15 de enero de 2027, el Club aprobará los diseños finales y sus
aplicaciones (escudos, auspiciadores y numeración).</p>
<p class="c"><b>7.3</b><b>Pagos.</b> Durante diciembre de 2026 y enero de 2027, las categorías recaudan los fondos. Al 31 de
enero de 2027 debe estar pagado el <b>100%</b> de las compras de las categorías ({pesos(COMPRAS)} según el Anexo 2, o el monto
final confirmado). Las categorías que no alcancen a pagar a esa fecha pueden hacerlo hasta el 31 de marzo de 2027, con la
entrega proporcional del canje de la cláusula octava.</p>
<p class="c"><b>7.4</b><b>Producción y entrega.</b> Durante febrero de 2027, Playmaker produce la indumentaria del primer
equipo y la de las categorías que hayan pagado. Las categorías pagadas al 31 de enero reciben su indumentaria desde el 28 de
febrero de 2027. Las que paguen después se producen en la tanda siguiente y reciben su indumentaria dentro de 20 días
hábiles desde su pago.</p>
<p class="c"><b>7.5</b><b>Atrasos del Club.</b> Si la confirmación de cantidades, la nómina o la aprobación de diseños se
cumplen después de las fechas indicadas, las fechas de entrega se correrán en los mismos días de atraso. Los atrasos en los
pagos se rigen por la cláusula octava.</p>
<p class="c"><b>7.6</b>Los cambios de talla o de cantidad después de la confirmación se tratan como pedidos adicionales
(cláusula undécima). El calendario completo está en el Anexo 4.</p></div>

<div class="clausula"><h2><b>OCTAVO.</b> ENTREGA DEL CANJE SEGÚN LO PAGADO POR LAS CATEGORÍAS</h2>
<p class="c"><b>8.1</b><b>Entrega completa.</b> Para entregar el 100% del canje del primer equipo, al 31 de enero de 2027 debe
estar pagado el 100% de las compras confirmadas de las categorías.</p>
<p class="c"><b>8.2</b><b>Entrega proporcional.</b> Si a esa fecha no está pagado el 100%, Playmaker entregará el canje en
proporción a lo comprado y pagado por las categorías:</p>
<div class="destacado"><b>Canje que se entrega</b> = canje total del Anexo 1 &nbsp;x&nbsp; (compras pagadas / compras
confirmadas).<br>Por ejemplo, si se pagó el {pct(ejemplo_pct)} de las compras, se entrega canje por {pesos(ejemplo_canje)} y
quedan pendientes {pesos(CANJE - ejemplo_canje)}.</div>
<p class="c"><b>8.3</b>Dentro de la parte que corresponde, el Club elige qué prendas del canje se entregan primero. La
proporción se aplica a todo el canje del Anexo 1, incluida la camiseta de seven del segundo semestre.</p>
<p class="c"><b>8.4</b><b>Pagos posteriores.</b> Las categorías que paguen después del 31 de enero pueden hacerlo hasta el 31
de marzo de 2027. Con cada pago, Playmaker entrega la parte del canje que corresponde, dentro de 20 días hábiles.</p>
<p class="c"><b>8.5</b>Al 31 de marzo de 2027, el canje queda definitivamente en la proporción pagada por las categorías.</p>
<p class="c"><b>8.6</b>Playmaker no entrega la indumentaria de una categoría que no haya pagado.</p></div>

<div class="clausula"><h2><b>NOVENO.</b> TIENDA OFICIAL EN MODALIDAD PREVENTA</h2>
<p class="c"><b>9.1</b>Playmaker opera la tienda oficial del Club en su sitio web, en modalidad preventa: cada socio, hincha
o jugador compra y paga directamente en el sitio, a precio público (Anexo 3).</p>
<p class="c"><b>9.2</b>Cada preventa tiene una fecha de apertura y de cierre acordada con el Club. Playmaker produce al cierre
de cada preventa y despacha dentro de 30 días hábiles desde ese cierre.</p>
<p class="c"><b>9.3</b><b>Despacho a domicilio.</b> Las compras de la tienda se envían al domicilio de cada comprador, y el
costo de envío es de cargo del comprador, que lo conoce al momento de pagar. Las prendas de la tienda no se entregan en las
instalaciones del Club.</p>
<p class="c"><b>9.4</b>Los cambios de talla, garantías y devoluciones de la tienda los atiende Playmaker directamente con cada
comprador, según su política de cambios y la Ley 19.496 sobre protección de los derechos de los consumidores.</p>
<p class="c"><b>9.5</b>Las ventas de la tienda no cuentan para las compras de las categorías ni para el canje. El Club
difundirá cada preventa entre sus socios (correo, redes sociales y eventos), con el enlace y el código QR de la tienda.</p></div>

<div class="clausula"><h2><b>DÉCIMO.</b> ROYALTY A FAVOR DEL CLUB</h2>
<p class="c"><b>10.1</b>Playmaker paga al Club un royalty del <b>{pct(ROYALTY)}</b> sobre la venta neta (sin IVA) de la tienda
oficial, efectivamente pagada y no devuelta.</p>
<p class="c"><b>10.2</b>Al cierre de cada preventa, Playmaker informa al Club las ventas y el royalty generado, y lo liquida
dentro de los 30 días siguientes.</p>
<p class="c"><b>10.3</b>El Club elige recibir el royalty: (a) en dinero, por transferencia; o (b) en compras de indumentaria
Playmaker, en cuyo caso el monto del royalty aumenta en un <b>{pct(BONO_ROYALTY)}</b>.</p>
<p class="c"><b>10.4</b>El royalty corresponde a las ventas de la temporada 2027 y debe cobrarse o usarse a más tardar el 31 de
diciembre de 2027. No se acumula para temporadas siguientes.</p></div>

<div class="clausula"><h2><b>UNDÉCIMO.</b> PEDIDOS ADICIONALES Y REPOSICIONES</h2>
<p class="c"><b>11.1</b>Las prendas adicionales o de reposición se piden por escrito, con su detalle y la orden de compra
correspondiente, a precio categorías o a precio primer equipo, según quién compre.</p>
<p class="c"><b>11.2</b>Plazos de entrega, desde la confirmación y el pago del pedido: hasta 10 prendas, 5 días hábiles; de 11
a 20 prendas, 10 días hábiles; más de 20 prendas, 15 días hábiles.</p></div>

<div class="clausula"><h2><b>DUODÉCIMO.</b> CALIDAD Y GARANTÍA</h2>
<p class="c"><b>12.1</b>Las prendas se fabrican según las fichas de la propuesta gráfica 2027 y los diseños aprobados por el
Club, en tallas de 4 a 4XL.</p>
<p class="c"><b>12.2</b>Playmaker repone sin costo las prendas con defectos de fabricación informados dentro de 30 días desde
su entrega. La garantía no cubre el desgaste normal por uso, los daños propios del juego ni el mal lavado.</p></div>

<div class="clausula"><h2><b>DECIMOTERCERO.</b> COORDINACIÓN Y COMUNICACIONES</h2>
<p class="c"><b>13.1</b>Cada parte designa un coordinador del Contrato: por Playmaker, Javiera de D'Orival
(jdorival@playmaker.cl); por el Club, Christian Huerta (ramarugbystade@gmail.com).</p>
<p class="c"><b>13.2</b>Las confirmaciones, aprobaciones y avisos del Contrato se hacen por escrito, por correo electrónico
entre los coordinadores.</p></div>

<div class="clausula"><h2><b>DECIMOCUARTO.</b> CONFIDENCIALIDAD</h2>
<p class="c"><b>14.1</b>Las condiciones económicas de este Contrato son confidenciales, salvo los precios de la tienda oficial
y la información que cada categoría necesite para su recaudación.</p></div>

<div class="clausula"><h2><b>DECIMOQUINTO.</b> FUERZA MAYOR</h2>
<p class="c"><b>15.1</b>Los atrasos por causas ajenas a las partes, como cortes de suministro, desastres naturales o
restricciones de la autoridad, no constituyen incumplimiento. Las partes acordarán nuevas fechas.</p></div>

<div class="clausula"><h2><b>DECIMOSEXTO.</b> TÉRMINO ANTICIPADO</h2>
<p class="c"><b>16.1</b>El Contrato puede terminar antes de su vencimiento por acuerdo de las partes, o por incumplimiento
grave de una de ellas que no se corrija dentro de 30 días desde el aviso escrito de la otra.</p>
<p class="c"><b>16.2</b>Al término, se liquidan los pagos pendientes, el royalty generado y el canje entregado, según la
cláusula octava.</p></div>

<div class="clausula"><h2><b>DECIMOSÉPTIMO.</b> SOLUCIÓN DE CONTROVERSIAS</h2>
<p class="c"><b>17.1</b>Las partes buscarán resolver de buena fe cualquier diferencia sobre este Contrato, reuniéndose dentro
de los 10 días hábiles siguientes al aviso escrito de cualquiera de ellas.</p>
<p class="c"><b>17.2</b>Si no llegan a acuerdo dentro de 30 días, la diferencia será resuelta por un <b>árbitro arbitrador</b>,
designado de común acuerdo. A falta de acuerdo, lo designará el Centro de Arbitraje y Mediación de la Cámara de Comercio de
Santiago, a petición de cualquiera de las partes. El árbitro fallará en única instancia y sin forma de juicio, según lo que su
prudencia y equidad le dicten. Contra sus resoluciones no procederá recurso alguno, a los que las partes renuncian, salvo
aquellos que la ley declare irrenunciables.</p>
<p class="c"><b>17.3</b>Para todos los efectos de este Contrato, las partes fijan su domicilio en la ciudad de Santiago.</p></div>

<div class="clausula"><h2><b>DECIMOCTAVO.</b> EJEMPLARES</h2>
<p class="c"><b>18.1</b>El Contrato se firma en dos ejemplares del mismo tenor, quedando uno en poder de cada parte. Forman
parte de él el Anexo 1 (canje del primer equipo), el Anexo 2 (compras de las categorías), el Anexo 3 (lista de precios 2027)
y el Anexo 4 (calendario).</p></div>

<div class="firmas">
  <div><b>Sean Duarte</b>CEO<br>Playmaker SpA<br>RUT 78.333.711-8</div>
  <div><b>Rodrigo del Castillo</b>Presidente de la rama de rugby<br>Soc Deportiva Stade Francais<br>RUT 71.103.000-K</div>
  <div><b>Christian Huerta</b>Gerente Deportivo<br>Club Rugby Stade Francais<br>RUT 8.824.341-2</div>
</div>

<section class="anexo">
<div class="kicker">ANEXO 1</div><h1>Canje de indumentaria del primer equipo masculino</h1>
<p>Valores a precio público, IVA incluido. Primer semestre: {pesos(CANJE_1)}. Segundo semestre: {pesos(CANJE_2)}.</p>
{anexo1}
</section>

<section class="anexo">
<div class="kicker">ANEXO 2</div><h1>Compras de las categorías</h1>
<p>Jugadores estimados y monto de cada categoría a precio categorías, IVA incluido. Las cantidades finales se confirman a
más tardar el 31 de diciembre de 2026 (cláusula 7.1). Cada categoría hace un pago único.</p>
{anexo2}
<p class="leyenda">Pago del 100% al 31 de enero de 2027 para la entrega completa del canje del primer equipo. Si no, el canje
se entrega en proporción a lo pagado (cláusula octava); los pagos atrasados se reciben hasta el 31 de marzo de 2027.</p>
</section>

<section class="anexo">
<div class="kicker">ANEXO 3</div><h1>Lista de precios 2027</h1>
<p>Precios por prenda, IVA incluido. Precio público: tienda oficial (socios e hinchas). Precio primer equipo: compras de los
jugadores del primer equipo fuera del canje. Precio categorías: compra única de cada categoría. La camiseta de juego del
primer equipo solo se vende al primer equipo y en la tienda oficial.</p>
{anexo3}
</section>

<section class="anexo">
<div class="kicker">ANEXO 4</div><h1>Calendario de la temporada 2027</h1>
{anexo4}
</section>

</body></html>
"""
SALIDA.write_text(CONTRATO, encoding="utf-8")
print(f"OK  {SALIDA.name}: canje {pesos(CANJE)}, compras {pesos(COMPRAS)} ({len(categorias)} categorías, {JUGADORES} "
      f"jugadores), {len(precios)} precios, royalty estimado {pesos(ROY_EST)}")
