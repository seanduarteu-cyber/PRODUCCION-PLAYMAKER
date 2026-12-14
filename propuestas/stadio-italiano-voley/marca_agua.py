"""Cambia la marca de agua de la camiseta (escudos tono sobre tono) por el escudo oficial de Stadio Italiano.

Uso: python3 marca_agua.py

Para cada imagen de marca_agua.json:
1. Ubica los escudos de la marca de agua con una plantilla (un escudo limpio de la misma imagen).
2. Los borra: reconstruye la tela bajo sus trazos (inpainting).
3. Dibuja en el mismo centro el contorno y las letras del escudo oficial, del mismo alto, aclarando la tela en la
   misma proporción que la marca anterior. Solo se pinta sobre la tela azul (no sobre números, ribetes ni costados).

marca_agua.json (rutas relativas al JSON):
    {"escudo": "img/escudo_stadio.png", "salida": "img/marca_nueva",
     "imagenes": {"img/camiseta.png": {"plantilla": [x, y, ancho, alto], "umbral": 0.3}}}

"umbral" es la coincidencia mínima con la plantilla; "cobertura", la fracción mínima de tela azul en la caja de un
escudo (más alta descarta falsos escudos en los bordes); "alto", el alto del escudo nuevo en píxeles; "intensidad",
cuánto más se aclara que la marca anterior; "contraste", lo mínimo que un trazo es más claro que la tela;
"agregar", centros aproximados [x, y] de escudos que la plantilla no encontró.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

AQUI = Path(__file__).resolve().parent


def tela_azul(img):
    b, r = img[..., 0].astype(int), img[..., 2].astype(int)
    return ((b > 95) & (r < 60)).astype(np.uint8)


def altas(img):
    b = img[..., 0].astype(np.float32)
    return b - cv2.GaussianBlur(b, (0, 0), 4)


def ubicar(hp, azul, plantilla, umbral, cobertura=0.3, agregar=()):
    x, y, w, h = plantilla
    t = hp[y - 4:y + h + 4, x - 4:x + w + 4].copy()
    res = cv2.matchTemplate(hp, t, cv2.TM_CCOEFF_NORMED)
    extra = []
    for ax, ay in agregar:  # escudos indicados a mano: se toma la mejor coincidencia a 10 px o menos
        px, py = ax - t.shape[1] // 2, ay - t.shape[0] // 2
        z = res[py - 10:py + 11, px - 10:px + 11]
        dy, dx = np.unravel_index(np.argmax(z), z.shape)
        extra.append((ax + dx - 10, ay + dy - 10))
    radio = int(0.6 * max(w, h))
    centros = []
    while True:
        _, v, _, (px, py) = cv2.minMaxLoc(res)
        if v < umbral:
            break
        cx, cy = px + t.shape[1] // 2, py + t.shape[0] // 2
        caja = azul[cy - h // 2:cy + h // 2, cx - w // 2:cx + w // 2]
        if caja.size and caja.mean() > cobertura:  # sobre tela azul, no en el fondo ni en un costado
            centros.append((cx, cy))
        cv2.circle(res, (px, py), radio, -1, -1)
    return centros + [c for c in extra if all(abs(c[0] - a) + abs(c[1] - b) > radio for a, b in centros)]


def trazo_escudo(ruta, alto):
    """Contorno y letras del escudo oficial, como máscara de alto dado (valores 0 a 1)."""
    rgba = cv2.imread(str(ruta), cv2.IMREAD_UNCHANGED)
    alfa = rgba[..., 3]
    escala = alto / alfa.shape[0]
    grosor = max(3, round(1.7 / escala))  # trazo de ~1,7 px en la imagen final
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grosor + 1, 2 * grosor + 1))
    solido = (alfa > 128).astype(np.uint8) * 255
    contorno = cv2.subtract(solido, cv2.erode(solido, k))
    letras = ((rgba[..., :3].max(axis=2) < 80) & (alfa > 128)).astype(np.uint8) * 255
    g = max(1, round(0.5 / escala))  # letras un poco más gruesas, como en la marca anterior
    letras = cv2.dilate(letras, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g + 1, 2 * g + 1)))
    m = cv2.max(contorno, letras)
    ancho = max(1, round(alfa.shape[1] * escala))
    return cv2.resize(m, (ancho, alto), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def procesar(ruta, cfg, escudo, salida):
    img = cv2.imread(str(ruta))
    azul = tela_azul(img)
    hp = altas(img)
    hp_azul = hp.copy()
    hp_azul[azul == 0] = 0
    x, y, w, h = cfg["plantilla"]
    centros = ubicar(hp_azul, azul, cfg["plantilla"], cfg.get("umbral", 0.3), cfg.get("cobertura", 0.3),
                     cfg.get("agregar", []))

    # 1. borrar la marca anterior: trazos más claros que la tela dentro de la caja de cada escudo
    trazos = np.zeros(azul.shape, np.uint8)
    pad = 6
    for cx, cy in centros:
        x0, y0 = max(cx - w // 2 - pad, 0), max(cy - h // 2 - pad, 0)
        x1, y1 = cx + w // 2 + pad, cy + h // 2 + pad
        trazos[y0:y1, x0:x1] = ((hp[y0:y1, x0:x1] > cfg.get("contraste", 5)) & (azul[y0:y1, x0:x1] > 0))
    trazos = cv2.dilate(trazos, np.ones((3, 3), np.uint8))
    base = cv2.inpaint(img, trazos * 255, 3, cv2.INPAINT_TELEA)

    # cuánto aclaraba la marca anterior (por canal), para que la nueva se vea igual de sutil
    sel = cv2.erode(trazos, np.ones((2, 2), np.uint8)) > 0
    factor = img[sel].astype(float).mean(axis=0) / np.maximum(base[sel].astype(float).mean(axis=0), 1)
    factor = np.clip(factor, 1.0, 1.6)

    # 2. dibujar el escudo oficial en cada centro, solo sobre la tela azul
    marca = trazo_escudo(escudo, cfg.get("alto", h))
    alfa = np.zeros(azul.shape, np.float32)
    mh, mw = marca.shape
    for cx, cy in centros:
        x0, y0 = cx - mw // 2, cy - mh // 2
        X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + mw, alfa.shape[1]), min(y0 + mh, alfa.shape[0])
        alfa[Y0:Y1, X0:X1] = np.maximum(alfa[Y0:Y1, X0:X1], marca[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0])
    alfa *= cv2.GaussianBlur(cv2.erode(azul, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8)
    a = alfa[..., None] * cfg.get("intensidad", 1.0)
    out = base.astype(float) * (1 + (factor - 1) * a)
    salida.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(salida), np.clip(out, 0, 255).astype(np.uint8))
    print(f"{salida.relative_to(AQUI)}: {len(centros)} escudos de marca de agua, aclarado {np.round(factor, 2)}")


def main(cfg_path):
    cfg_path = Path(cfg_path).resolve()
    cfg = json.loads(cfg_path.read_text())
    base = cfg_path.parent
    for ruta, c in cfg["imagenes"].items():
        procesar(base / ruta, c, base / cfg["escudo"], base / cfg["salida"] / Path(ruta).name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else AQUI / "marca_agua.json")
