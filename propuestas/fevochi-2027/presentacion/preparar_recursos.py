"""Prepara las imágenes de la presentación FEVOCHI.

- Escudo FEVOCHI con fondo transparente (sin el cuadrado blanco).
- Maquetas de camisetas y buzo con los colores de la selección (rojo, azul y blanco),
  a partir de los dibujos de moldes del catálogo, con el escudo en el pecho (respaldo si
  faltan los diseños).
- Fondos rojo y azul noche con la cordillera, la gráfica de la indumentaria de juego propuesta.
- Diseños de juego propuestos (img/disenos_originales/*.webp, png o jpg): fondo transparente,
  recortados a su contenido, la vista frontal por separado y una versión con sombra
  para las láminas rojas (img/disenos/).

Uso: python3 preparar_recursos.py
"""
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

IMG = Path(__file__).resolve().parent / "img"
ROJO, AZUL, BLANCO, LINEA = "D7192A", "263A8F", "F7F8FC", "141938"


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)])


def escudo_transparente():
    im = Image.open(IMG / "escudo_fevochi.png").convert("RGBA")
    a = np.array(im)
    r, g, b = (a[:, :, i].astype(int) for i in range(3))
    rojo = (r > 170) & (g < 110) & (b < 110)
    lab, n = ndimage.label(rojo)
    tam = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    contorno = lab == (int(np.argmax(tam)) + 1)
    octagono = ndimage.binary_fill_holes(ndimage.binary_closing(contorno, iterations=2))
    a[~octagono, 3] = 0
    out = Image.fromarray(a)
    out = out.crop(out.getbbox())
    out.save(IMG / "escudo_fevochi_transparente.png")
    return out


def colorear(src, main, accent, escala=2):
    im = Image.open(src).convert("RGBA")
    im = im.resize((im.width * escala, im.height * escala), Image.LANCZOS)
    alfa = np.array(im)[:, :, 3].astype(float) / 255
    linea = alfa > 0.35
    lab, n = ndimage.label(~linea)
    borde = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    tam = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    dentro = [i for i in range(1, n + 1) if i not in borde and tam[i - 1] > 30]
    cuerpo = max(dentro, key=lambda i: tam[i - 1])
    h, w = lab.shape
    color = np.zeros((h, w, 3)); relleno = np.zeros((h, w), bool)
    for i in dentro:
        m = lab == i
        color[m] = rgb(main) if (i == cuerpo or tam[i - 1] > 0.15 * tam[cuerpo - 1]) else rgb(accent)
        relleno |= m
    la = alfa[..., None]
    final = color * (1 - la) + rgb(LINEA) * la
    silueta = ndimage.binary_closing(relleno | linea, iterations=2)
    a = np.where(silueta, 255, (alfa * 255)).astype(np.uint8)
    return Image.fromarray(np.dstack([final.astype(np.uint8), a]))


def con_escudo(prenda, escudo, cx, cy, ancho):
    p = prenda.copy()
    w = int(prenda.width * ancho)
    e = escudo.resize((w, int(escudo.height * w / escudo.width)), Image.LANCZOS)
    p.alpha_composite(e, (int(prenda.width * cx - e.width / 2), int(prenda.height * cy - e.height / 2)))
    return p


FONDOS = {
    # rojo: cierre; azul noche: portada y propuesta gráfica, para que las camisetas rojas contrasten.
    "fondo_cordillera.jpg": ((215, 25, 42), [((236, 88, 62), 70, 0.50), ((178, 18, 32), 110, 0.60), ((150, 12, 26), 120, 0.74), ((196, 20, 36), 150, 0.86)], (90, 6, 14)),
    "fondo_cordillera_azul.jpg": ((18, 24, 69), [((44, 64, 150), 80, 0.50), ((28, 40, 108), 120, 0.60), ((12, 16, 53), 140, 0.74), ((34, 50, 125), 150, 0.86)], (6, 8, 30)),
}


def fondo_cordillera(nombre, fondo, capas, oscuro, ancho=2667, alto=1500):
    """Fondo con cerros en capas, como la gráfica de las camisetas propuestas."""
    random.seed(7)
    base = Image.new("RGBA", (ancho, alto), fondo + (255,))
    for color, alfa, nivel in capas:
        capa = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        x, puntos = -50, []
        while x < ancho + 100:
            puntos.append((x, alto * nivel - random.uniform(60, 330)))
            x += random.uniform(120, 300)
            puntos.append((x, alto * nivel + random.uniform(-40, 60)))
            x += random.uniform(60, 180)
        d.polygon(puntos + [(ancho + 100, alto), (-50, alto)], fill=color + (alfa,))
        base.alpha_composite(capa)
    # oscurece hacia la derecha para dar profundidad
    grad = Image.linear_gradient("L").rotate(90).resize((ancho, alto))
    sombra = Image.new("RGBA", (ancho, alto), oscuro + (255,))
    sombra.putalpha(grad.point(lambda v: int(v * 0.35)))
    base.alpha_composite(sombra)
    base.convert("RGB").save(IMG / nombre, quality=92)


