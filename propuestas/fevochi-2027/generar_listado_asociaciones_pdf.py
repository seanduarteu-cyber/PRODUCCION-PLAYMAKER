"""Listado de asociaciones de vóleibol de Chile, en PDF.

    python3 propuestas/fevochi-2027/generar_listado_asociaciones_pdf.py

Usa los mismos datos que generar_listado_asociaciones.py (el Excel) y crea
listado_asociaciones.html y Listado_Asociaciones_Voleibol_Chile.pdf, en A4 horizontal.
"""
import html
import subprocess
from pathlib import Path

from generar_listado_asociaciones import ASOCIACIONES, NOTAS, telefono

DIR = Path(__file__).resolve().parent
HTML = DIR / "listado_asociaciones.html"
PDF = DIR / "Listado_Asociaciones_Voleibol_Chile.pdf"
POR_PAGINA = (13, 14)

CSS = """
@font-face { font-family: "Poppins"; font-weight: 400; src: url("../_recursos/fonts/Poppins-Regular.ttf"); }
@font-face { font-family: "Poppins"; font-weight: 600; src: url("../_recursos/fonts/Poppins-SemiBold.ttf"); }
@font-face { font-family: "Playfair"; font-weight: 700; src: url("../_recursos/fonts/PlayfairDisplay-Bold.ttf"); }
@page { size: A4 landscape; margin: 0; }
:root { --navy: #141E3C; --oro: #B1A542; --marfil: #F7F3E7; --texto: #1C2233; --gris: #6E7280; --linea: #DCD8CB; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: "Poppins", sans-serif; color: var(--texto); -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 297mm; height: 210mm; position: relative; overflow: hidden; page-break-after: always; padding: 15mm 18mm 0; }
.page:last-child { page-break-after: auto; }
.page::before { content: ""; position: absolute; inset: 6mm; border: 0.6pt solid var(--oro); }
.cab { display: flex; justify-content: space-between; font-size: 6.4pt; letter-spacing: 2.2px; padding-bottom: 6px; border-bottom: 0.6pt solid var(--linea); }
.cab b { color: var(--oro); font-weight: 600; }
.cab span { color: var(--gris); }
h1 { font-family: "Playfair"; font-weight: 700; font-size: 20pt; color: var(--navy); margin-top: 9px; }
.intro { font-size: 8.4pt; color: var(--gris); margin-top: 3px; }
table { width: 100%; border-collapse: collapse; margin-top: 9px; table-layout: fixed; }
th { background: var(--navy); color: var(--marfil); font-size: 6.2pt; letter-spacing: 1.2px; font-weight: 600; text-align: left; padding: 6px 5px; }
td.nw { white-space: nowrap; }
td.mail { white-space: nowrap; font-size: 7.1pt; }
td { font-size: 7.4pt; padding: 4px 5px; border-bottom: 0.6pt solid var(--linea); vertical-align: top; line-height: 1.35; word-wrap: break-word; }
tr:nth-child(even) td { background: #FAF8F1; }
td.n { color: var(--oro); font-weight: 600; text-align: center; }
td b { font-weight: 600; color: var(--navy); }
small { display: block; font-size: 6.6pt; color: var(--gris); line-height: 1.3; }
td.obs { font-size: 6.6pt; color: var(--gris); }
.notas { margin-top: 10px; font-size: 6.8pt; color: var(--gris); line-height: 1.55; }
.notas b { color: var(--texto); font-weight: 600; }
.pie { position: absolute; left: 18mm; right: 18mm; bottom: 10mm; display: flex; align-items: center; justify-content: space-between;
       border-top: 0.6pt solid var(--linea); padding-top: 5px; font-size: 5.6pt; letter-spacing: 1.6px; color: var(--gris); }
.pie img { height: 9px; }
.pie .num { font-family: "Playfair"; font-size: 8.5pt; letter-spacing: 0; color: var(--navy); }
"""

COLS = [("N°", 8), ("ASOCIACIÓN", 44), ("REGIÓN", 23), ("CONTACTO", 40), ("TELÉFONO", 29), ("CORREO", 64), ("FUENTE", 20), ("OBSERVACIONES", 33)]
FUENTE_CORTA = {"Página web FEVOCHI": "Web FEVOCHI", "Listado FEVOCHI 2021": "Listado 2021"}


def e(t):
    return html.escape(t or "")


def fila(i, a):
    lugar, region, nombre, contacto, fonos, correos, fuente, obs = a
    asoc = f"<b>{e(lugar)}</b>" + (f"<small>{e(nombre)}</small>" if nombre else "")
    fonos = "<br>".join(e(telefono(f)) for f in fonos)
    correos = "<br>".join(e(c) for c in correos)
    return (f"<tr><td class='n'>{i}</td><td>{asoc}</td><td>{e(region)}</td><td>{e(contacto)}</td>"
            f"<td class='nw'>{fonos}</td><td class='mail'>{correos}</td><td class='nw'>{e(FUENTE_CORTA.get(fuente, fuente))}</td><td class='obs'>{e(obs)}</td></tr>")


def pagina(n, total, filas, inicio, primera, ultima):
    cab = "<div class='cab'><b>ASOCIACIONES DE VÓLEIBOL DE CHILE</b><span>LISTADO DE CONTACTOS</span></div>"
    titulo = ""
    if primera:
        titulo = (f"<h1>Asociaciones de vóleibol de Chile</h1><p class='intro'>{len(ASOCIACIONES)} asociaciones del listado "
                  "oficial de la Federación de Vóleibol de Chile, con los contactos actualizados de su página web.</p>")
    else:
        titulo = "<h1>Asociaciones de vóleibol de Chile <span style='font-size:11pt;color:#6E7280'>(continuación)</span></h1>"
    colgroup = "".join(f"<col style='width:{w}mm'>" for _, w in COLS)
    thead = "".join(f"<th>{t}</th>" for t, _ in COLS)
    cuerpo = "".join(fila(inicio + k, a) for k, a in enumerate(filas))
    notas = ""
    if ultima:
        notas = "<div class='notas'>" + "<br>".join(
            (f"<b>{e(t)}</b>" if k == 0 else e(t)) for k, t in enumerate(NOTAS)) + "</div>"
    pie = (f"<div class='pie'><span>UN CLUB, UNA FAMILIA.</span>"
           f"<img src='../_recursos/playmaker_logo_horizontal_navy.png' alt='Playmaker'><span class='num'>{n:02d}</span></div>")
    return (f"<section class='page'>{cab}{titulo}<table><colgroup>{colgroup}</colgroup><thead><tr>{thead}</tr></thead>"
            f"<tbody>{cuerpo}</tbody></table>{notas}{pie}</section>")


def main():
    assert sum(POR_PAGINA) == len(ASOCIACIONES)
    paginas, i = [], 0
    for n, cuantas in enumerate(POR_PAGINA, 1):
        paginas.append(pagina(n, len(POR_PAGINA), ASOCIACIONES[i:i + cuantas], i + 1, n == 1, n == len(POR_PAGINA)))
        i += cuantas
    HTML.write_text(f"<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Asociaciones de vóleibol de Chile</title>"
                    f"<style>{CSS}</style></head><body>{''.join(paginas)}</body></html>", encoding="utf-8")
    subprocess.run(["bash", str(DIR.parent / "html_a_pdf.sh"), str(HTML), str(PDF)], check=True)


if __name__ == "__main__":
    main()
