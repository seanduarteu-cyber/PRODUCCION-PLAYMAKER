"""Etiqueta de cuello en vectores: SVG, PDF y EPS, versión foil plata y foil rosado.

Uso:
    python3 propuestas/etiqueta-cuello/vectorizar_etiqueta.py

Fuentes (licencia OFL, en _recursos/fonts): Poppins SemiBold y Medium para los textos y
Montserrat ExtraBold Italic para la talla, con algo más de inclinación para igualar el diseño.

Es el mismo diseño que img/etiqueta_playmaker.png, dibujado en vectores:
- logo oficial de Playmaker (isotipo sobre el nombre) trazado desde el logo horizontal oficial,
  con las proporciones del logo apilado oficial;
- textos convertidos a curvas (no hace falta tener la fuente instalada);
- íconos, líneas y separador como formas rellenas (sin trazos), listas para corte o foil.
Solo la gráfica, sin la tela: fondo transparente. Un color plano por versión.
"""

from pathlib import Path

import io
import json

import cairosvg
import cv2
import numpy as np
import potrace
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

D = Path(__file__).resolve().parent
LOGO_H = D / "../_recursos/playmaker_logo_horizontal_blanco.png"
SALIDA = D / "vector"
FUENTES = D / "../_recursos/fonts"

COLORES = {  # color de referencia en pantalla; el tono del foil lo fija el proveedor
    "plata": ("#A7A9AC", "Foil plata (referencia Pantone 877 C)"),
    "rosado": ("#E10098", "Foil rosado (referencia Pantone Rhodamine Red C)"),
}
ALTO_MM = 50.0  # alto de la gráfica (del isotipo al texto inferior); el ancho sale en proporción
MARGEN_MM = 1.0  # margen de la mesa de trabajo alrededor de la gráfica
RES = 6  # píxeles de render por píxel de la etiqueta, para medir
CENTRO = 386.0  # todo en píxeles del render (panel izquierdo); el SVG lo pasa a milímetros

# logo apilado oficial (playmaker_logo_blanco.png): cajas del isotipo y del nombre
APILADO_ISO = (83, 5, 365, 256)
APILADO_NOMBRE = (5, 296, 441, 382)
APILADO_ALTO = 377  # de arriba del isotipo a abajo del nombre
# en el logo horizontal oficial (más resolución para trazar)
HORIZ_ISO = (0, 2, 447, 400)
HORIZ_NOMBRE = (531, 130, 1534, 328)
LOGO_ALTO, LOGO_ARRIBA = 212, 219


# ---------- trazado del logo ----------

def trazar(alfa, factor=3):
    """Contornos (rectas y curvas Bézier) de una imagen alfa, en píxeles de la imagen."""
    alfa = np.pad(alfa, 8)  # que el logo no toque el borde
    img = Image.fromarray(alfa).resize((alfa.shape[1] * factor, alfa.shape[0] * factor), Image.BICUBIC)
    relleno = np.asarray(img) > 127
    # potracer rellena lo que vale False: se le pasa la imagen invertida
    curvas = potrace.Bitmap(~relleno).trace(turdsize=4, alphamax=1.0, opticurve=True, opttolerance=0.2)
    pt = lambda p: (p.x / factor - 8, p.y / factor - 8)  # noqa: E731
    salida = []
    for c in curvas:
        segs = [("C", pt(s.c1), pt(s.c2), pt(s.end_point)) if not s.is_corner else ("L", pt(s.c), pt(s.end_point))
                for s in c.segments]
        salida.append((pt(c.start_point), segs))
    return salida


def curvas_a_d(curvas, sx, sy, dx, dy):
    t = lambda p: f"{p[0] * sx + dx:.2f} {p[1] * sy + dy:.2f}"  # noqa: E731
    partes = []
    for inicio, segs in curvas:
        partes.append("M" + t(inicio))
        for seg in segs:
            partes.append(("C" + " ".join(t(q) for q in seg[1:])) if seg[0] == "C"
                          else f"L{t(seg[1])} L{t(seg[2])}")
        partes.append("Z")
    return "".join(partes)


