"""Listado de asociaciones de básquetbol de Chile, en Excel y PDF.

    python3 propuestas/asociaciones-basquetbol/generar_listado.py

Datos de https://www.febachile.cl/asociaciones/ (Federación de Básquetbol de Chile), consultada el
10 de diciembre de 2026: nombre de cada asociación, su presidente o presidenta, su correo y su red social.
La Federación no publica teléfonos por asociación.
Crea Listado_Asociaciones_Basquetbol_Chile.xlsx, listado_asociaciones.html y Listado_Asociaciones_Basquetbol_Chile.pdf.
"""
import html
import subprocess
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.page import PageMargins

DIR = Path(__file__).resolve().parent
XLSX = DIR / "Listado_Asociaciones_Basquetbol_Chile.xlsx"
HTML = DIR / "listado_asociaciones.html"
PDF = DIR / "Listado_Asociaciones_Basquetbol_Chile.pdf"
FUENTE_WEB = "https://www.febachile.cl/asociaciones/"

# asociación, región, presidente o presidenta, correo, red social o sitio, observación (de norte a sur)
ASOCIACIONES = [
    ("Asociación de Básquetbol Arica", "Arica y Parinacota", "Freddy Lohse Jiménez", "asociacion.aba.xv@gmail.com",
     "facebook.com/groups/349044981826296", ""),
    ("Asociación de Básquetbol Federado Iquique", "Tarapacá", "Hipólito Castillo Rojas", "abfi.iquique@gmail.com",
     "instagram.com/abfi_iquique", ""),
    ("Asociación de Básquetbol Antofagasta", "Antofagasta", "Guilayne Ortiz Cortez", "abaantofagasta@gmail.com",
     "twitter.com/AbaAntofagasta", ""),
    ("Asociación Regional de Básquetbol de Atacama", "Atacama", "Rodrigo Muñoz Ortiz", "asoc.basquetbolatacama@gmail.com",
     "instagram.com/arbat_atacama", ""),
    ("Asociación del Elqui", "Coquimbo", "José Rosendo Gahona Ávila", "asociacionbasquetbolelqui@gmail.com", "", ""),
    ("Asociación de Básquetbol La Serena", "Coquimbo", "Carolina Marín", "abasquetserena@gmail.com",
     "instagram.com/asoc.basquetlaserena", ""),
    ("Asociación de Básquetbol Coquimbo", "Coquimbo", "Sofía Pastén Rivera", "asociaciondebasquetbolcoquimbo@gmail.com",
     "instagram.com/basquet_coquimbo", ""),
    ("Asociación de Illapel", "Coquimbo", "Marco Latorre Fredes", "asoc.basquetbolillapel@gmail.com",
     "instagram.com/abillapel", ""),
    ("Asociación de Básquetbol Valparaíso Masculino", "Valparaíso", "Luis Pacheco Barra", "secretariaabvalpo@gmail.com",
     "instagram.com/abvalpo", ""),
    ("Asociación Femenina de Básquetbol Valparaíso", "Valparaíso", "Paola Duarte Moreno", "contacto.afbs@gmail.com",
     "instagram.com/asociacion_fbv",
     "La Federación publica el mismo correo que la Asociación Femenina de Santiago: confirmar."),
    ("Asociación de Básquetbol Viña del Mar", "Valparaíso", "Manuel Espinoza Pérez", "basquetbol.vdm.chile@gmail.com",
     "facebook.com/ABVMCHILE", ""),
    ("Asociación de Básquetbol Marga Marga", "Valparaíso", "Carlos Saavedra Lyng", "asocmargamarga@gmail.com",
     "instagram.com/abmargamarga", ""),
    ("Asociación de Básquetbol San Felipe", "Valparaíso", "Mayeiza Cortés Maldonado", "asociacion.abar.sanfelipe@gmail.com",
     "instagram.com/abarsanfelipe", ""),
    ("Asociación de Básquetbol Santiago", "Metropolitana", "Roberto Sepúlveda Salinas", "info@lasantiago.cl",
     "instagram.com/asocstgo", ""),
    ("Asociación Femenina de Básquetbol Santiago", "Metropolitana", "Mauricio Moreno", "contacto.afbs@gmail.com",
     "instagram.com/afbs.chile", ""),
    ("Asociación Regional de Básquetbol Metropolitano", "Metropolitana", "Alonso Norambuena", "metropolitana.arbam@gmail.com",
     "instagram.com/arbam.metrobasket", ""),
    ("Asociación de Básquetbol Las Condes", "Metropolitana", "Horacio Contador Arratia", "lascondesasociacion@gmail.com",
     "instagram.com/liga.lascondes.basket", ""),
    ("Asociación de Básquetbol Puente Alto", "Metropolitana", "Ximena Cárdenas Abarca", "ximenota_linda@hotmail.com",
     "instagram.com/asoc.basquet.ptealto", "Correo personal de la presidenta."),
    ("Asociación de Básquetbol Puente Alto Cordillera", "Metropolitana", "Carmen Ortega Canales", "asoc.cordptealto@gmail.com",
     "facebook.com/Asociacion-de-Basquetbol-Cordillera-Puente-Alto-Oficial-751282398300468", ""),
    ("Asociación de Básquetbol Rancagua", "O'Higgins", "Gustavo Ahumada Barrios", "presidente@abrancagua.cl",
     "instagram.com/abasquetrancagua", ""),
    ("Asociación de Básquetbol San Fernando", "O'Higgins", "Patricia Ibaceta Jara", "asoc.basquetbolsnfdo@gmail.com",
     "facebook.com/ASOCBASQUETBOLSANFERNANDO", ""),
    ("Asociación de Básquetbol Curicó", "Maule", "Arnaldo Guerra", "asociacion.basquetbol.curico.2022@gmail.com",
     "facebook.com/asociacionbasquetbolcurico", ""),
    ("Asociación de Básquetbol Talca", "Maule", "Claudio Labra Arancibia", "abatalca@gmail.com", "instagram.com/abatalca", ""),
    ("Asociación de Básquetbol Regional Maule", "Maule", "Manuel Herrera Blanco", "arbamaule2021@gmail.com",
     "instagram.com/arbamaule", ""),
    ("Asociación de Básquetbol Chillán", "Ñuble", "Yenifer Montecino Mazurka", "asociaciondebasquetbolchillan@gmail.com", "",
     "Sin sitio web disponible."),
    ("Asociación de Básquetbol Bío Bío", "Biobío", "Carla Chovar Ramírez", "biobio.asociacion@gmail.com",
     "instagram.com/biobio.asociacion", ""),
    ("Asociación de Básquetbol Temuco", "La Araucanía", "Milton Smythe Bendel", "abtemuco@gmail.com",
     "instagram.com/asoc_temuconielol", ""),
    ("Asociación Regional Araucanía", "La Araucanía", "Karla Bastías Yévenes", "karla.bastias.yevenes@gmail.com",
     "instagram.com/liga_asociacion_araucania", "Correo personal de la presidenta."),
    ("Asociación de Básquetbol Valdivia", "Los Ríos", "Luis Zúñiga Tobar", "asociaciondebasquetbol@gmail.com",
     "instagram.com/asoc_basquet_valdivia", ""),
    ("Asociación de Básquetbol Osorno", "Los Lagos", "Carlos Sáenz", "abo.osorno@gmail.com", "instagram.com/abosorno_", ""),
    ("Asociación de Básquetbol Puerto Varas", "Los Lagos", "Juan Manríquez Queirolo", "abpvaras@gmail.com",
     "instagram.com/asociacionpuertovaras", ""),
    ("Asociación de Básquetbol Puerto Montt", "Los Lagos", "Javier Rojas González", "asobasquetpm@gmail.com",
     "instagram.com/asobasquetbolpm", ""),
    ("Asociación de Básquetbol Ancud", "Los Lagos", "Jaime Velásquez Subiabre", "asociaciondebasquetbolancud@gmail.com",
     "facebook.com/AsociacionBasquetbolAncud", ""),
    ("Asociación de Básquetbol Castro", "Los Lagos", "Juan Sullivan Gallardo", "asobasquetcastro@gmail.com",
     "twitter.com/basquetcastro", ""),
    ("Asociación Deportiva de Básquetbol Austral de Coyhaique", "Aysén", "Hernán Vera Asencio",
     "asociacionbasquetbolaustral@gmail.com", "instagram.com/asociacion_basket_austral", ""),
    ("Asociación de Básquetbol Punta Arenas", "Magallanes", "Javier Mimica Cárdenas", "asobasparenas@gmail.com",
     "instagram.com/basquetbol_punta_arenas", ""),
    ("Asociación de Básquetbol Última Esperanza", "Magallanes", "Jorge Alarcón Viano", "basquetbol.natales@gmail.com",
     "instagram.com/basquet_pto_natales", "Puerto Natales."),
]

