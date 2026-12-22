"""Pieza de lanzamiento de la camiseta oficial de la hinchada de Camiseta 22, frente y espalda, para redes y WhatsApp.

Uso (desde cualquier carpeta, después de generar el montaje del frente con reemplazar_logos.py):
    python3 propuestas/camiseta-22-2027/generar_redes.py

Formatos (JPG, en redes/):
  - Publicación 1080 x 1350 (4:5): feed de Instagram y Facebook, y para mandar por WhatsApp.
  - Historia 1080 x 1920 (9:16): historias de Instagram y estados de WhatsApp. Lo importante queda fuera de
    las franjas de arriba y abajo que tapan los botones de la aplicación.
"""

import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DIR = Path(__file__).parent
sys.path.insert(0, str(DIR))
from generar_propuesta import sin_fondo  # noqa: E402

FRENTE = DIR / "img" / "con_logos" / "camiseta_hincha.jpg"  # montaje con los logos Playmaker
ESPALDA = DIR / "img" / "camiseta_espalda.png"
IMG = DIR / "img" / "redes"
SALIDA = DIR / "redes"
CHROMES = ("/opt/pw-browsers/chromium_headless_shell-*/chrome-*/headless_shell",
           "/opt/pw-browsers/chromium_headless_shell-*/chrome-*/chrome-headless-shell")

FORMATOS = {  # nombre: (ancho, alto)
    "Publicacion_1080x1350": (1080, 1350),
    "Historia_1080x1920": (1080, 1920),
}

CSS = """
@font-face { font-family: "Poppins"; font-weight: 400; src: url("../../_recursos/fonts/Poppins-Regular.ttf"); }
@font-face { font-family: "Poppins"; font-weight: 600; src: url("../../_recursos/fonts/Poppins-SemiBold.ttf"); }
@font-face { font-family: "Playfair"; font-weight: 700; src: url("../../_recursos/fonts/PlayfairDisplay-Bold.ttf"); }
@font-face { font-family: "Playfair"; font-weight: 400; font-style: italic; src: url("../../_recursos/fonts/PlayfairDisplay-Italic.ttf"); }
:root { --negro: #111111; --rojo: #E3090D; --verde: #14B720; --gris: #BDBDBD; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: var(--negro); }
.lienzo { position: relative; overflow: hidden; color: #fff; font-family: "Poppins", sans-serif; text-align: center;
          background: radial-gradient(ellipse 70% 45% at 50% var(--brillo), #2C2C2C 0%, #161616 55%, var(--negro) 100%); }
/* las tres franjas de la camiseta, muy tenues, detrás de todo */
.franjas { position: absolute; inset: 0; display: flex; justify-content: center; gap: 70px; }
.franjas i { width: 110px; height: 100%; opacity: .09; }
.franjas i:nth-child(1), .franjas i:nth-child(3) { background: var(--rojo); }
.franjas i:nth-child(2) { background: var(--verde); }
.lienzo::after { content: ""; position: absolute; inset: 26px; border: 1.5px solid rgba(255,255,255,.22); pointer-events: none; }
.contenido { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; padding-top: var(--arriba); }
.logos { display: flex; align-items: center; gap: 30px; }
.logos .pm { height: var(--pm); }
.logos i { width: 1.5px; height: var(--banda); background: rgba(255,255,255,.4); }
.logos .banda { height: var(--banda); }
.kicker { margin-top: var(--g1); font-size: var(--k); font-weight: 600; letter-spacing: .34em; color: var(--gris);
          display: flex; align-items: center; gap: 14px; }
.kicker b { width: 12px; height: 12px; border-radius: 50%; background: var(--verde); display: block; }
.kicker b:last-child { background: var(--rojo); }
h1 { font-family: "Playfair"; font-weight: 700; font-size: var(--h1); line-height: 1; margin-top: 18px; letter-spacing: -.01em; }
.sub { font-family: "Playfair"; font-style: italic; font-size: var(--sub); color: #D6D6D6; margin-top: 16px; }
.camisetas { position: relative; display: flex; justify-content: center; align-items: flex-end; margin-top: var(--g2); }
.camisetas figure { position: relative; }
.camisetas img { height: var(--cam); display: block; filter: drop-shadow(0 26px 34px rgba(0,0,0,.75)); }
.camisetas .frente { transform: translateX(var(--cruce)); z-index: 2; }
.camisetas .espalda { transform: translateX(calc(-1 * var(--cruce))); z-index: 1; }
.camisetas .frente img { transform: rotate(-3.5deg); }
.camisetas .espalda img { transform: rotate(3.5deg); }
figcaption { margin-top: 18px; font-size: var(--k); font-weight: 600; letter-spacing: .3em; color: var(--gris);
             display: flex; justify-content: center; align-items: center; gap: 10px; }
figcaption b { width: 10px; height: 10px; border-radius: 50%; display: block; }
.frente figcaption b { background: var(--rojo); } .espalda figcaption b { background: var(--verde); }
.datos { display: flex; margin-top: var(--g3); }
.datos div { padding: 0 34px; border-left: 1.5px solid rgba(255,255,255,.3); }
.datos div:first-child { border-left: 0; }
.datos span { display: block; font-size: var(--k); letter-spacing: .26em; color: var(--gris); font-weight: 600; }
.datos strong { display: block; font-family: "Playfair"; font-weight: 700; font-size: var(--dato); margin-top: 4px; }
.pronto { margin-top: var(--g4); background: var(--rojo); color: #fff; font-weight: 600; font-size: var(--pronto);
          letter-spacing: .32em; padding: 16px 34px 16px calc(34px + .32em); border-radius: 4px; }
.web { margin-top: 16px; font-size: var(--web); letter-spacing: .12em; color: #E6E6E6; }
"""

