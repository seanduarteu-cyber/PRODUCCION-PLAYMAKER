#!/usr/bin/env python3
"""Saca los logos de Playmaker en vectores (SVG) desde el Manual de Marca en PDF y los deja en assets/marca/.

Uso:
    pip install pymupdf fonttools
    python3 ventas/catalogos/herramientas/extraer_marca.py ruta/al/Manual_de_Marca_Playmaker.pdf

Genera, en blanco (para fondos negros) y en negro (para fondos blancos):
    logo_horizontal_*.svg     isotipo + PLAYMAKER, lado a lado (Manual 2.2 "El logo")
    isotipo_*.svg             solo el isotipo
    logotipo_*.svg            solo la palabra PLAYMAKER
    imagotipo_vertical_*.svg  isotipo sobre la palabra
    url_*.svg                 WWW.PLAYMAKER.CL en contorno, con los glifos Gobold Bold Italic del manual (Manual 2.4.2).
                              No se guarda la fuente: solo el dibujo del texto.

Los números de página y de trazo corresponden al manual de diciembre de 2024 (página 9 = "2.2 El logo",
página 31 = plantilla de cajas). Si el manual cambia, hay que revisarlos.
"""
import io
import sys
from pathlib import Path

import pymupdf
from fontTools.cffLib import CFFFontSet
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

DESTINO = Path(__file__).resolve().parent.parent / 'assets' / 'marca'
COLORES = {'blanco': '#FFFFFF', 'negro': '#000000'}

PAG_LOGO = 9
PIEZAS = {  # trazos de la página 9 (orden de get_drawings)
    'logo_horizontal': range(1, 12),
    'isotipo': range(10, 12),
    'logotipo': range(1, 10),
    'imagotipo_vertical': range(12, 23),
}
PAG_URL, URL = 31, 'WWW.PLAYMAKER.CL'


def trazos_a_svg(dibujos, indices, color):
    f = lambda p: f'{p.x:.2f} {p.y:.2f}'
    paths, caja = [], None
    for i in indices:
        d = dibujos[i]
        caja = d['rect'] if caja is None else caja | d['rect']
        s, fin = [], None
        for it in d['items']:
            op = it[0]
            if op == 're':
                r = it[1]
                s.append(f'M{r.x0:.2f} {r.y0:.2f}H{r.x1:.2f}V{r.y1:.2f}H{r.x0:.2f}Z')
                fin = None
                continue
            if op == 'qu':
                q = it[1]
                s.append(f'M{f(q.ul)}L{f(q.ur)}L{f(q.lr)}L{f(q.ll)}Z')
                fin = None
                continue
            p0 = it[1]
            if fin is None or abs(p0.x - fin.x) > .01 or abs(p0.y - fin.y) > .01:
                if s and fin is not None:
                    s.append('Z')
                s.append(f'M{f(p0)}')
            if op == 'l':
                s.append(f'L{f(it[2])}')
                fin = it[2]
            elif op == 'c':
                s.append(f'C{f(it[2])} {f(it[3])} {f(it[4])}')
                fin = it[4]
        s.append('Z')
        regla = 'evenodd' if d.get('even_odd') else 'nonzero'
        paths.append(f'<path fill-rule="{regla}" d="{"".join(s)}"/>')
    x, y, w, h = caja.x0, caja.y0, caja.width, caja.height
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}" '
            f'width="{w:.1f}" height="{h:.1f}"><g fill="{color}">' + ''.join(paths) + '</g></svg>\n')


def url_a_svg(doc, color):
    nombres = {'W': 'W', '.': 'period', 'P': 'P', 'L': 'L', 'A': 'A', 'Y': 'Y', 'M': 'M', 'K': 'K', 'E': 'E', 'R': 'R', 'C': 'C'}
    for xref, *_resto in doc[PAG_URL - 1].get_fonts(full=True):
        nombre, _ext, _tipo, buf = doc.extract_font(xref)
        if 'GoboldBold-Italic' not in nombre:
            continue
        cff = CFFFontSet()
        cff.decompile(io.BytesIO(buf), None)
        cs = cff[cff.fontNames[0]].CharStrings
        if any(nombres[c] not in cs for c in URL):
            continue
        pen, caja, x = SVGPathPen(None), BoundsPen(None), 0
        for c in URL:
            g = cs[nombres[c]]
            for destino in (pen, caja):
                g.draw(TransformPen(destino, (1, 0, 0, -1, x, 0)))
            x += g.width
        x0, y0, x1, y1 = caja.bounds
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" '
                f'width="{(x1 - x0) / 10:.1f}" height="{(y1 - y0) / 10:.1f}"><path fill="{color}" d="{pen.getCommands()}"/></svg>\n')
    sys.exit('No encontré los glifos de Gobold Bold Italic para la URL')


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    doc = pymupdf.open(sys.argv[1])
    dibujos = doc[PAG_LOGO - 1].get_drawings()
    DESTINO.mkdir(parents=True, exist_ok=True)
    for fondo, color in COLORES.items():
        for pieza, indices in PIEZAS.items():
            (DESTINO / f'{pieza}_{fondo}.svg').write_text(trazos_a_svg(dibujos, indices, color), encoding='utf-8')
        (DESTINO / f'url_{fondo}.svg').write_text(url_a_svg(doc, color), encoding='utf-8')
    print('Logos guardados en', DESTINO)


if __name__ == '__main__':
    main()