NOTAS = [
    "Fuente, consultada el 10 de diciembre de 2026:",
    f"Federación de Básquetbol de Chile (FEBACHILE), página de asociaciones: {FUENTE_WEB}",
    "La Federación publica el presidente o presidenta y el correo de cada asociación, pero no sus teléfonos. "
    "Contacto general de la Federación: +56 2 3282 4966, febachile@gmail.com.",
]

AZUL = "141E3C"
ARIAL = "Arial"


# ---------------------------------------------------------------- Excel

def excel():
    wb = Workbook()
    ws = wb.active
    ws.title = "ASOCIACIONES"
    ws.sheet_view.showGridLines = False
    cols = [("N°", 5), ("Asociación", 46), ("Región", 18), ("Presidente o presidenta", 28), ("Correo", 42),
            ("Red social o sitio web", 44), ("Observaciones", 44)]
    ws["A1"] = "Asociaciones de básquetbol de Chile"
    ws["A1"].font = Font(name=ARIAL, size=16, bold=True, color=AZUL)
    ws["A2"] = f"{len(ASOCIACIONES)} asociaciones afiliadas a la Federación de Básquetbol de Chile, con su presidencia y correo."
    ws["A2"].font = Font(name=ARIAL, size=10, italic=True, color="5A6080")
    fila = 4
    for c, (t, w) in enumerate(cols, 1):
        celda = ws.cell(fila, c, t)
        celda.font = Font(name=ARIAL, size=10, bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor=AZUL)
        celda.alignment = Alignment(vertical="center")
        ws.column_dimensions[celda.column_letter].width = w
    ws.row_dimensions[fila].height = 22
    borde = Border(bottom=Side(style="thin", color="D5DAE8"))
    for i, (nombre, region, pres, correo, red, obs) in enumerate(ASOCIACIONES, 1):
        r = fila + i
        for c, v in enumerate([i, nombre, region, pres, correo, red, obs], 1):
            celda = ws.cell(r, c, v if v != "" else None)
            celda.font = Font(name=ARIAL, size=10, bold=(c == 2))
            celda.alignment = Alignment(vertical="top", wrap_text=(c == 7), horizontal="center" if c == 1 else None)
            celda.border = borde
            if r % 2 == 0:
                celda.fill = PatternFill("solid", fgColor="F4F6FB")
            if c == 6 and v:
                celda.hyperlink = "https://" + v
                celda.font = Font(name=ARIAL, size=10, color="263A8F", underline="single")
    fin = fila + len(ASOCIACIONES)
    ws.auto_filter.ref = f"A{fila}:{ws.cell(fin, len(cols)).coordinate}"
    ws.freeze_panes = ws.cell(fila + 1, 3)
    for k, nota in enumerate(NOTAS):
        ws.cell(fin + 2 + k, 1, nota).font = Font(name=ARIAL, size=9, bold=(k == 0), color="5A6080")
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)
    ws.print_title_rows = f"{fila}:{fila}"
    wb.save(XLSX)


