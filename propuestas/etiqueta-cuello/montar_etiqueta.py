"""Etiqueta de cuello (transfer foil plata y rosado): logo oficial de Playmaker y solo dos atributos.

Uso:
    python3 propuestas/etiqueta-cuello/montar_etiqueta.py

Sobre el render original (dos paneles iguales, plata a la izquierda y rosado a la derecha):
- se borran la "P" y el nombre PLAYMAKER, que no eran los oficiales, y en su lugar va el logo
  oficial apilado (isotipo sobre el nombre), en el mismo foil de cada panel;
- se quita la columna ELÁSTICA y uno de los separadores; RESPIRABLE y SECADO RÁPIDO quedan
  a igual distancia del separador, que se centra bajo la talla.
Lo demás (talla, líneas, 100% POLIÉSTER) queda como estaba.
"""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).resolve().parent
ORIGINAL = D / "img/etiqueta_original.webp"
SALIDA = D / "img/etiqueta_playmaker.png"
LOGO = D / "../_recursos/playmaker_logo_blanco.png"  # isotipo sobre el nombre
FUENTE_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PANELES = (0, 770)  # el panel rosado es el plateado corrido 770 px
UMBRAL = 60  # brillo (canal máximo) sobre el que un píxel es foil y no tela
CENTRO = 386  # eje de la etiqueta (talla, líneas y texto inferior)

# cajas en el panel izquierdo
P_VIEJA = (285, 220, 536, 360)
NOMBRE_VIEJO = (154, 372, 636, 425)
RESPIRABLE = (140, 578, 292, 706)
SEPARADOR_1 = (306, 586, 323, 694)
ELASTICA = (338, 586, 462, 692)
SEPARADOR_2 = (478, 586, 495, 694)
SECADO = (518, 576, 627, 708)
TELA = [(14, 240, 132, 700), (642, 240, 758, 700)]  # tela limpia a los lados, para el relieve

LOGO_ALTO = 212  # alto del logo apilado (la P y el nombre anteriores ocupaban de y 227 a 418)
LOGO_ARRIBA = 219
SEPARACION = 124.5  # del separador al centro de cada columna


def foil(img, caja):
    x0, y0, x1, y1 = caja
    z = img[y0:y1, x0:x1].astype(int)
    m = np.zeros(img.shape[:2], np.uint8)
    # la tela es gris neutro (R - G de 1 o menos): el halo tenue del foil rosado también se borra
    m[y0:y1, x0:x1] = ((z.max(axis=2) > UMBRAL) | (z[..., 2] - z[..., 1] > 6)) * 255
    return cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2)  # incluye el borde suavizado


def relieve(img, cajas, sigma=2.5):
    """Detalle fino del tejido (sin la luz general), de zonas de tela limpia."""
    trozos = []
    for x0, y0, x1, y1 in cajas:
        f = img[y0:y1, x0:x1].astype(np.float32)
        trozos.append(f - cv2.GaussianBlur(f, (0, 0), sigma))
    alto = min(t.shape[0] for t in trozos)
    return np.concatenate([t[:alto] for t in trozos], axis=1)


def limpiar(img, mascara, detalle, sigma=2.5):
    limpio = cv2.inpaint(img, mascara, 5, cv2.INPAINT_TELEA).astype(np.float32)
    base = cv2.GaussianBlur(limpio, (0, 0), sigma)
    ys, xs = np.where(mascara > 0)
    hs, ws = detalle.shape[:2]
    limpio[ys, xs] = base[ys, xs] + detalle[ys % hs, xs % ws]
    return np.clip(limpio, 0, 255)


