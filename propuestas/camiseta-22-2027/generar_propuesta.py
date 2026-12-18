"""Propuesta comercial de la camiseta oficial de la hinchada de Camiseta 22 (PDF, A4).

Uso (desde cualquier carpeta):
    python3 propuestas/camiseta-22-2027/escudo_cuello_22.py
    (cd propuestas/camiseta-22-2027 && python3 ../reemplazar_logos.py logos.json)
    python3 propuestas/camiseta-22-2027/generar_propuesta.py

Toma el montaje final (img/con_logos/camiseta_hincha.jpg), recorta los detalles y el logo de la banda,
escribe propuesta.html y la imprime a Propuesta_Comercial_Camiseta_22_2027.pdf.
Precios: camiseta nivel Oro en dos versiones, dados por Playmaker para esta propuesta (IVA incluido, desde 10 unidades).
"""

import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

DIR = Path(__file__).parent
MONTAJE = DIR / "img" / "con_logos" / "camiseta_hincha.jpg"
IMG = DIR / "img" / "propuesta"
HTML = DIR / "propuesta.html"
PDF = DIR / "Propuesta_Comercial_Camiseta_22_2027.pdf"
FECHA = "Santiago, 18 de diciembre de 2026"

# la propuesta es solo en nivel Oro: tela y dos versiones (IVA incluido, por unidad)
TELA_ORO = ["Tela PRO con trama, suave y confortable",
            "Espalda en tela microperforada para mejor respirabilidad",
            "Tecnología Special Dry de secado rápido",
            "Sublimación total del diseño"]
VERSIONES = [  # (título, detalle, valor)
    ("Camiseta Oro", "Sin escudo pro ni logo autentificador: el escudo de la banda va sublimado en la tela, junto con "
     "el resto del diseño.", 21900),
    ("Camiseta Oro con escudo pro y logo autentificador", "Suma el escudo pro de la banda y el logo autentificador, "
     "la terminación de una camiseta oficial.", 24900),
]

DETALLES = [  # (archivo, caja en el montaje, título, texto)
    ("det_cuello.jpg", (436, 70, 696, 330), "Cuello",
     "Cinta interior negra con PLAYMAKER e isotipos, y el escudo de la banda con el 22 del logo."),
    ("det_escudo.jpg", (616, 310, 816, 510), "Escudo de la banda",
     "Al pecho izquierdo, sobre la franja roja, con tres estrellas."),
    ("det_franjas.jpg", (300, 690, 800, 1000), "Franjas ilustradas",
     "Rojo y verde con la hinchada dibujada en línea negra."),
    ("det_manga.jpg", (816, 300, 1086, 640), "Mangas",
     "Verdes, ilustradas, con vivo blanco en la costura y puño negro."),
]

pesos = lambda n: "$" + f"{n:,}".replace(",", ".")