def logo():
    """Logo apilado oficial en coordenadas de la etiqueta; devuelve (d, borde derecho y alto del nombre)."""
    alfa = np.asarray(Image.open(LOGO_H).convert("RGBA"))[..., 3]
    k = LOGO_ALTO / APILADO_ALTO  # apilado -> etiqueta
    x_apilado = CENTRO - (APILADO_NOMBRE[2] - APILADO_NOMBRE[0]) * k / 2 - APILADO_NOMBRE[0] * k
    y_apilado = LOGO_ARRIBA - APILADO_ISO[1] * k
    d = []
    for horiz, apil in ((HORIZ_ISO, APILADO_ISO), (HORIZ_NOMBRE, APILADO_NOMBRE)):
        x0, y0, x1, y1 = horiz
        recorte = alfa[y0:y1, x0:x1]
        sx = (apil[2] - apil[0]) / (x1 - x0) * k
        sy = (apil[3] - apil[1]) / (y1 - y0) * k
        dx = x_apilado + apil[0] * k
        dy = y_apilado + apil[1] * k
        d.append(curvas_a_d(trazar(recorte), sx, sy, dx, dy))
    nombre = (x_apilado + APILADO_NOMBRE[2] * k, y_apilado + APILADO_NOMBRE[1] * k,
              (APILADO_NOMBRE[3] - APILADO_NOMBRE[1]) * k)
    return d, nombre


# ---------- textos a curvas ----------

class Fuente:
    def __init__(self, ruta):
        self.f = TTFont(ruta)
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.hmtx = self.f["hmtx"]
        b = BoundsPen(self.gs)
        self.gs[self.cmap[ord("H")]].draw(b)
        self.alto_mayus = b.bounds[3]  # alto de mayúscula en unidades de la fuente

    def glifos(self, texto):
        return [self.cmap[ord(c)] for c in texto]

    def texto(self, texto, alto_mayus, arriba, centro, ancho=None, inclinar=0.0):
        """Curvas del texto: mayúsculas de alto_mayus px con su borde superior en 'arriba', centrado.
        Con 'ancho', el espaciado entre letras se ajusta para que la tinta mida ese ancho.
        'inclinar': cursiva adicional (px de x por px de alto)."""
        escala = alto_mayus / self.alto_mayus
        base = arriba + alto_mayus

        def dibujar(pen, x, espacio):
            for g in self.glifos(texto):
                self.gs[g].draw(TransformPen(pen, (escala, 0, escala * inclinar, -escala, x, base)))
                x += self.hmtx[g][0] * escala + espacio

        def tinta(espacio):
            b = BoundsPen(self.gs)
            dibujar(b, 0.0, espacio)
            return b.bounds[0], b.bounds[2]

        espacio = 0.0
        if ancho:
            izq, der = tinta(0.0)
            espacio = (ancho - (der - izq)) / max(len(texto) - 1, 1)
        izq, der = tinta(espacio)
        pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.2f}")
        dibujar(pen, centro - (izq + der) / 2, espacio)
        return pen.getCommands()


# ---------- formas ----------

def poligono_d(geom):
    partes = []
    for p in getattr(geom, "geoms", [geom]):
        for anillo in [p.exterior, *p.interiors]:
            pts = list(anillo.coords)[:-1]
            partes.append("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z")
    return "".join(partes)


def linea_ahusada(x0, x1, y, grueso_0, grueso_1, n=60):
    """Línea horizontal que cambia de grosor de un extremo al otro (punta fina hacia afuera)."""
    xs = np.linspace(x0, x1, n)
    g = np.linspace(grueso_0, grueso_1, n) / 2
    return Polygon(list(zip(xs, y - g)) + list(zip(xs[::-1], (y + g)[::-1])))


