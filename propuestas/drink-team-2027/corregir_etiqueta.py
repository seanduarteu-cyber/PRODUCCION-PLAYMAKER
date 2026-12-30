"""Corrige el nombre de la etiqueta del cuello de la camiseta roja ("PLAYNAKER" en el render).

Copia el texto "PLAYMAKER" de la etiqueta de la camiseta negra, lo lleva al tamaño y al tono de gris
de la etiqueta roja y lo pega sobre el texto borrado. Se corre después de reemplazar_logos.py:
    python3 propuestas/reemplazar_logos.py propuestas/drink-team-2027/logos.json
    python3 propuestas/drink-team-2027/corregir_etiqueta.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

DIR = Path(__file__).parent
ORIGEN = DIR / "img" / "camiseta_negra.png"          # etiqueta con el nombre bien escrito
DESTINO = DIR / "img" / "con_logos" / "camiseta_roja.jpg"
TEXTO_ORIGEN = (391, 121, 440, 129)                   # "PLAYMAKER" con 1 px de margen
TEXTO_DESTINO = (387, 129, 431, 136)                  # lugar del texto mal escrito
BORRAR = (385, 128, 433, 138)

src = np.asarray(Image.open(ORIGEN).convert("RGB")).astype(float)
dst = np.asarray(Image.open(DESTINO).convert("RGB")).astype(float)

# fondo y tono del texto en cada etiqueta
x0, y0, x1, y1 = BORRAR
marco = np.concatenate([dst[y0 - 2:y0, x0:x1].reshape(-1, 3), dst[y1:y1 + 2, x0:x1].reshape(-1, 3)])
fondo = np.median(marco, 0)
gris_dst = np.array([135.0, 136.0, 134.0])
dst[y0:y1, x0:x1] = fondo

sx0, sy0, sx1, sy1 = TEXTO_ORIGEN
lum = src[sy0:sy1, sx0:sx1].mean(2)
alfa = np.clip((lum - 11) / (163 - 11), 0, 1)
dx0, dy0, dx1, dy1 = TEXTO_DESTINO
alfa = np.asarray(Image.fromarray((alfa * 255).astype(np.uint8)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS)) / 255.0
zona = dst[dy0:dy1, dx0:dx1]
dst[dy0:dy1, dx0:dx1] = zona * (1 - alfa[..., None]) + gris_dst * alfa[..., None]

Image.fromarray(dst.round().clip(0, 255).astype(np.uint8)).save(DESTINO, quality=95)
print("OK ", DESTINO.relative_to(DIR))