def preparar_imagenes():
    IMG.mkdir(parents=True, exist_ok=True)
    img = Image.open(MONTAJE).convert("RGB")
    a = np.asarray(img)
    # camiseta sin fondo (para la portada negra): blanco de estudio conectado con el borde de la imagen
    # (incluye la sombra gris suave bajo el ruedo: clara y sin color)
    ai = a.astype(int)
    claro = ((ai.min(axis=2) > 180) & (ai.max(axis=2) - ai.min(axis=2) < 24)).astype(np.uint8)
    _, et = cv2.connectedComponents(claro, connectivity=4)
    borde = set(np.unique(np.concatenate([et[0], et[-1], et[:, 0], et[:, -1]]))) - {0}
    fondo = np.isin(et, list(borde))
    alfa = cv2.GaussianBlur((~fondo).astype(np.float32), (0, 0), 0.8)
    rgba = np.dstack([a, (np.clip(alfa, 0, 1) * 255).astype(np.uint8)])
    ys, xs = np.nonzero(~fondo)
    Image.fromarray(rgba, "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)).save(IMG / "camiseta_sin_fondo.png")
    img.save(IMG / "camiseta.jpg", quality=92)
    for archivo, caja, _t, _x in DETALLES:
        img.crop(caja).save(IMG / archivo, quality=92)
    # logo CAMISETA22 del pecho: todo lo que encierra su contorno blanco
    x0, y0, x1, y1 = 280, 545, 810, 700
    z = a[y0:y1, x0:x1]
    blanco = (z.min(axis=2) > 150).astype(np.uint8)
    n, et, st, _ = cv2.connectedComponentsWithStats(blanco, connectivity=8)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    f = np.pad((et == k).astype(np.uint8), 1)
    cv2.floodFill(f, None, (0, 0), 2)
    lleno = (f[1:-1, 1:-1] != 2).astype(np.float32)
    alfa = cv2.GaussianBlur(lleno, (0, 0), 0.6)
    ys, xs = np.nonzero(lleno)
    logo = np.dstack([z, (np.clip(alfa, 0, 1) * 255).astype(np.uint8)])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(logo, "RGBA").save(IMG / "logo_camiseta22.png")


CSS = """
@font-face { font-family: "Poppins"; font-weight: 400; src: url("../_recursos/fonts/Poppins-Regular.ttf"); }
@font-face { font-family: "Poppins"; font-weight: 600; src: url("../_recursos/fonts/Poppins-SemiBold.ttf"); }
@font-face { font-family: "Playfair"; font-weight: 700; src: url("../_recursos/fonts/PlayfairDisplay-Bold.ttf"); }
@font-face { font-family: "Playfair"; font-weight: 400; font-style: italic; src: url("../_recursos/fonts/PlayfairDisplay-Italic.ttf"); }
@page { size: A4; margin: 0; }
:root { --negro: #111111; --texto: #1A1A1A; --suave: #3A3A3A; --gris: #6B6B6B; --linea: #DADADA; --fondo: #F4F4F2;
        --rojo: #E3090D; --verde: #14B720; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: "Poppins", sans-serif; color: var(--texto); -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; padding: 18mm 18mm 0; background: #fff; }
.page:last-child { page-break-after: auto; }
.cab { display: flex; justify-content: space-between; font-size: 6.6pt; letter-spacing: 2.4px; padding-bottom: 7px; border-bottom: 1pt solid var(--negro); }
.cab b { color: var(--negro); font-weight: 600; } .cab span { color: var(--gris); }
.pie { position: absolute; left: 18mm; right: 18mm; bottom: 11mm; display: flex; align-items: center; justify-content: space-between;
       border-top: 0.6pt solid var(--linea); padding-top: 6px; font-size: 5.6pt; letter-spacing: 1.6px; color: var(--gris); }
.pie img { height: 9px; filter: brightness(0); }
.pie .num { font-family: "Playfair"; font-weight: 700; font-size: 8.5pt; letter-spacing: 0; color: var(--negro); }
h1 { font-family: "Playfair"; font-weight: 700; font-size: 23pt; color: var(--negro); margin-top: 14px; line-height: 1.15; }
.bajada { font-family: "Playfair"; font-style: italic; font-size: 10.5pt; color: var(--gris); margin-top: 6px; }
h2 { font-size: 7.4pt; font-weight: 600; letter-spacing: 2.4px; color: var(--negro); margin-top: 18px; padding-bottom: 5px; border-bottom: 1pt solid var(--negro); }
.intro { font-size: 9pt; line-height: 1.65; margin-top: 10px; color: var(--suave); }
.leyenda { font-size: 7pt; color: var(--gris); margin-top: 8px; line-height: 1.5; }
.tarjetas { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 12px; }
.tarjetas > div { background: var(--fondo); padding: 12px 14px; border-radius: 3px; }
.tarjetas b { display: flex; align-items: center; gap: 7px; font-size: 6.6pt; letter-spacing: 2px; color: var(--negro); font-weight: 600; }
.tarjetas b i { width: 7px; height: 7px; border-radius: 50%; background: var(--rojo); flex: none; }
.tarjetas > div:nth-child(even) b i { background: var(--verde); }
.tarjetas p { font-size: 8.2pt; line-height: 1.55; color: var(--suave); margin-top: 5px; }
.paleta { display: flex; gap: 10px; margin-top: 12px; }
.paleta div { flex: 1; }
.paleta i { display: block; height: 16mm; border-radius: 3px; border: 0.6pt solid var(--linea); }
.paleta b { display: block; font-size: 7.6pt; margin-top: 5px; color: var(--negro); }
.paleta span { font-size: 6.8pt; color: var(--gris); letter-spacing: 1px; }
/* ficha */
.ficha { display: grid; grid-template-columns: 96mm 1fr; gap: 9mm; margin-top: 14px; }
.ficha .foto { background: var(--fondo); border-radius: 4px; padding: 8mm 7mm; display: flex; align-items: center; justify-content: center; height: 150mm; }
.ficha .foto img { width: 100%; }
.specs > div { padding: 8px 0 9px; border-bottom: 0.6pt solid var(--linea); }
.specs > div:first-child { padding-top: 0; }
.specs b { display: block; font-size: 6.4pt; letter-spacing: 2px; color: var(--negro); font-weight: 600; }
.specs p { font-size: 8.1pt; line-height: 1.5; color: var(--suave); margin-top: 3px; }
.specs .tallas { font-family: "Playfair"; font-weight: 700; font-size: 15pt; color: var(--negro); margin-top: 2px; }
.indice { margin-top: 8px; }
.indice div { display: flex; justify-content: space-between; font-size: 8.6pt; color: var(--suave); padding: 6px 0; border-bottom: 0.5pt dotted var(--linea); }
.indice b { font-family: "Playfair"; font-weight: 700; color: var(--negro); }
/* detalles */
.detalles { display: grid; grid-template-columns: 1fr 1fr; gap: 9mm 8mm; margin-top: 14px; }
.detalles .foto { height: 68mm; border-radius: 4px; overflow: hidden; background: var(--fondo); }
.detalles .foto img { width: 100%; height: 100%; object-fit: cover; }
.detalles b { display: block; font-size: 6.6pt; letter-spacing: 2px; color: var(--negro); font-weight: 600; margin-top: 8px; }
.detalles p { font-size: 8.1pt; line-height: 1.5; color: var(--suave); margin-top: 3px; }
/* valores */
.tela-oro { margin-top: 14px; border: 0.6pt solid var(--linea); border-radius: 4px; overflow: hidden; padding-bottom: 10px; }
.tope { height: 5px; background: linear-gradient(90deg, #A8841C, #F0D677 50%, #B8922A); }
.tela-oro b { display: block; font-size: 6.6pt; letter-spacing: 2px; color: var(--negro); font-weight: 600; margin: 10px 14px 0; }
.tela-oro ul { list-style: none; display: grid; grid-template-columns: 1fr 1fr; gap: 0 14px; margin: 6px 14px 0; }
.tela-oro li { font-size: 8pt; color: var(--suave); padding: 4px 0 4px 13px; position: relative; line-height: 1.4; }
.tela-oro li::before { content: ""; position: absolute; left: 0; top: 9px; width: 6px; height: 6px; border-radius: 50%; background: #C9A43A; }
.versiones { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 10px; }
.versiones > div { border: 0.6pt solid var(--linea); border-radius: 4px; display: flex; flex-direction: column; overflow: hidden; padding-bottom: 14px; }
.versiones .pro { background: var(--negro); border-color: var(--negro); color: #fff; }
.versiones small { font-size: 6pt; letter-spacing: 2px; color: var(--gris); font-weight: 600; margin: 12px 14px 0; }
.versiones h3 { font-family: "Playfair"; font-weight: 700; font-size: 14pt; color: var(--negro); margin: 3px 14px 0; line-height: 1.2; }
.versiones p { font-size: 8pt; line-height: 1.5; color: var(--suave); margin: 7px 14px 0; flex: 1; }
.versiones .precio { margin: 12px 14px 0; padding-top: 10px; border-top: 0.6pt solid var(--linea); }
.versiones .precio strong { font-family: "Playfair"; font-weight: 700; font-size: 22pt; color: var(--negro); }
.versiones .precio span { display: block; font-size: 6.6pt; color: var(--gris); margin-top: 1px; }
.versiones .pro small { color: #D9B85A; } .versiones .pro h3, .versiones .pro .precio strong { color: #fff; }
.versiones .pro p, .versiones .pro .precio span { color: #CFCFCF; } .versiones .pro .precio { border-top-color: rgba(255,255,255,.2); }
.chip { display: inline-block; font-size: 6.2pt; letter-spacing: 1.4px; font-weight: 600; color: #fff; background: var(--negro); padding: 4px 8px; border-radius: 2px; margin-top: 12px; }
table.tabla { width: 100%; border-collapse: collapse; margin-top: 10px; }
table.tabla th { background: var(--negro); color: #fff; font-size: 6pt; letter-spacing: 1.1px; font-weight: 600; text-align: left; padding: 6px 8px; }
table.tabla th.n, table.tabla td.n { text-align: right; white-space: nowrap; }
table.tabla td { font-size: 8pt; padding: 6px 8px; border-bottom: 0.6pt solid var(--linea); vertical-align: top; line-height: 1.4; color: var(--suave); }
table.tabla td.b { font-weight: 600; color: var(--negro); white-space: nowrap; }
/* modalidades */
.modalidades { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 14px; }
.modalidades > div { border-radius: 4px; padding: 14px 15px 16px; }
.modalidades .a { background: var(--fondo); }
.modalidades .b { background: var(--negro); color: #fff; }
.modalidades small { font-size: 6.2pt; letter-spacing: 2px; font-weight: 600; color: var(--rojo); }
.modalidades .b small { color: #4BE35A; }
.modalidades h3 { font-family: "Playfair"; font-weight: 700; font-size: 15pt; margin-top: 4px; line-height: 1.2; }
.modalidades p { font-size: 8.1pt; line-height: 1.55; margin-top: 8px; color: var(--suave); }
.modalidades .b p { color: #D0D0D0; }
.modalidades ul { list-style: none; margin-top: 10px; }
.modalidades li { font-size: 7.9pt; line-height: 1.45; padding: 5px 0 5px 14px; position: relative; border-top: 0.6pt solid var(--linea); color: var(--suave); }
.modalidades .b li { border-top-color: rgba(255,255,255,.18); color: #E6E6E6; }
.modalidades li::before { content: ""; position: absolute; left: 0; top: 10px; width: 6px; height: 6px; border-radius: 50%; background: var(--rojo); }
.modalidades .b li::before { background: var(--verde); }
.pasos { margin-top: 12px; }
.pasos > div { display: grid; grid-template-columns: 12mm 1fr; padding: 9px 0; border-bottom: 0.6pt solid var(--linea); }
.pasos em { font-family: "Playfair"; font-style: normal; font-weight: 700; font-size: 15pt; color: var(--negro); line-height: 1; }
.pasos b { font-size: 8.6pt; color: var(--negro); }
.pasos p { font-size: 7.9pt; line-height: 1.5; color: var(--suave); margin-top: 2px; }
/* portada y cierre */
.oscura { background: var(--negro); color: #fff; text-align: center; }
.oscura::after { content: ""; position: absolute; inset: 9mm; border: 0.5pt solid rgba(255,255,255,.3); pointer-events: none; }
.oscura .pie { border-top-color: rgba(255,255,255,.25); color: #BDBDBD; }
.oscura .pie img { filter: none; }
.oscura .pie .num { color: #fff; }
.portada { padding-top: 22mm; }
.logos { display: flex; justify-content: center; align-items: center; gap: 22px; }
.logos img.pm { height: 26px; }
.logos i { width: 0.6pt; height: 52px; background: rgba(255,255,255,.4); }
.logos img.banda { height: 50px; }
.kicker { margin-top: 13mm; font-size: 8.3pt; font-weight: 600; letter-spacing: 4px; color: #BDBDBD; }
.oscura h1 { color: #fff; font-size: 30pt; margin-top: 10px; }
.oscura .sub { font-family: "Playfair"; font-style: italic; font-size: 11.5pt; color: #D0D0D0; margin: 10px auto 0; width: 140mm; line-height: 1.5; }
.tricolor { display: flex; width: 36mm; height: 2.4pt; margin: 9mm auto 0; }
.tricolor i { flex: 1; } .tricolor i:nth-child(1) { background: var(--rojo); } .tricolor i:nth-child(2) { background: var(--verde); } .tricolor i:nth-child(3) { background: #fff; }
.portada .camiseta { height: 104mm; margin: 7mm auto 0; display: block;
                     filter: drop-shadow(0 0 7mm rgba(255,255,255,.10)); }
.cifras-portada { display: flex; justify-content: center; margin: 7mm auto 0; width: 165mm; }
.cifras-portada div { flex: 1; padding: 0 8px; border-right: 0.6pt solid rgba(255,255,255,.35); }
.cifras-portada div:last-child { border-right: 0; }
.cifras-portada b { display: block; font-family: "Playfair"; font-weight: 700; font-size: 18pt; color: #fff; }
.cifras-portada span { font-size: 7.2pt; letter-spacing: .6px; color: #BDBDBD; }
.firma { margin-top: 9mm; }
.firma small { display: block; font-size: 6.8pt; letter-spacing: 3px; color: #BDBDBD; font-weight: 600; margin-bottom: 5px; }
.firma b { display: block; font-family: "Playfair"; font-weight: 700; font-size: 14pt; color: #fff; }
.firma span { display: block; font-size: 8pt; color: #BDBDBD; margin-top: 3px; }
.cierre { padding-top: 24mm; }
.cierre .kicker { margin-top: 14mm; }
.pasos-cierre { width: 140mm; margin: 13mm auto 0; text-align: left; }
.pasos-cierre > div { display: flex; gap: 16px; padding: 13px 0; border-bottom: 0.6pt solid rgba(255,255,255,.2); }
.pasos-cierre em { font-family: "Playfair"; font-style: normal; font-weight: 700; font-size: 19pt; color: #fff; width: 32px; flex: none; }
.pasos-cierre b { display: block; font-size: 10pt; color: #fff; }
.pasos-cierre p { font-size: 8.2pt; color: #C8C8C8; margin-top: 3px; line-height: 1.5; }
.cierre .lema { font-family: "Playfair"; font-style: italic; font-size: 15pt; color: #fff; margin-top: 15mm; }
"""


def cab(izq):
    return f'<div class="cab"><b>{izq}</b><span>PROPUESTA COMERCIAL CAMISETA 22 2027</span></div>'


def pie(n, oscura=False):
    logo = "playmaker_logo_horizontal_blanco.png" if oscura else "playmaker_logo_horizontal_navy.png"
    return (f'<div class="pie"><span>UN CLUB, UNA FAMILIA.</span><img src="../_recursos/{logo}" alt="Playmaker">'
            f'<span class="num">{n:02d}</span></div>')


def paginas():
    desde = pesos(min(v for *_x, v in VERSIONES))
    firma = f"""<div class="firma"><small>PRESENTADA POR</small><b>Sean Duarte</b>
      <span>Gerente General, Playmaker SpA</span><span>+56 9 3928 3323, sduarte@playmaker.cl, playmaker.cl</span>
      <span>{FECHA}</span></div>"""
    p = []
    # 1. portada
    p.append(f"""<section class="page oscura portada">
  <div class="logos"><img class="pm" src="../_recursos/playmaker_logo_horizontal_blanco.png" alt="Playmaker"><i></i>
    <img class="banda" src="img/propuesta/logo_camiseta22.png" alt="Camiseta 22"></div>
  <div class="kicker">PROPUESTA COMERCIAL 2027</div>
  <h1>Camiseta oficial de la hinchada</h1>
  <div class="sub">Diseño, fabricación y venta de la camiseta de Camiseta 22 para sus fans</div>
  <div class="tricolor"><i></i><i></i><i></i></div>
  <img class="camiseta" src="img/propuesta/camiseta_sin_fondo.png" alt="Camiseta oficial de la hinchada de Camiseta 22">
  <div class="cifras-portada">
    <div><b>{desde}</b><span>por camiseta, desde, IVA incluido</span></div>
    <div><b>10</b><span>unidades, pedido mínimo</span></div>
    <div><b>4 a 4XL</b><span>curva completa de tallas</span></div>
  </div>
  {firma}
  {pie(1, True)}
</section>""")
    # 2. sobre esta propuesta
    p.append(f"""<section class="page">
  {cab("SECCIÓN 01")}
  <h1>Sobre esta propuesta</h1>
  <p class="intro">Camiseta 22 nos encargó la camiseta oficial de su hinchada. En este documento Playmaker presenta el diseño,
  su ficha técnica, la camiseta nivel Oro en sus dos versiones con sus valores, y dos formas de llevar la camiseta a los fans: la compra directa de
  la banda o una preventa oficial en playmaker.cl.</p>
  <p class="intro">El diseño toma los colores de la banda y a su propia gente: las franjas del pecho y las mangas están
  ilustradas con la hinchada. Todo va sublimado, de modo que la gráfica es parte de la tela y no una aplicación encima.</p>
  <h2>PALETA DE LA BANDA</h2>
  <div class="paleta">
    <div><i style="background:#111111"></i><b>Negro</b><span>#111111</span></div>
    <div><i style="background:#E3090D"></i><b>Rojo</b><span>#E3090D</span></div>
    <div><i style="background:#14B720"></i><b>Verde</b><span>#14B720</span></div>
    <div><i style="background:#FFFFFF"></i><b>Blanco</b><span>#FFFFFF</span></div>
  </div>
  <h2>CRITERIOS DE LA PROPUESTA</h2>
  <div class="tarjetas">
    <div><b><i></i>IDENTIDAD</b><p>Logo Camiseta 22 al centro del pecho, escudo de la banda al pecho izquierdo e isotipo
      Playmaker al pecho derecho, a partir del material gráfico de la banda.</p></div>
    <div><b><i></i>IMPRESIÓN</b><p>Sublimación total: el diseño no se despega, no se agrieta ni pierde color con el uso o
      el lavado.</p></div>
    <div><b><i></i>TALLAJE</b><p>Curva completa de 4 a 4XL, para que la camiseta llegue a toda la hinchada, de niños a
      adultos.</p></div>
    <div><b><i></i>PRODUCCIÓN</b><p>Fabricación a pedido en planta propia en Santiago, con control directo de diseño,
      sublimación, corte y confección.</p></div>
  </div>
  <h2>CONTENIDO</h2>
  <div class="indice">
    <div><span>Ficha de la camiseta</span><b>03</b></div><div><span>Detalles del diseño</span><b>04</b></div>
    <div><span>Camiseta nivel Oro: versiones, valores y condiciones</span><b>05</b></div>
    <div><span>Modalidades de venta: compra directa y preventa</span><b>06</b></div>
    <div><span>Próximos pasos</span><b>07</b></div>
  </div>
  <h2>NOTA</h2>
  <p class="intro">Las imágenes son montajes de referencia del diseño. Los colores finales se confirman contra muestra física
  de tela antes de producción, y la ubicación de logos y escudos se ajusta según lo que indique la banda.</p>
  {pie(2)}
</section>""")
    # 3. ficha
    p.append(f"""<section class="page">
  {cab("FICHA 01")}
  <h1>Camiseta oficial de la hinchada</h1>
  <div class="bajada">Negra con franjas rojas y verdes ilustradas con la hinchada, mangas verdes y cuello en V</div>
  <div class="ficha">
    <div class="foto"><img src="img/propuesta/camiseta_sin_fondo.png" alt="Camiseta oficial de la hinchada, vista frontal"></div>
    <div class="specs">
      <div><b>TALLAS</b><div class="tallas">4 a 4XL</div></div>
      <div><b>CUELLO</b><p>Cuello en V negro con borde verde. Cinta interior negra con PLAYMAKER e isotipos, y escudo de
        la banda impreso en el interior de la espalda.</p></div>
      <div><b>CUERPO</b><p>Negro, con tres franjas verticales (roja, verde y roja) ilustradas con la hinchada en línea
        negra.</p></div>
      <div><b>MANGAS</b><p>Raglán verdes, ilustradas con la hinchada, con vivo blanco en la costura y puño negro.</p></div>
      <div><b>APLICACIONES</b><p>Logo Camiseta 22 al centro del pecho, escudo de la banda con tres estrellas al pecho
        izquierdo e isotipo Playmaker al pecho derecho.</p></div>
      <div><b>ESPALDA</b><p>Se define con la banda. Proponemos el número 22 con la tipografía del logo: al ser el mismo
        diseño para todas las camisetas, va incluido en la sublimación.</p></div>
      <div><b>TELA</b><p>Nivel Oro: tela PRO con trama, suave y confortable, con espalda microperforada y
        tecnología Special Dry de secado rápido. Dos versiones (página 5).</p></div>
    </div>
  </div>
  {pie(3)}
</section>""")
    # 4. detalles
    det = "".join(f"""<div><div class="foto"><img src="img/propuesta/{a}" alt="{t}"></div><b>{t.upper()}</b><p>{x}</p></div>"""
                  for a, _c, t, x in DETALLES)
    p.append(f"""<section class="page">
  {cab("FICHA 01, DETALLES")}
  <h1>Detalles del diseño</h1>
  <div class="bajada">La identidad de la banda en cada parte de la camiseta</div>
  <div class="detalles">{det}</div>
  {pie(4)}
</section>""")
    # 5. camiseta nivel Oro: versiones y condiciones
    tela = "".join(f"<li>{t}</li>" for t in TELA_ORO)
    ver = "".join(f"""<div class="{'pro' if k else ''}"><div class="tope"></div><small>VERSIÓN {k + 1}</small><h3>{t}</h3>
      <p>{d}</p><div class="precio"><strong>{pesos(v)}</strong><span>por camiseta, IVA incluido</span></div></div>"""
                  for k, (t, d, v) in enumerate(VERSIONES))
    p.append(f"""<section class="page">
  {cab("SECCIÓN 02")}
  <h1>Camiseta nivel Oro</h1>
  <p class="intro">La camiseta oficial de la hinchada se ofrece en nivel Oro, nuestra tela PRO con trama. El diseño y la tela
  son los mismos en las dos versiones: la segunda suma el escudo pro y el logo autentificador.</p>
  <div class="tela-oro"><div class="tope"></div><b>TELA NIVEL ORO</b><ul>{tela}</ul></div>
  <div class="versiones">{ver}</div>
  <p class="leyenda">Valores por unidad, en pesos chilenos, IVA incluido. Pedido mínimo de 10 unidades.</p>
  <h2>REFERENCIA POR CANTIDAD</h2>
  <table class="tabla" style="table-layout: fixed">
    <colgroup><col style="width: 30%"><col style="width: 35%"><col style="width: 35%"></colgroup>
    <tr><th>CAMISETAS</th><th class="n">VERSIÓN 1, CAMISETA ORO</th><th class="n">VERSIÓN 2, CON ESCUDO PRO Y LOGO</th></tr>
    {"".join(f'<tr><td class="b">{q} unidades</td>' + "".join(f'<td class="n">{pesos(q * v)}</td>' for *_r, v in VERSIONES) + '</tr>' for q in (10, 50, 100, 300))}
  </table>
  <p class="leyenda">Total del pedido con IVA incluido, al valor por unidad de cada versión.</p>
  <h2>CONDICIONES</h2>
  <table class="tabla">
    <tr><th>CONCEPTO</th><th>CONDICIÓN</th></tr>
    <tr><td class="b">Pedido mínimo</td><td>10 unidades por pedido, con la curva de tallas que la banda necesite.</td></tr>
    <tr><td class="b">Diseño</td><td>Incluido. Se ajustan colores, espalda y aplicaciones hasta la aprobación de la banda.</td></tr>
    <tr><td class="b">Pago</td><td>Cada pedido tiene su orden de compra y su pago, antes de iniciar la producción.</td></tr>
    <tr><td class="b">Plazo de producción</td><td>10 a 15 días hábiles desde la orden de compra y el pago, con el diseño aprobado.</td></tr>
    <tr><td class="b">Validez</td><td>30 días desde la fecha de esta propuesta.</td></tr>
  </table>
  {pie(5)}
</section>""")
    # 6. modalidades de venta
    p.append(f"""<section class="page">
  {cab("SECCIÓN 03")}
  <h1>Cómo llega la camiseta a los fans</h1>
  <p class="intro">Proponemos dos modalidades, que pueden convivir: la banda puede tener stock para sus conciertos y, al mismo
  tiempo, abrir una preventa para que los fans compren directo.</p>
  <div class="modalidades">
    <div class="a"><small>MODALIDAD A</small><h3>Compra directa de la banda</h3>
      <p>La banda compra las camisetas al valor de la versión elegida y las vende en sus conciertos, redes y puntos de venta.</p>
      <ul><li>Desde 10 unidades por pedido.</li><li>La banda define cantidades, tallas y precio de venta.</li>
        <li>Producción en 10 a 15 días hábiles.</li><li>Ideal para tener stock en conciertos y giras.</li></ul></div>
    <div class="b"><small>MODALIDAD B</small><h3>Preventa oficial en playmaker.cl</h3>
      <p>Playmaker abre la preventa, vende a cada fan, produce y entrega. La banda solo la difunde en sus redes.</p>
      <ul><li>Sin inversión ni stock para la banda.</li><li>Royalty de 11% a 15% de la venta para la banda.</li>
        <li>Cada fan elige su talla, sin sobrantes.</li><li>Precio al público definido en conjunto con la banda.</li></ul></div>
  </div>
  <h2>ASÍ FUNCIONA LA PREVENTA</h2>
  <div class="pasos">
    <div><em>01</em><div><b>Apertura</b><p>Publicamos la camiseta en playmaker.cl y la banda comparte el enlace oficial con su hinchada.</p></div></div>
    <div><em>02</em><div><b>Cierre</b><p>La preventa se abre por un período acordado. Al cierre se consolidan tallas y cantidades.</p></div></div>
    <div><em>03</em><div><b>Producción</b><p>Fabricamos en 10 a 15 días hábiles desde el cierre de la preventa.</p></div></div>
    <div><em>04</em><div><b>Entrega y liquidación</b><p>Cada fan recibe su camiseta según lo acordado (despacho o retiro), y
      Playmaker liquida el royalty a la banda con el detalle de las ventas.</p></div></div>
  </div>
  {pie(6)}
</section>""")
    # 7. cierre
    p.append(f"""<section class="page oscura cierre">
  <div class="logos"><img class="pm" src="../_recursos/playmaker_logo_horizontal_blanco.png" alt="Playmaker"><i></i>
    <img class="banda" src="img/propuesta/logo_camiseta22.png" alt="Camiseta 22"></div>
  <div class="kicker">PRÓXIMOS PASOS</div>
  <h1>De la propuesta a la hinchada</h1>
  <div class="pasos-cierre">
    <div><em>01</em><div><b>Aprobación del diseño</b><p>La banda revisa el montaje y define la espalda y los ajustes de colores y aplicaciones.</p></div></div>
    <div><em>02</em><div><b>Versión y modalidad</b><p>Se elige la versión de la camiseta Oro (con o sin escudo pro y logo autentificador) y la venta: compra directa, preventa o ambas.</p></div></div>
    <div><em>03</em><div><b>Orden de compra o apertura de la preventa</b><p>Con la curva de tallas del primer pedido, o con la fecha de apertura y cierre de la preventa.</p></div></div>
    <div><em>04</em><div><b>Producción y entrega</b><p>Fabricación en planta propia en Santiago, en 10 a 15 días hábiles.</p></div></div>
  </div>
  <div class="lema">“Que la hinchada se ponga la camiseta.”</div>
  {firma}
  {pie(7, True)}
</section>""")
    return p


def main():
    preparar_imagenes()
    html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Propuesta comercial Camiseta 22 2027</title>
<style>{CSS}</style></head><body>
{chr(10).join(paginas())}
</body></html>
"""
    HTML.write_text(html, encoding="utf-8")
    subprocess.run(["bash", str(DIR.parent / "html_a_pdf.sh"), str(HTML), str(PDF)], check=True)


if __name__ == "__main__":
    main()