def linea_lente(x0, x1, y, punta, centro, n=120):
    """Línea horizontal más gruesa al centro y fina en las dos puntas."""
    xs = np.linspace(x0, x1, n)
    t = (xs - x0) / (x1 - x0)
    g = (punta + (centro - punta) * (1 - (2 * t - 1) ** 2)) / 2
    return Polygon(list(zip(xs, y - g)) + list(zip(xs[::-1], (y + g)[::-1])))


def olas(cx, filas, ancho=58.0, amplitud=5.5, trazo=4.3):
    partes = []
    for yc in filas:
        t = np.linspace(0, 1, 120)
        xs = cx - ancho / 2 + t * ancho
        ys = yc - amplitud * np.sin(2 * np.pi * t)
        partes.append(LineString(list(zip(xs, ys))).buffer(trazo / 2, cap_style="round", join_style="round",
                                                           quad_segs=16))
    return unary_union(partes)


def gota_tachada(cx, punta_y, centro_y, radio, trazo, tacha):
    """Gota (contorno) con una línea diagonal: secado rápido."""
    # tangentes desde la punta al círculo
    h = centro_y - punta_y
    a = np.arccos(radio / h)  # ángulo entre la vertical y el punto de tangencia
    ang = np.linspace(-np.pi / 2 + a, 3 * np.pi / 2 - a, 160)  # por abajo, de derecha a izquierda
    arco = [(cx + radio * np.cos(t), centro_y - radio * np.sin(-t)) for t in ang]
    gota = Polygon([(cx, punta_y)] + arco[::-1])
    anillo = gota.exterior.buffer(trazo / 2, join_style="mitre", mitre_limit=4, quad_segs=16)
    linea = LineString(tacha).buffer(trazo / 2, cap_style="flat")
    return unary_union([anillo, linea])


# ---------- etiqueta ----------

def etiqueta(fuentes):
    medio, semi, cursiva = fuentes
    capas = {}
    capas["logo"], (nombre_der, nombre_arriba, nombre_alto) = logo()
    r = semi.texto("®", 15, 0, 0)
    # (R) a la derecha del nombre, arriba (se ubica con su propia caja)
    b = BoundsPen(semi.gs)
    semi.gs[semi.cmap[0xAE]].draw(b)
    esc = 15 / (b.bounds[3] - b.bounds[1])
    rx = nombre_der + 4 - b.bounds[0] * esc
    ry = nombre_arriba + b.bounds[3] * esc
    pen = SVGPathPen(semi.gs, ntos=lambda v: f"{v:.2f}")
    semi.gs[semi.cmap[0xAE]].draw(TransformPen(pen, (esc, 0, 0, -esc, rx, ry)))
    capas["registrada"] = [pen.getCommands()]

    capas["talla"] = [cursiva.texto("M", 93, 463, CENTRO, inclinar=0.08)]
    capas["lineas"] = [poligono_d(unary_union([
        linea_ahusada(147, 284, 513.5, 3.3, 8.8),
        linea_ahusada(CENTRO * 2 - 147, CENTRO * 2 - 284, 513.5, 3.3, 8.8),
        linea_lente(147, 625, 730.8, 3.0, 7.4),
        Polygon([(CENTRO - 1.5, 593), (CENTRO + 1.5, 593), (CENTRO + 1.5, 686), (CENTRO - 1.5, 686)]),
    ]))]
    resp, seca = CENTRO - 124.5, CENTRO + 124.5
    capas["iconos"] = [poligono_d(unary_union([
        olas(resp, (605.5, 620.8, 635.2)),
        gota_tachada(seca - 1, 587.8, 625.0, 18.2, 3.6, [(seca - 22.5, 640.5), (seca + 23.5, 608.0)]),
    ]))]
    capas["textos"] = [
        semi.texto("RESPIRABLE", 17, 667, resp, ancho=133),
        semi.texto("SECADO", 17, 657, seca, ancho=91),
        semi.texto("RÁPIDO", 16.5, 682.5, seca, ancho=84),
        medio.texto("100% POLIÉSTER", 21.5, 758, CENTRO, ancho=314),
    ]
    return capas