def recortar(a):
    out = Image.fromarray(a)
    caja = out.getchannel("A").getbbox()
    return out.crop(caja) if caja else out


def sin_fondo(im):
    a = np.array(im.convert("RGBA"))
    if (a[:, :, 3] < 250).mean() < 0.05:
        # Sin transparencia: el fondo claro conectado al borde pasa a transparente.
        claro = a[:, :, :3].min(axis=2) > 238
        lab, _ = ndimage.label(claro)
        borde = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        a[np.isin(lab, list(borde)), 3] = 0
    # Se respeta la transparencia y se borran las manchas sueltas del render.
    opaco = a[:, :, 3] > 20
    lab, n = ndimage.label(opaco)
    if n:
        tam = ndimage.sum(opaco, lab, range(1, n + 1))
        quedan = np.isin(lab, [i + 1 for i, t in enumerate(tam) if t >= 0.02 * tam.max()])
        a[~ndimage.binary_dilation(quedan, iterations=3), 3] = 0
    return recortar(a)


def frente(im):
    """Vista de la izquierda (frente) de un render con frente y espalda lado a lado."""
    a = np.array(im)
    opaco = a[:, :, 3] > 20
    lab, n = ndimage.label(opaco)
    tam = ndimage.sum(opaco, lab, range(1, n + 1))
    piezas = [i + 1 for i, t in enumerate(tam) if t >= 0.2 * tam.max()]
    izq = min(piezas, key=lambda i: np.nonzero(lab == i)[1].min())
    a[~ndimage.binary_dilation(lab == izq, iterations=3), 3] = 0
    return recortar(a)


def con_sombra(im, radio=26, dx=16, dy=24, opacidad=0.5):
    """Sombra suave para que las prendas rojas se separen del fondo rojo."""
    pad = radio * 3
    lienzo = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    alfa = Image.new("L", lienzo.size, 0)
    alfa.paste(im.getchannel("A"), (pad + dx, pad + dy))
    alfa = alfa.filter(ImageFilter.GaussianBlur(radio)).point(lambda v: int(v * opacidad))
    sombra = Image.new("RGBA", lienzo.size, (12, 16, 53, 0))
    sombra.putalpha(alfa)
    lienzo.alpha_composite(sombra)
    lienzo.alpha_composite(im, (pad, pad))
    return recortar(np.array(lienzo))


def preparar_disenos():
    origen, destino = IMG / "disenos_originales", IMG / "disenos"
    if not origen.exists():
        return
    destino.mkdir(exist_ok=True)
    for f in sorted(p for p in origen.iterdir() if p.suffix.lower() in (".png", ".jpg", ".webp")):
        limpio = sin_fondo(Image.open(f).convert("RGBA"))
        limpio.save(destino / (f.stem + ".png"))
        if f.stem in ("piso_camiseta_manga_corta", "piso_camiseta_sin_mangas", "playa_musculosa", "piso_calza"):
            vista = frente(limpio)
            vista.save(destino / (f.stem + "_frente.png"))
            con_sombra(vista).save(destino / (f.stem + "_frente_sombra.png"))
        if f.stem in ("playa_top_frente", "playa_top_espalda"):
            con_sombra(limpio).save(destino / (f.stem + "_sombra.png"))


def main():
    escudo = escudo_transparente()
    camiseta = IMG / "dibujo_camiseta_voley.png"
    chaqueta = IMG / "dibujo_chaqueta.png"
    for nombre, main_, acento in (("roja", ROJO, AZUL), ("azul", AZUL, ROJO), ("blanca", BLANCO, ROJO)):
        p = con_escudo(colorear(camiseta, main_, acento), escudo, 0.70, 0.30, 0.15)
        p.save(IMG / f"maqueta_camiseta_{nombre}.png")
    p = con_escudo(colorear(chaqueta, AZUL, ROJO), escudo, 0.66, 0.30, 0.10)
    p.save(IMG / "maqueta_buzo_azul.png")
    for nombre, (fondo, capas, oscuro) in FONDOS.items():
        fondo_cordillera(nombre, fondo, capas, oscuro)
    preparar_disenos()


if __name__ == "__main__":
    main()
