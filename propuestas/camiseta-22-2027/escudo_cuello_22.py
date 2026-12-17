"""Cambia el "22" del escudo del cuello por el 22 del logo de la banda (rojo, borde negro y contorno blanco).

Uso (desde propuestas/camiseta-22-2027):
    python3 escudo_cuello_22.py
    python3 ../reemplazar_logos.py logos.json

Lee img/camiseta_hincha.png (montaje original), copia el 22 del logo "Camiseta22" del pecho, borra el 22
blanco del escudo del cuello (rehace el panel rojo) y pega ahí el 22 nuevo. Guarda img/base/camiseta_hincha.png,
que es la entrada de logos.json.
"""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

DIR = Path(__file__).parent
ORIGEN = DIR / "img" / "camiseta_hincha.png"
SALIDA = DIR / "img" / "base" / "camiseta_hincha.png"

CAJA_22_LOGO = (622, 566, 792, 680)  # cifras rojas del 22 del logo del pecho (sin la franja ilustrada de arriba)
TRAZO_NEGRO = 8.5  # en el logo: ancho del trazo negro alrededor de las cifras (px del original)
CONTORNO_BLANCO = 5.5  # en el logo: ancho del contorno blanco por fuera del trazo negro
CIERRE = 16  # radio con que se tapan las curvas interiores de los 2 (en el logo quedan en negro, sin blanco)
PANEL_ROJO = (512, 226, 581, 259)  # panel rojo del escudo del cuello (filas y columnas donde buscarlo)
CENTRO_22 = (546.5, 243.0)  # centro del 22 anterior del escudo
ALTO_22 = 35  # alto del 22 nuevo, con su contorno blanco (px)
BORDE_NEGRO = 1.0  # borde negro por fuera del contorno blanco, en px del resultado
NEGRO = (14, 14, 14)
BLANCO = (240, 237, 235)


def disco(r):
    r = max(1, round(r))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def recortar_22(img):
    """RGBA del 22 del logo: cifras rojas, trazo negro y contorno blanco, como en el logo, más un borde negro.

    En el logo el contorno blanco del lado izquierdo es el mismo de la "a" de CAMISETA, así que el contorno
    se rehace ensanchando las cifras con los anchos medidos del trazo negro y del contorno blanco.
    """
    x0, y0, x1, y1 = CAJA_22_LOGO
    z = img[y0:y1, x0:x1]
    rojo = ((z[..., 0].astype(int) > 140) & (z[..., 1] < 90)).astype(np.uint8)
    n, etiquetas, stats, _ = cv2.connectedComponentsWithStats(rojo, connectivity=8)
    cifras = np.isin(etiquetas, [k for k in range(1, n) if stats[k, cv2.CC_STAT_AREA] > 1500]).astype(np.uint8)
    pad = round(TRAZO_NEGRO + CONTORNO_BLANCO) + 8
    cifras = np.pad(cifras, pad)
    z = np.pad(z, ((pad, pad), (pad, pad), (0, 0)))
    pad += CIERRE
    cifras = np.pad(cifras, CIERRE)
    z = np.pad(z, ((CIERRE, CIERRE), (CIERRE, CIERRE), (0, 0)))
    forma = cv2.morphologyEx(cifras, cv2.MORPH_CLOSE, disco(CIERRE))
    negro = cv2.dilate(forma, disco(TRAZO_NEGRO)) > 0
    blanco = cv2.dilate(forma, disco(TRAZO_NEGRO + CONTORNO_BLANCO)) > 0
    ys, xs = np.nonzero(blanco)
    escala = ALTO_22 / (ys.max() + 1 - ys.min())
    borde = cv2.dilate(blanco.astype(np.uint8), disco(BORDE_NEGRO / escala)) > 0
    rgb = np.empty_like(z)
    rgb[:] = NEGRO
    rgb[blanco & ~negro] = BLANCO
    rgb[cifras > 0] = z[cifras > 0]
    alfa = cv2.GaussianBlur(borde.astype(np.float32), (0, 0), 0.5 / escala)
    rgba = np.dstack([rgb, (np.clip(alfa, 0, 1) * 255).astype(np.uint8)])
    return Image.fromarray(rgba, "RGBA"), escala


def rehacer_panel(img):
    """Borra el 22 anterior: cada fila del panel rojo se llena de borde a borde con su propio rojo."""
    x0, y0, x1, y1 = PANEL_ROJO
    z = img[y0:y1, x0:x1].astype(int)
    rojo = (z[..., 0] > 140) & (z[..., 1] < 90)
    for f in range(z.shape[0]):
        xs = np.nonzero(rojo[f])[0]
        if len(xs) < 4:
            continue
        izq, der = xs.min(), xs.max()
        color = z[f, xs].mean(axis=0)
        # bordes del panel: se conservan los últimos 3 px rojos de cada lado (antialias con el negro)
        img[y0 + f, x0 + izq + 3:x0 + der - 2] = color.astype(np.uint8)


def main():
    img = np.asarray(Image.open(ORIGEN).convert("RGB")).copy()
    nuevo, escala = recortar_22(img)
    rehacer_panel(img)
    w = round(nuevo.width * escala)
    h = round(nuevo.height * escala)
    nuevo = nuevo.resize((w, h), Image.LANCZOS)
    base = Image.fromarray(img).convert("RGBA")
    base.alpha_composite(nuevo, (round(CENTRO_22[0] - w / 2), round(CENTRO_22[1] - h / 2)))
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(SALIDA)
    print(f"OK  {SALIDA.relative_to(DIR)}  (22 de {w}x{h} px en el escudo del cuello)")


if __name__ == "__main__":
    main()