def svg(capas, version, color, nombre_color, caja, mm):
    x0, y0, x1, y1 = caja
    grupos = []
    for capa, ds in capas.items():
        paths = "".join(f'<path d="{d}"/>' for d in ds if d)
        grupos.append(f'<g id="{capa}">{paths}</g>')
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{(x1 - x0) * mm:.2f}mm" height="{(y1 - y0) * mm:.2f}mm" '
            f'viewBox="{x0:.3f} {y0:.3f} {x1 - x0:.3f} {y1 - y0:.3f}">\n'
            f'<title>Etiqueta de cuello Playmaker, {nombre_color}</title>\n'
            f'<g id="foil_{version}" fill="{color}" fill-rule="evenodd">' + "".join(grupos) + "</g>\n</svg>\n")


# ---------- medidas y plano ----------

LIENZO = (100, 180, 680, 820)  # zona de la etiqueta que se renderiza para medir (px)


def mascara(paths):
    x0, y0, x1, y1 = LIENZO
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" '
         f'width="{(x1 - x0) * RES}" height="{(y1 - y0) * RES}"><g fill="#000" fill-rule="evenodd">{paths}</g></svg>')
    return np.asarray(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode()))).convert("RGBA"))[..., 3] > 127


def caja_tinta(a, zona=None):
    """Caja de tinta (x0, y0, x1, y1) en px de la etiqueta; 'zona' (px) limita la búsqueda."""
    if zona:
        b = np.zeros_like(a)
        zx0, zy0, zx1, zy1 = [round((v - o) * RES) for v, o in zip(zona, LIENZO[:2] * 2)]
        b[max(zy0, 0):zy1, max(zx0, 0):zx1] = True
        a = a & b
    ys, xs = np.where(a)
    return (LIENZO[0] + xs.min() / RES, LIENZO[1] + ys.min() / RES,
            LIENZO[0] + (xs.max() + 1) / RES, LIENZO[1] + (ys.max() + 1) / RES)


def trazo_minimo(a):
    """Grosor del trazo más fino (percentil 1 del doble de la distancia al borde en las crestas), en px."""
    d = cv2.distanceTransform(a.astype(np.uint8), cv2.DIST_L2, 5)
    cresta = (d >= cv2.dilate(d, np.ones((3, 3), np.uint8)) - 1e-6) & (d > 0.5)
    return float(np.percentile(2 * d[cresta], 1)) / RES


def medir(capas):
    p = lambda ds: "".join(f'<path d="{d}"/>' for d in ds if d)  # noqa: E731
    todo = mascara(p([d for ds in capas.values() for d in ds]))
    x0, y0, x1, y1 = caja_tinta(todo)
    mm = ALTO_MM / (y1 - y0)
    lineas, iconos = mascara(p(capas["lineas"])), mascara(p(capas["iconos"]))
    partes = {
        "isotipo": caja_tinta(mascara(p(capas["logo"][:1]))),
        "nombre": caja_tinta(mascara(p(capas["logo"][1:]))),
        "registrada": caja_tinta(mascara(p(capas["registrada"]))),
        "talla": caja_tinta(mascara(p(capas["talla"]))),
        "linea_talla": caja_tinta(lineas, (0, 480, CENTRO - 20, 560)),
        "olas": caja_tinta(iconos, (0, 0, CENTRO, 9999)),
        "gota": caja_tinta(iconos, (CENTRO, 0, 9999, 9999)),
        "separador": caja_tinta(lineas, (CENTRO - 6, 560, CENTRO + 6, 700)),
        "respirable": caja_tinta(mascara(p(capas["textos"][:1]))),
        "secado_rapido": caja_tinta(mascara(p(capas["textos"][1:3]))),
        "linea_inferior": caja_tinta(lineas, (0, 700, 9999, 750)),
        "poliester": caja_tinta(mascara(p(capas["textos"][3:]))),
    }
    medidas = {"mm_por_px": mm, "grafica": [(x1 - x0) * mm, (y1 - y0) * mm], "caja_px": [x0, y0, x1, y1]}
    for k, (a, b, c, d) in partes.items():
        medidas[k] = {"ancho": (c - a) * mm, "alto": (d - b) * mm, "desde_arriba": (b - y0) * mm,
                      "centro_desde_eje": ((a + c) / 2 - CENTRO) * mm}
    medidas["trazo_minimo"] = {
        "registrada": trazo_minimo(mascara(p(capas["registrada"]))) * mm,
        "textos": trazo_minimo(mascara(p(capas["textos"]))) * mm,
        "lineas": trazo_minimo(lineas) * mm,
        "iconos": trazo_minimo(iconos) * mm,
    }
    return medidas


