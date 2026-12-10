"""Listado de asociaciones de vóleibol de Chile, en Excel.

    python3 propuestas/fevochi-2027/generar_listado_asociaciones.py

Crea Listado_Asociaciones_Voleibol_Chile.xlsx con las asociaciones del listado oficial de la
Federación de Vóleibol de Chile (PDF de 2021, https://www.fevochi.cl/asociaciones/), con los
contactos que la página web de la Federación tiene actualizados (https://www.fevochi.cl/asociaciones-2/),
consultadas el 9 de diciembre de 2026.
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.page import PageMargins

DIR = Path(__file__).resolve().parent
SALIDA = DIR / "Listado_Asociaciones_Voleibol_Chile.xlsx"

WEB = "Página web FEVOCHI"
PDF = "Listado FEVOCHI 2021"

# lugar, región, nombre registrado en la página web, contacto, teléfonos, correos, fuente, observación
ASOCIACIONES = [
    ("Arica", "Arica y Parinacota", "Asociación de Voleibol Arica", "Daniel Silva Ortiz", ["930781524", "941406316"],
     ["asociaciondevoleibolarica@outlook.cl", "daniel.silva@outlook.cl"], WEB,
     "La página web escribe el primer correo con un error de tipeo (voliebol en vez de voleibol)."),
    ("Iquique", "Tarapacá", "Asociación de Voleibol de Iquique", "Carlos Segovia", ["944567535"],
     ["carlossegoviaiqq0@gmail.com", "luispatricio39@gmail.com"], WEB,
     "En 2021 el contacto era Luis Carvajal Veliz."),
    ("Alto Hospicio", "Tarapacá", "Asociación Deportiva Social y Cultural AVALTOH", "Patricia Rojas Osorio", ["928690754"],
     ["avaltoh.colibri@gmail.com"], WEB,
     "En 2021 el contacto era Angelina Pizarro Estay (avocaho@live.cl)."),
    ("Antofagasta", "Antofagasta", "", "Cheryl Robles Araya", ["976334280"], ["aso.voley.antofagasta@gmail.com"], PDF, ""),
    ("La Serena", "Coquimbo", "Asociación Deportiva Local de Voleibol La Serena", "Patricia Campaña", ["979930562"],
     ["serenavoley@gmail.com"], WEB, "No aparece en el listado de 2021."),
    ("Quillota", "Valparaíso", "Asociación Pro Voleibol de Quillota", "Gilda Villarroel Castillo", ["979225944"],
     ["agroviva@gmail.com", "aprovoquillota21@gmail.com"], WEB,
     "Teléfono del listado de 2021: la página web repite el de Arica, que parece un error de copia."),
    ("San Felipe", "Valparaíso", "Asociación Deportiva Local de Voleibol de San Felipe", "Tatiana Ibaceta Noguera",
     ["994720161", "992301009"], ["asvosanfe@gmail.com", "silviohumberto@hotmail.com"], WEB, ""),
    ("Villa Alemana", "Valparaíso", "", "Rubén Ugarte Rodríguez", ["978620770"], ["adevoleibol.va@gmail.com", "rugarodri@gmail.com"], PDF, ""),
    ("Quilicura", "Metropolitana", "", "Jorge Elías Soto Aguayo", ["990400034"], ["asociacionlvq@gmail.com", "elias.soto.23@hotmail.com"], PDF, ""),
    ("Pudahuel", "Metropolitana", "", "Claudia Catalina Díaz Cortés", ["954108615"], ["asvopu@gmail.com", "ccdiaz78@gmail.com"], PDF, ""),
    ("Santiago", "Metropolitana", "", "Claudia Sepúlveda Ortiz", ["966564652"], ["asovoleibolsantiago@gmail.com", "clau.rrpp@gmail.com"], PDF, ""),
    ("Puente Alto", "Metropolitana", "", "Ivert Mondaca Farías", ["991978769"], ["avopa07@gmail.com", "ivertmon@hotmail.com"], PDF, ""),
    ("San Bernardo", "Metropolitana", "", "Roberto Hernández Silva", ["968497432"],
     ["asociacionvoleibolsanbernardo@gmail.com", "medinabravo.johanna@gmail.com"], PDF, ""),
    ("Rancagua", "O'Higgins", "", "Victoria Osorio Madrid", ["985363807"], ["vicky.osorio4@gmail.com"], PDF, ""),
    ("Regional O'Higgins", "O'Higgins", "", "Osvaldo Muñoz García", ["997462794"], ["voleyregionalohiggins@gmail.com", "lalofilo@gmail.com"], PDF, ""),
    ("Curicó", "Maule", "", "Ítalo Martínez Izeta", ["989480205"], ["asociacionvoleibolcurico@gmail.com", "imizeta@gmail.com"], PDF, ""),
    ("Linares", "Maule", "", "Patricio Valdivieso Castro", ["992098911"], ["patovaldivieso@gmail.com"], PDF, ""),
    ("Chillán", "Ñuble", "", "Jorge Roa Valdebenito", ["976759500"], ["jroa27@gmail.com"], PDF, ""),
    ("Concepción (Biobío)", "Biobío", "", "Mirna Viviana Oñate Castillo", ["996415243"], ["asociacionvoleibolbiobio@gmail.com", "vmoreno@edelweis.cl"], PDF, ""),
    ("Lota", "Biobío", "", "Aurelia Ormeño Carvallo", ["962003957"], ["agruvol@hotmail.com"], PDF, ""),
    ("Temuco", "La Araucanía", "", "Karem Bruna Viveros", ["993460085"], ["avoltemuco@gmail.com", "karembruna0507@gmail.com"], PDF, ""),
    ("Regional Araucanía", "La Araucanía", "", "Maddeleyn Villegas Moreira", ["975280163"], ["asociacionregionalaraucania@gmail.com"], PDF, ""),
    ("Valdivia", "Los Ríos", "", "Sebastián Reyes Faúndez", ["999468949"], ["asovolval@gmail.com"], PDF, ""),
    ("Río Bueno", "Los Ríos", "", "José Alejandro Vidal Saldaña", ["971267141"], ["jose.alejandro.vidals@gmail.com", "r_soto@hotmail.es"], PDF, ""),
    ("Los Lagos", "Los Lagos", "", "Guillermo Gutiérrez Laclote", ["987690879"], ["loslagosvoley@gmail.com", "guille.guti.laclote@gmail.com"], PDF, ""),
    ("Puerto Aysén", "Aysén", "", "Otto Gnieser Mansilla", ["966163950"], ["nanovolley@gmail.com"], PDF, ""),
    ("Punta Arenas (Magallanes)", "Magallanes", "", "Bladimiro Iván López Muñoz", ["996403477"], ["voleibolmagallanes@gmail.com"], PDF, ""),
]

NOTAS = [
    "Fuentes, consultadas el 9 de diciembre de 2026:",
    "Listado FEVOCHI 2021: https://www.fevochi.cl/asociaciones/ (PDF \"Listado de asociaciones FEVOCHI 2021\").",
    "Página web FEVOCHI: https://www.fevochi.cl/asociaciones-2/ (actualiza seis asociaciones y agrega La Serena).",
    "Los contactos del listado de 2021 pueden haber cambiado. Wikipedia indica 18 asociaciones afiliadas, por lo que no todas "
    "las de esta lista seguirían vigentes: conviene pedir a la Federación el listado actualizado.",
]

AZUL = "121845"
FUENTE = "Arial"


def telefono(n):
    """930781524 -> +56 9 3078 1524"""
    return f"+56 {n[0]} {n[1:5]} {n[5:]}" if len(n) == 9 else n


def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "ASOCIACIONES"
    ws.sheet_view.showGridLines = False

    cols = [("N°", 5), ("Asociación", 24), ("Región", 18), ("Nombre registrado en FEVOCHI", 38), ("Contacto", 28),
            ("Teléfono", 17), ("Teléfono 2", 17), ("Correo", 38), ("Correo 2", 34), ("Fuente", 20), ("Observaciones", 50)]
    ultima = len(cols)

    ws["A1"] = "Asociaciones de vóleibol de Chile"
    ws["A1"].font = Font(name=FUENTE, size=16, bold=True, color=AZUL)
    ws["A2"] = (f"{len(ASOCIACIONES)} asociaciones del listado oficial de la Federación de Vóleibol de Chile, "
                "con los contactos actualizados de su página web.")
    ws["A2"].font = Font(name=FUENTE, size=10, italic=True, color="5A6080")

    fila = 4
    borde = Border(bottom=Side(style="thin", color="D5DAE8"))
    for c, (titulo, ancho) in enumerate(cols, 1):
        celda = ws.cell(fila, c, titulo)
        celda.font = Font(name=FUENTE, size=10, bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor=AZUL)
        celda.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[celda.column_letter].width = ancho
    ws.row_dimensions[fila].height = 22

    for i, (lugar, region, nombre, contacto, fonos, correos, fuente, obs) in enumerate(ASOCIACIONES, 1):
        r = fila + i
        fonos = [telefono(f) for f in fonos] + [""] * (2 - len(fonos))
        correos = correos + [""] * (2 - len(correos))
        valores = [i, lugar, region, nombre, contacto, fonos[0], fonos[1], correos[0], correos[1], fuente, obs]
        for c, v in enumerate(valores, 1):
            celda = ws.cell(r, c, v if v != "" else None)
            celda.font = Font(name=FUENTE, size=10, bold=(c == 2))
            celda.alignment = Alignment(vertical="top", wrap_text=(c in (4, 11)), horizontal="center" if c == 1 else None)
            celda.border = borde
            if r % 2 == 0:
                celda.fill = PatternFill("solid", fgColor="F4F6FB")

    fin = fila + len(ASOCIACIONES)
    ws.auto_filter.ref = f"A{fila}:{ws.cell(fin, ultima).coordinate}"
    ws.freeze_panes = ws.cell(fila + 1, 3)

    r = fin + 2
    for k, nota in enumerate(NOTAS):
        celda = ws.cell(r + k, 1, nota)
        celda.font = Font(name=FUENTE, size=9, bold=(k == 0), color="5A6080")

    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)
    ws.print_title_rows = f"{fila}:{fila}"
    ws.print_area = f"A1:{ws.cell(r + len(NOTAS) - 1, ultima).coordinate}"

    wb.save(SALIDA)
    print(SALIDA, len(ASOCIACIONES), "asociaciones")


if __name__ == "__main__":
    main()
