"""Dibuja el escudo de Stadio Italiano en alta resolución (PNG con fondo transparente): img/escudo_stadio.png

Redibujo del escudo que envió el club: marco gris en forma de diamante, fondo blanco, una banda verde a la
izquierda y una roja a la derecha, y las letras S e I negras, una sobre otra. Las medidas están en una grilla de
400 x 526 (la del escudo enviado) y se dibujan a escala K.

Uso: python3 escudo.py
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "img" / "escudo_stadio.png"
K = 4
ANCHO, ALTO = 400, 526
GRIS, VERDE, ROJO, NEGRO = (88, 89, 91), (44, 154, 104), (226, 0, 26), (29, 29, 27)
TRAZO = 11  # grosor del marco gris
ESPACIO = 12  # blanco entre el marco y las bandas
FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def disco(r):
    r = max(1, round(r * K))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def bezier(p, n=200):
    t = np.linspace(0, 1, n)[:, None]
    p = np.array(p, float)
    if len(p) == 3:
        return (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * p[1] + t ** 2 * p[2]
    return (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t ** 2 * p[2] + t ** 3 * p[3]


def relleno(puntos):
    m = np.zeros((ALTO * K, ANCHO * K), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(puntos) * K).astype(np.int32)], 255, lineType=cv2.LINE_AA)
    return m


def main():
    # eje del marco: borde superior apenas curvo, costados que se abren hasta la parte ancha y punta abajo
    arriba = bezier([(90, 20), (200, 6), (310, 20)])
    eje = relleno(np.vstack([arriba, [(386, 152), (200, 512), (14, 152)]]))
    eje = cv2.morphologyEx(eje, cv2.MORPH_OPEN, disco(12))  # esquinas redondeadas
    exterior = cv2.dilate(eje, disco(TRAZO / 2))
    interior = cv2.erode(eje, disco(TRAZO / 2))
    zona = cv2.erode(eje, disco(TRAZO / 2 + ESPACIO))

    # borde interior de la banda verde (la roja es su reflejo): casi recto arriba y se cierra hacia la punta
    curva = bezier([(161, -10), (172, 150), (172, 262), (118, 352)], 400)
    izquierda = relleno(np.vstack([[(-10, -10)], curva, [(-10, 352)]]))
    derecha = cv2.flip(izquierda, 1)
    verde = cv2.bitwise_and(zona, izquierda)
    rojo = cv2.bitwise_and(zona, derecha)

    img = np.zeros((ALTO * K, ANCHO * K, 4), np.uint8)
    for mascara, color in [(exterior, GRIS), (interior, (255, 255, 255)), (verde, VERDE), (rojo, ROJO)]:
        a = mascara.astype(float)[..., None] / 255
        img[..., :3] = (img[..., :3] * (1 - a) + np.array(color) * a).astype(np.uint8)
    img[..., 3] = exterior
    escudo = Image.fromarray(img, "RGBA")

    # letras: S arriba e I abajo, centradas
    for letra, (y0, y1) in [("S", (149, 256)), ("I", (272, 384))]:
        f = ImageFont.truetype(FUENTE, 400 * K // 2)
        lienzo = Image.new("L", (f.size * 2, f.size * 2), 0)
        ImageDraw.Draw(lienzo).text((f.size // 2, f.size // 4), letra, font=f, fill=255)
        glifo = lienzo.crop(lienzo.getbbox())
        alto = (y1 - y0) * K
        ancho = round(glifo.width * alto / glifo.height)
        glifo = glifo.resize((ancho, alto), Image.LANCZOS)
        capa = Image.new("RGBA", glifo.size, NEGRO + (255,))
        capa.putalpha(glifo)
        escudo.alpha_composite(capa, (ANCHO * K // 2 - ancho // 2, y0 * K))

    SALIDA.parent.mkdir(exist_ok=True)
    escudo.crop(escudo.getbbox()).save(SALIDA)
    print(SALIDA.relative_to(AQUI), escudo.crop(escudo.getbbox()).size)


if __name__ == "__main__":
    main()