def plano(capas, md, ruta):
    """Plano con cotas en mm (talla M), arte en negro sobre blanco."""
    mm = md["mm_por_px"]
    X0, Y0, X1, Y1 = md["caja_px"]
    px = lambda v: v / mm  # noqa: E731
    f = lambda v: f"{v:.1f}".replace(".", ",") + " mm"  # noqa: E731
    C = "#c0392b"
    T = f'font-family="DejaVu Sans" font-size="11" fill="{C}"'
    flecha = f'stroke="{C}" stroke-width="1" marker-start="url(#a)" marker-end="url(#a)"'

    def hdim(x1, x2, y, txt, arriba=True):
        return (f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" {flecha}/>'
                f'<text x="{(x1 + x2) / 2:.1f}" y="{y - 5 if arriba else y + 14:.1f}" text-anchor="middle" {T}>{txt}</text>')

    def vdim(x, y1, y2, txt, izq=True):
        return (f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" {flecha}/>'
                f'<text x="{x - 6 if izq else x + 6:.1f}" y="{(y1 + y2) / 2 + 4:.1f}" '
                f'text-anchor="{"end" if izq else "start"}" {T}>{txt}</text>')

    def ext(x1, y1, x2, y2):
        return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{C}" '
                f'stroke-width="0.6" stroke-dasharray="3 2"/>')

    W, H = X1 - X0, Y1 - Y0
    iso, talla, inf = md["isotipo"], md["talla"], md["linea_inferior"]
    iw, ih = px(iso["ancho"]), px(iso["alto"])
    ty0, th = Y0 + px(talla["desde_arriba"]), px(talla["alto"])
    y_inf = Y0 + px(inf["desde_arriba"] + inf["alto"] / 2)
    col = abs(px(md["olas"]["centro_desde_eje"]))
    el = [f'<line x1="{CENTRO}" y1="{Y0 - 8}" x2="{CENTRO}" y2="{Y1 + 20}" stroke="{C}" stroke-width="0.6" '
          f'stroke-dasharray="8 3 2 3"/>', f'<text x="{CENTRO + 6}" y="{Y1 + 18:.1f}" {T}>eje</text>']
    yb = Y1 + 40
    el += [ext(X0, y_inf, X0, yb + 4), ext(X1, y_inf, X1, yb + 4), hdim(X0, X1, yb, f(md["grafica"][0]), False)]
    xr = X1 + 45
    el += [ext(X1 + 5, Y0, xr + 4, Y0), ext(X1 + 5, Y1, xr + 4, Y1), vdim(xr, Y0, Y1, f(md["grafica"][1]), False)]
    yt = Y0 - 18
    el += [ext(CENTRO - iw / 2, Y0 + ih * 0.95, CENTRO - iw / 2, yt - 4),
           ext(CENTRO + iw / 2, Y0 + ih * 0.95, CENTRO + iw / 2, yt - 4), hdim(CENTRO - iw / 2, CENTRO + iw / 2, yt, f(iso["ancho"]))]
    xl = CENTRO - iw / 2 - 40
    el += [ext(CENTRO - iw / 2, Y0, xl - 4, Y0), ext(CENTRO - iw / 2, Y0 + ih, xl - 4, Y0 + ih), vdim(xl, Y0, Y0 + ih, f(iso["alto"]))]
    xl2 = X0 - 20
    el += [ext(CENTRO - px(talla["ancho"]) / 2, ty0, xl2 - 4, ty0), ext(CENTRO - px(talla["ancho"]) / 2, ty0 + th, xl2 - 4, ty0 + th),
           vdim(xl2, ty0, ty0 + th, f(talla["alto"]) + " (talla)")]
    yc = Y0 + px(md["secado_rapido"]["desde_arriba"] + md["secado_rapido"]["alto"]) + 4
    el += [ext(CENTRO - col, Y0 + px(md["respirable"]["desde_arriba"] + md["respirable"]["alto"]) + 2, CENTRO - col, yc + 4),
           ext(CENTRO + col, yc - 6, CENTRO + col, yc + 4),
           hdim(CENTRO - col, CENTRO, yc, f(col * mm), False), hdim(CENTRO, CENTRO + col, yc, f(col * mm), False)]
    vb = (X0 - 150, Y0 - 70, W + 300, H + 150)
    paths = "".join(f'<path d="{d}"/>' for ds in capas.values() for d in ds if d)
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.1f} {vb[1]:.1f} {vb[2]:.1f} {vb[3]:.1f}" '
           f'width="{vb[2] * 2:.0f}" height="{vb[3] * 2:.0f}">'
           f'<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" '
           f'orient="auto-start-reverse"><path d="M0 1L10 5L0 9z" fill="{C}"/></marker></defs>'
           f'<rect x="{vb[0]:.1f}" y="{vb[1]:.1f}" width="{vb[2]:.1f}" height="{vb[3]:.1f}" fill="#fff"/>'
           f'<g fill="#1f1f1f" fill-rule="evenodd">{paths}</g>' + "".join(el) + "</svg>")
    cairosvg.svg2png(bytestring=doc.encode(), write_to=str(ruta))