# ---------------------------------------------------------------- PDF

POR_PAGINA = (20, 17)
COLS = [("N°", 8), ("ASOCIACIÓN", 64), ("REGIÓN", 25), ("PRESIDENTE O PRESIDENTA", 43), ("CORREO", 66), ("RED SOCIAL", 55)]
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
h1 span { font-size: 11pt; color: var(--gris); }
.intro { font-size: 8.4pt; color: var(--gris); margin-top: 3px; }
table { width: 100%; border-collapse: collapse; margin-top: 9px; table-layout: fixed; }
th { background: var(--navy); color: var(--marfil); font-size: 6.2pt; letter-spacing: 1.2px; font-weight: 600; text-align: left; padding: 6px 5px; }
td { font-size: 7.4pt; padding: 4px 4px; border-bottom: 0.6pt solid var(--linea); vertical-align: top; line-height: 1.35; }
td.mail { white-space: nowrap; font-size: 7.1pt; }
tr:nth-child(even) td { background: #FAF8F1; }
td.n { color: var(--oro); font-weight: 600; text-align: center; }
td b { font-weight: 600; color: var(--navy); }
td.red { font-size: 6.6pt; white-space: nowrap; }
td.red a { color: var(--gris); text-decoration: none; }
sup { color: var(--oro); font-weight: 600; font-size: 6pt; }
.notas { margin-top: 9px; font-size: 6.8pt; color: var(--gris); line-height: 1.55; }
.notas b { color: var(--texto); font-weight: 600; }
.pie { position: absolute; left: 18mm; right: 18mm; bottom: 10mm; display: flex; align-items: center; justify-content: space-between;
       border-top: 0.6pt solid var(--linea); padding-top: 5px; font-size: 5.6pt; letter-spacing: 1.6px; color: var(--gris); }
.pie img { height: 9px; }
.pie .num { font-family: "Playfair"; font-size: 8.5pt; letter-spacing: 0; color: var(--navy); }
"""


def e(t):
    return html.escape(t or "")


def red_corta(url):
    """Etiqueta breve de la red social para el PDF (el enlace completo queda en el Excel y en el hipervínculo)."""
    sitio, _, cuenta = url.partition("/")
    if sitio == "instagram.com":
        return f"Instagram @{cuenta}"
    if sitio == "twitter.com":
        return f"X @{cuenta}"
    if cuenta.startswith("groups/"):
        return "Facebook (grupo)"
    return f"Facebook /{cuenta}" if len(cuenta) <= 20 else "Facebook (página oficial)"


def pdf():
    assert sum(POR_PAGINA) == len(ASOCIACIONES)
    # las observaciones van como notas numeradas al pie, para que cada fila quede en una línea
    marcas, notas_filas = {}, []
    for i, a in enumerate(ASOCIACIONES, 1):
        if a[5]:
            notas_filas.append(f"<sup>{len(notas_filas) + 1}</sup> {e(a[0])}: {e(a[5])}")
            marcas[i] = len(notas_filas)
    colgroup = "".join(f"<col style='width:{w}mm'>" for _, w in COLS)
    thead = "".join(f"<th>{t}</th>" for t, _ in COLS)
    paginas, inicio = [], 0
    for n, cuantas in enumerate(POR_PAGINA, 1):
        filas = ""
        for k, (nombre, region, pres, correo, red, _) in enumerate(ASOCIACIONES[inicio:inicio + cuantas]):
            i = inicio + k + 1
            sup = f" <sup>{marcas[i]}</sup>" if i in marcas else ""
            enlace = f"<a href='https://{e(red)}'>{e(red_corta(red))}</a>" if red else ""
            filas += (f"<tr><td class='n'>{i}</td><td><b>{e(nombre)}</b>{sup}</td><td>{e(region)}</td><td>{e(pres)}</td>"
                      f"<td class='mail'>{e(correo)}</td><td class='red'>{enlace}</td></tr>")
        inicio += cuantas
        primera, ultima = n == 1, n == len(POR_PAGINA)
        titulo = ("<h1>Asociaciones de básquetbol de Chile</h1>"
                  f"<p class='intro'>{len(ASOCIACIONES)} asociaciones afiliadas a la Federación de Básquetbol de Chile, "
                  "con su presidencia y correo de contacto.</p>") if primera else \
            "<h1>Asociaciones de básquetbol de Chile <span>(continuación)</span></h1>"
        notas = ""
        if ultima:
            notas = ("<div class='notas'>" + "<br>".join(notas_filas) + "<br><br>"
                     + "<br>".join((f"<b>{e(t)}</b>" if k == 0 else e(t)) for k, t in enumerate(NOTAS)) + "</div>")
        paginas.append(
            "<section class='page'><div class='cab'><b>ASOCIACIONES DE BÁSQUETBOL DE CHILE</b><span>LISTADO DE CONTACTOS</span></div>"
            f"{titulo}<table><colgroup>{colgroup}</colgroup><thead><tr>{thead}</tr></thead><tbody>{filas}</tbody></table>{notas}"
            "<div class='pie'><span>UN CLUB, UNA FAMILIA.</span>"
            f"<img src='../_recursos/playmaker_logo_horizontal_navy.png' alt='Playmaker'><span class='num'>{n:02d}</span></div></section>")
    HTML.write_text("<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Asociaciones de básquetbol de Chile</title>"
                    f"<style>{CSS}</style></head><body>{''.join(paginas)}</body></html>", encoding="utf-8")
    subprocess.run(["bash", str(DIR.parent / "html_a_pdf.sh"), str(HTML), str(PDF)], check=True)


def main():
    excel()
    pdf()
    print(XLSX.name, PDF.name, len(ASOCIACIONES), "asociaciones")


if __name__ == "__main__":
    main()