VARIABLES = {  # tamaños por formato
    "Publicacion_1080x1350": "--brillo: 58%; --arriba: 64px; --pm: 34px; --banda: 64px; --g1: 34px; --k: 19px; "
                             "--h1: 96px; --sub: 31px; --g2: 26px; --cam: 560px; --cruce: 26px; --g3: 30px; "
                             "--dato: 36px; --g4: 30px; --pronto: 22px; --web: 22px;",
    "Historia_1080x1920": "--brillo: 52%; --arriba: 210px; --pm: 40px; --banda: 76px; --g1: 58px; --k: 22px; "
                          "--h1: 112px; --sub: 36px; --g2: 50px; --cam: 680px; --cruce: 30px; --g3: 52px; "
                          "--dato: 42px; --g4: 50px; --pronto: 26px; --web: 26px;",
}


def html(nombre):
    ancho, alto = FORMATOS[nombre]
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Camiseta 22, lanzamiento</title>
<style>{CSS}
.lienzo {{ width: {ancho}px; height: {alto}px; {VARIABLES[nombre]} }}</style></head><body>
<div class="lienzo">
  <div class="franjas"><i></i><i></i><i></i></div>
  <div class="contenido">
    <div class="logos"><img class="pm" src="../../_recursos/playmaker_logo_horizontal_blanco.png" alt="Playmaker"><i></i>
      <img class="banda" src="../img/propuesta/logo_camiseta22.png" alt="Camiseta 22"></div>
    <div class="kicker"><b></b>LANZAMIENTO OFICIAL<b></b></div>
    <h1>Ponte la camiseta</h1>
    <div class="sub">La camiseta oficial de la hinchada de Camiseta 22</div>
    <div class="camisetas">
      <figure class="frente"><img src="../img/redes/frente.png" alt="Camiseta, frente"><figcaption><b></b>FRENTE</figcaption></figure>
      <figure class="espalda"><img src="../img/redes/espalda.png" alt="Camiseta, espalda"><figcaption><b></b>ESPALDA</figcaption></figure>
    </div>
    <div class="datos">
      <div><span>TALLAS</span><strong>4 a 4XL</strong></div>
      <div><span>DISEÑO</span><strong>Sublimado</strong></div>
      <div><span>TELA</span><strong>PRO</strong></div>
    </div>
    <div class="pronto">MUY PRONTO</div>
    <div class="web">playmaker.cl</div>
  </div>
</div>
</body></html>
"""


def recortar_ruedo(im, alto_zona=0.14):
    """Corta la camiseta en la línea del ruedo. En los renders, bajo el ruedo queda la sombra gris del estudio y las
    franjas se salen del borde de la tela; sobre fondo negro eso se ve como una banda gris. La línea del ruedo se
    ajusta con una curva a lo más bajo de la tela negra de cada columna (las líneas negras de las ilustraciones
    quedan fuera como valores atípicos)."""
    a = np.asarray(im).copy()
    h, w, _ = a.shape
    oscuro = (a[..., :3].max(axis=2) < 42) & (a[..., 3] > 200)
    y0 = int(h * (1 - alto_zona))
    xs, ys = [], []
    for x in range(w):
        col = np.nonzero(oscuro[y0:, x])[0]
        if len(col):
            xs.append(x)
            ys.append(y0 + col.max())
    xs, ys = np.array(xs), np.array(ys)
    m = np.ones(len(xs), bool)
    for _ in range(6):
        c = np.polyfit(xs[m], ys[m], 4)
        r = ys - np.polyval(c, xs)
        m = np.abs(r) < max(4, 2.5 * np.std(r[m]))
    curva = np.polyval(c, np.arange(w))
    corte = np.clip((curva[None, :] - 1 - np.arange(h)[:, None]) / 1.5, 0, 1)  # borde suave de 1,5 px
    corte[:y0] = 1
    a[..., 3] = (a[..., 3] * corte).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    SALIDA.mkdir(exist_ok=True)
    for origen, destino in ((FRENTE, "frente.png"), (ESPALDA, "espalda.png")):
        im = recortar_ruedo(sin_fondo(Image.open(origen)))
        im.crop(im.getbbox()).save(IMG / destino)
    chrome = next((c for g in CHROMES for c in sorted(Path("/").glob(g.lstrip("/"))) if os.access(c, os.X_OK)), None)
    if chrome is None:
        sys.exit("No se encontró Chromium en /opt/pw-browsers")
    for nombre, (ancho, alto) in FORMATOS.items():
        pagina = SALIDA / f"lanzamiento_{nombre.split('_')[0].lower()}.html"
        pagina.write_text(html(nombre), encoding="utf-8")
        captura = SALIDA / "captura_2x.png"
        # se captura al doble de resolución y se reduce, para que letras y bordes queden finos
        subprocess.run([str(chrome), "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                        f"--window-size={ancho},{alto}", "--virtual-time-budget=5000", f"--screenshot={captura}",
                        pagina.resolve().as_uri()], check=True, capture_output=True)
        im = Image.open(captura).convert("RGB").crop((0, 0, ancho * 2, alto * 2)).resize((ancho, alto), Image.LANCZOS)
        destino = SALIDA / f"Camiseta22_Lanzamiento_{nombre}.jpg"
        im.save(destino, quality=93, optimize=True, subsampling=0)
        captura.unlink()
        print("OK ", destino.relative_to(DIR.parent.parent), im.size)


if __name__ == "__main__":
    main()