def main():
    fuentes = (Fuente(FUENTES / "Poppins-Medium-latin.woff"), Fuente(FUENTES / "Poppins-SemiBold.ttf"),
               Fuente(FUENTES / "Montserrat-ExtraBoldItalic-latin.woff"))
    capas = etiqueta(fuentes)
    md = medir(capas)
    mm = md["mm_por_px"]
    x0, y0, x1, y1 = md["caja_px"]
    m = MARGEN_MM / mm
    caja = (x0 - m, y0 - m, x1 + m, y1 + m)
    SALIDA.mkdir(exist_ok=True)
    for version, (color, nombre_color) in COLORES.items():
        texto = svg(capas, version, color, nombre_color, caja, mm)
        base = SALIDA / f"Etiqueta_Playmaker_{version}"
        base.with_suffix(".svg").write_text(texto, encoding="utf-8")
        cairosvg.svg2pdf(bytestring=texto.encode(), write_to=str(base.with_suffix(".pdf")))
        cairosvg.svg2eps(bytestring=texto.encode(), write_to=str(base.with_suffix(".eps")))
        print(base.relative_to(D.parent.parent), "(.svg .pdf .eps)")
    plano(capas, md, SALIDA / "Plano_cotas.png")
    redondo = lambda v: round(v, 2) if isinstance(v, float) else v  # noqa: E731
    md = {k: ({a: redondo(b) for a, b in v.items()} if isinstance(v, dict) else
              [redondo(x) for x in v] if isinstance(v, list) else redondo(v)) for k, v in md.items()}
    (SALIDA / "medidas.json").write_text(json.dumps(md, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(md, ensure_ascii=False))


if __name__ == "__main__":
    main()