def paleta(img, caja):
    """Colores del foil del panel (de la P anterior), ordenados por brillo: 256 tonos."""
    x0, y0, x1, y1 = caja
    z = img[y0:y1, x0:x1]
    dentro = cv2.erode(((z.max(axis=2) > 90) * 255).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    px = z[dentro].astype(np.float32)
    lum = px @ np.array([0.114, 0.587, 0.299], np.float32)
    px = px[np.argsort(lum)]
    return px[np.linspace(0, len(px) - 1, 256).astype(int)]


def campo_cepillado(alto, ancho, semilla):
    """Brillo del metal cepillado: bandas diagonales anchas y vetas horizontales finas."""
    r = np.random.default_rng(semilla)
    y, x = np.mgrid[0:alto, 0:ancho].astype(np.float32)
    bandas = np.sin(2 * np.pi * (0.75 * x + 0.66 * y) / 230 + 0.6) + 0.5 * np.sin(2 * np.pi * (x - 0.4 * y) / 140 + 2.0)
    vetas = cv2.GaussianBlur(r.normal(0, 1, (alto, ancho)).astype(np.float32), (0, 0), sigmaX=18, sigmaY=0.7)
    vetas /= vetas.std() + 1e-6
    manchas = cv2.GaussianBlur(r.normal(0, 1, (alto, ancho)).astype(np.float32), (0, 0), 14)
    manchas /= manchas.std() + 1e-6
    return bandas + 0.22 * vetas + 0.4 * manchas


def pintar_foil(destino, alfa, x, y, colores, semilla, fijo=None):
    """Pinta alfa (0..1) en (x, y) con el foil: el brillo se reparte como en el foil original."""
    alto, ancho = alfa.shape
    if fijo is None:
        f = campo_cepillado(alto, ancho, semilla)
        dentro = alfa > 0.5
        orden = np.searchsorted(np.sort(f[dentro]), f) / max(dentro.sum(), 1)  # mismo reparto que la P
        color = colores[np.clip((orden * 255).astype(int), 0, 255)]
    else:
        color = np.broadcast_to(colores[fijo], (alto, ancho, 3))
    zona = destino[y:y + alto, x:x + ancho]
    a = alfa[..., None]
    zona[:] = zona * (1 - a) + color * a


def logo_alfa(alto):
    logo = Image.open(LOGO).convert("RGBA")
    a = np.asarray(logo)[..., 3]
    ys, xs = np.where(a > 20)
    logo = logo.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    ancho = round(logo.width * alto / logo.height)
    escala = alto / logo.height
    a = np.asarray(logo.resize((ancho, alto), Image.LANCZOS))[..., 3].astype(np.float32) / 255
    filas = np.where(a.max(axis=1) > 0.1)[0]
    hueco = [f for i, f in enumerate(filas[1:]) if f - filas[i] > 3]  # fila donde empieza el nombre
    return a, (hueco[-1] if hueco else int(alto * 0.78)), escala


def marca_registrada(alto):
    fuente = ImageFont.truetype(FUENTE_R, 64)
    lienzo = Image.new("L", (90, 90), 0)
    ImageDraw.Draw(lienzo).text((10, 0), "®", font=fuente, fill=255)
    lienzo = lienzo.crop(lienzo.getbbox())
    ancho = round(lienzo.width * alto / lienzo.height)
    return np.asarray(lienzo.resize((ancho, alto), Image.LANCZOS)).astype(np.float32) / 255


def mover(destino, original, limpio, caja, dx):
    """Lleva el foil de la caja dx píxeles a un lado (su brillo sobre la tela, con borde y relieve)."""
    x0, y0, x1, y1 = caja
    capa = original[y0:y1, x0:x1].astype(np.float32) - limpio[y0:y1, x0:x1]
    destino[y0:y1, x0 + dx:x1 + dx] += capa


def main():
    img = cv2.cvtColor(np.asarray(Image.open(ORIGINAL).convert("RGB")), cv2.COLOR_RGB2BGR)
    mascara = np.zeros(img.shape[:2], np.uint8)
    for dx in PANELES:
        for x0, y0, x1, y1 in (P_VIEJA, NOMBRE_VIEJO, RESPIRABLE, SEPARADOR_1, ELASTICA, SEPARADOR_2, SECADO):
            mascara |= foil(img, (x0 + dx, y0, x1 + dx, y1))
    detalle = relieve(img, [(x0 + dx, y0, x1 + dx, y1) for dx in PANELES for x0, y0, x1, y1 in TELA])
    limpio = limpiar(img, mascara, detalle)
    salida = limpio.copy()

    alfa, inicio_nombre, escala = logo_alfa(LOGO_ALTO)
    r = marca_registrada(max(round(14 * LOGO_ALTO / 200), 8))
    sep_dx = CENTRO - round((SEPARADOR_1[0] + SEPARADOR_1[2]) / 2)
    resp_dx = round(CENTRO - SEPARACION - (149 + 282) / 2)  # centro del texto RESPIRABLE
    seca_dx = round(CENTRO + SEPARACION - (527 + 618) / 2)  # centro del texto SECADO RÁPIDO
    for k, dx in enumerate(PANELES):
        mover(salida, img, limpio, (RESPIRABLE[0] + dx, *RESPIRABLE[1:2], RESPIRABLE[2] + dx, RESPIRABLE[3]), resp_dx)
        mover(salida, img, limpio, (SECADO[0] + dx, *SECADO[1:2], SECADO[2] + dx, SECADO[3]), seca_dx)
        mover(salida, img, limpio, (SEPARADOR_1[0] + dx, *SEPARADOR_1[1:2], SEPARADOR_1[2] + dx, SEPARADOR_1[3]), sep_dx)

        colores = paleta(img, (P_VIEJA[0] + dx, *P_VIEJA[1:2], P_VIEJA[2] + dx, P_VIEJA[3]))
        lx = dx + CENTRO - alfa.shape[1] // 2
        pintar_foil(salida, alfa, lx, LOGO_ARRIBA, colores, semilla=7 + k)
        # (R) a la derecha del nombre, alineada con el alto de sus letras
        nombre = alfa[inicio_nombre:]
        cols = np.where(nombre.max(axis=0) > 0.1)[0]
        rx = lx + cols.max() + max(round(4 * escala / 0.53), 3)
        ry = LOGO_ARRIBA + inicio_nombre
        pintar_foil(salida, r, rx, ry, colores, semilla=0, fijo=200)

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(cv2.cvtColor(np.clip(salida, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).save(SALIDA)
    print(SALIDA.relative_to(D.parent.parent))


if __name__ == "__main__":
    main()
