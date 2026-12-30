"""Foto de perfil de WhatsApp de Playmaker: isotipo oficial en plata cepillada sobre azul marino.

WhatsApp muestra la foto recortada en un círculo, así que el isotipo va centrado y con margen para
que ninguna punta quede cerca del borde. Crea, en esta carpeta:
  - playmaker_perfil_whatsapp.png (1080 x 1080, la que se sube a WhatsApp)
  - vista_previa_circulo.png (cómo se ve recortada en el círculo, en grande y en miniatura)
Uso: python3 propuestas/_recursos/whatsapp/generar_perfil_whatsapp.py
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

DIR = Path(__file__).parent
ISOTIPO = DIR.parent / "playmaker_isotipo_blanco.png"
LADO = 1080
FONDO = (0, 1, 57)          # azul marino de la foto enviada
ANCHO_LOGO = 0.60           # ancho del isotipo respecto del lado (margen seguro dentro del círculo)
SS = 4                      # sobremuestreo para bordes limpios


def mascara_isotipo(ancho):
    """Silueta del isotipo al ancho pedido, con bordes suaves (la imagen oficial es chica)."""
    a = Image.open(ISOTIPO).convert("RGBA").split()[3]
    a = a.crop(a.getbbox())
    alto = round(ancho * a.height / a.width)
    grande = a.resize((ancho * SS, alto * SS), Image.LANCZOS).filter(ImageFilter.GaussianBlur(SS * 1.2))
    grande = np.asarray(grande.point(lambda v: 255 if v >= 128 else 0))
    # el isotipo oficial es chico y sus bordes ondulan al agrandarlo: se suaviza el contorno
    contornos, _ = cv2.findContours(grande, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    lienzo = np.zeros_like(grande)
    k = 16 * SS  # ventana del promedio móvil sobre los puntos del contorno
    for c in contornos:
        pts = c[:, 0, :].astype(float)
        n = len(pts)
        if n < 3 * k:
            cv2.fillPoly(lienzo, [c], 255)
            continue
        ext = np.concatenate([pts[-k:], pts, pts[:k]])
        nucleo = np.ones(2 * k + 1) / (2 * k + 1)
        suave = np.stack([np.convolve(ext[:, i], nucleo, mode="same")[k:-k] for i in (0, 1)], 1)
        # las puntas (cambios bruscos de dirección) conservan su posición original
        d = np.linalg.norm(suave - pts, axis=1)
        peso = np.clip(1 - (d - SS) / (3 * SS), 0, 1)[:, None]
        final = suave * peso + pts * (1 - peso)
        cv2.fillPoly(lienzo, [np.round(final * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=2)
    return Image.fromarray(lienzo).resize((ancho, alto), Image.LANCZOS)


def plata(ancho, alto, semilla=7):
    """Plata cepillada: brillo central horizontal, bandas suaves y vetas finas horizontales."""
    x = np.linspace(-1, 1, ancho)[None, :]
    y = np.linspace(-1, 1, alto)[:, None]
    brillo = 0.68 + 0.36 * np.exp(-(x / 0.22) ** 2) + 0.10 * np.exp(-((x + 0.62) / 0.18) ** 2) \
        + 0.06 * np.exp(-((x - 0.55) / 0.25) ** 2) - 0.08 * (y + 1) / 2
    rng = np.random.default_rng(semilla)
    vetas = rng.normal(0, 1, (alto, ancho))
    vetas = np.asarray(Image.fromarray(((vetas * 18) + 128).clip(0, 255).astype(np.uint8))
                       .filter(ImageFilter.BoxBlur(0)).resize((ancho, alto))).astype(float)
    vetas = np.asarray(Image.fromarray(vetas.astype(np.uint8)).filter(ImageFilter.GaussianBlur((0.4)))).astype(float)
    # estiramiento horizontal de las vetas (cepillado)
    vetas = np.asarray(Image.fromarray(vetas.astype(np.uint8)).resize((ancho // 12, alto)).resize((ancho, alto), Image.BILINEAR)).astype(float)
    b = np.clip(brillo + (vetas - 128) / 128 * 0.05, 0, 1.05)
    tono = np.array([232, 236, 242], float)
    return (b[..., None] * tono).clip(0, 255).astype(np.uint8)


def main():
    ancho = round(LADO * ANCHO_LOGO)
    m = mascara_isotipo(ancho)
    w, h = m.size
    metal = Image.fromarray(plata(w, h))
    # borde fino más claro, como el canto pulido de la foto original
    borde = np.asarray(m, float) - np.asarray(m.filter(ImageFilter.MinFilter(5)), float)
    borde = Image.fromarray(borde.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    metal = Image.composite(Image.new("RGB", (w, h), (250, 251, 255)), metal, borde.point(lambda v: int(v * 0.55)))

    lienzo = Image.new("RGB", (LADO, LADO), FONDO)
    # viñeta muy suave para dar profundidad al fondo
    yy, xx = np.mgrid[0:LADO, 0:LADO]
    r = np.hypot(xx - LADO / 2, yy - LADO / 2) / (LADO / 2)
    luz = (1.12 - 0.18 * np.clip(r, 0, 1.4))[..., None]
    lienzo = Image.fromarray((np.asarray(lienzo, float) * luz).clip(0, 255).astype(np.uint8))
    px, py = (LADO - w) // 2, (LADO - h) // 2
    lienzo.paste(metal, (px, py), m)
    salida = DIR / "playmaker_perfil_whatsapp.png"
    lienzo.save(salida, optimize=True)

    # vista previa: recorte circular en grande y en miniatura, sobre fondo claro como en la app
    circ = Image.new("L", (LADO, LADO), 0)
    ImageDraw.Draw(circ).ellipse((0, 0, LADO - 1, LADO - 1), fill=255)
    prev = Image.new("RGB", (1400, 720), (240, 242, 245))
    g = lienzo.resize((640, 640), Image.LANCZOS)
    prev.paste(g, (40, 40), circ.resize((640, 640), Image.LANCZOS))
    for k, t in enumerate((200, 96, 49)):
        prev.paste(lienzo.resize((t, t), Image.LANCZOS), (760 + sum((200, 96, 49)[:k]) + 40 * k, 260 - t // 2),
                   circ.resize((t, t), Image.LANCZOS))
    prev.save(DIR / "vista_previa_circulo.png")
    print("OK ", salida.name, lienzo.size, "isotipo", m.size, "en", (px, py))


if __name__ == "__main__":
    main()
