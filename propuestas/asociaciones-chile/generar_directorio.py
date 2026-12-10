"""Directorio de asociaciones deportivas de Chile, en Excel y PDF.

    python3 propuestas/asociaciones-chile/generar_directorio.py

Reúne, por deporte, las asociaciones (y los clubes, donde la federación publica clubes en vez de asociaciones)
con los contactos que cada federación publica en su sitio oficial, consultados el 10 de diciembre de 2026.
Los datos extensos están en datos/*.json (fútbol local, natación, tiro con arco); básquetbol y vóleibol
se toman de sus propios generadores. Crea Directorio_Asociaciones_Deportivas_Chile.xlsx, directorio.html
y Directorio_Asociaciones_Deportivas_Chile.pdf.
"""
import html
import importlib.util
import json
import re
import subprocess
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.page import PageMargins

DIR = Path(__file__).resolve().parent
PROP = DIR.parent
DATOS = DIR / "datos"
XLSX = DIR / "Directorio_Asociaciones_Deportivas_Chile.xlsx"
HTML = DIR / "directorio.html"
PDF = DIR / "Directorio_Asociaciones_Deportivas_Chile.pdf"
FECHA = "10 de diciembre de 2026"

REGIONES = ["Arica y Parinacota", "Tarapacá", "Antofagasta", "Atacama", "Coquimbo", "Valparaíso", "Metropolitana",
            "O'Higgins", "Maule", "Ñuble", "Biobío", "La Araucanía", "Los Ríos", "Los Lagos", "Aysén", "Magallanes"]


def _clave(s):
    s = s.lower()
    for a, b in zip("áéíóúñ´`", "aeioun''"):
        s = s.replace(a, b)
    return re.sub(r"^regi[oó]n\s+(de\s+|del\s+)?", "", re.sub(r"\s+", " ", s)).strip()


_ALIAS = {_clave(r): r for r in REGIONES}
_ALIAS.update({"bio - bio": "Biobío", "bio bio": "Biobío", "araucania": "La Araucanía", "la araucania": "La Araucanía",
               "o'higgins": "O'Higgins", "ohiggins": "O'Higgins", "los rios": "Los Ríos", "aysen": "Aysén",
               "arica": "Arica y Parinacota", "metropolitana": "Metropolitana"})


def region(s):
    return _ALIAS.get(_clave(s or ""), s or "")


def orden_region(r):
    return REGIONES.index(r) if r in REGIONES else len(REGIONES)


MIN = {"de", "del", "la", "las", "los", "y", "el", "en"}


def titulo(s):
    """Pasa a mayúscula inicial un texto escrito todo en mayúsculas (o en mezcla irregular)."""
    s = re.sub(r"\s+", " ", s or "").strip()
    if not s:
        return ""
    pal = []
    for i, w in enumerate(s.lower().split(" ")):
        pal.append(w if (i and w in MIN) else w[:1].upper() + w[1:])
    s = " ".join(pal)
    return re.sub(r"\b(Anfa|Arfa|Affir|Lsk|Mass|Usach|Oassi|Ii|Iii)\b", lambda m: m.group(1).upper(), s)


def telefono(s):
    """Normaliza a +56 9 XXXX XXXX o +56 2 XXXX XXXX; si no se puede, deja el número como fue publicado."""
    s = str(s or "").strip()
    if not s:
        return ""
    partes = re.split(r"\s*/\s*", s)
    if len(partes) == 1 and "-" in s and all(len(re.sub(r"\D", "", p)) >= 8 for p in s.split("-")):
        partes = s.split("-")
    out = []
    for p in partes:
        d = re.sub(r"\D", "", p)
        if len(d) == 11 and d.startswith("56"):
            d = d[2:]
        if len(d) == 9 and d[0] in "923456789":
            out.append(f"+56 {d[0]} {d[1:5]} {d[5:]}")
        elif d:
            out.append(p.strip())
    return " / ".join(out)


def cargar(modulo, archivo):
    spec = importlib.util.spec_from_file_location(modulo, archivo)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def fila(region_, organizacion, tipo="Asociación", ciudad="", contacto="", correo="", tel="", web="", obs="", fuente=""):
    return dict(region=region(region_), organizacion=organizacion, tipo=tipo, ciudad=ciudad, contacto=contacto,
                correo=(correo or "").lower().strip(), telefono=telefono(tel), web=web, obs=obs, fuente=fuente)


# ================================================================ federaciones

FEDERACIONES = [
    # deporte, federación, presidente, dirección, teléfono, correos, web, asociaciones publicadas
    ("Fútbol", "Federación de Fútbol de Chile (ANFP)", "Pablo Milad A.", "Av. Quilín 5635, Peñalolén", "228101815",
     "ffch@anfpchile.cl", "anfp.cl", "No publica asociaciones; el fútbol amateur lo organiza ANFA."),
    ("Fútbol amateur", "Asociación Nacional de Fútbol Amateur (ANFA)", "Justo Álvarez Gil", "Sazié 2351, Santiago",
     "228334356", "anfainformaciones@anfa.cl", "anfa.cl", "15 asociaciones regionales y sus asociaciones locales."),
    ("Futsal", "Federación de Fútbol de Chile (ANFP), Liga de Futsal", "Pablo Milad A.", "Av. Quilín 5635, Peñalolén",
     "228101815", "ffch@anfpchile.cl", "anfp.cl", "No publica asociaciones de futsal."),
    ("Básquetbol", "Federación de Básquetbol de Chile (FEBACHILE)", "Karin Heerwagen Bustos",
     "Av. Ramón Cruz 1176, of. 405, Ñuñoa", "937832484", "febachile@gmail.com / k.heerwagen@febachile.cl", "febachile.cl",
     "Publica sus asociaciones con presidencia y correo."),
    ("Vóleibol", "Federación de Vóleibol de Chile (FEVOCHI)", "Jorge Pino M.", "Av. Ramón Cruz 1176, of. 404, Ñuñoa",
     "233099453 / 988390703", "presidencia@fevochi.cl / gerente@fevochi.cl / info@fevochi.cl", "fevochi.cl",
     "Publica sus asociaciones con contacto."),
    ("Natación", "Federación Chilena de Deportes Acuáticos (FECHIDA)", "Claudia Molkenbuhr S.",
     "Ramón Cruz 1176, of. 208, Ñuñoa", "233146521", "presidencia@fechida.cl / administracion@fechida.cl / info@fechida.cl",
     "fechida.cl", "Publica su libro de socios (asociaciones) con presidencia, correo y teléfono."),
    ("Rugby", "Federación Deportiva Nacional de Rugby (Chile Rugby)", "Cristián Rudloff G.",
     "Av. Fernando Castillo Velasco 11095, La Reina", "993596276", "institucional@chilerugby.org", "chile.rugby",
     "Muestra sus asociaciones solo como logos, sin contactos."),
    ("Atletismo", "Federación Atlética de Chile (FEDACHI)", "Luis Figueroa Loncón", "Santo Toribio 660, Ñuñoa",
     "226350334", "fedachi@fedachi.cl", "fedachi.cl", "No publica asociaciones. Se incluye la asociación metropolitana."),
    ("Handball", "Federación Chilena de Balonmano", "Elizardo Vera F.", "Av. Ramón Cruz 1176, of. 505, Ñuñoa",
     "233060246", "presidente@balonmanochile.cl / manuel.alarcon@balonmanochile.cl / asistec@balonmanochile.cl",
     "balonmanochile.cl", "Su sitio web no está operativo; no hay listado publicado."),
    ("Bochas", "Federación Chilena de Bochas (FECHIBO)", "Pablo Muñoz Palma", "Ureta Cox 1047, San Miguel", "225551959",
     "fechibo@gmail.com", "fechibo.cl", "Publica sus afiliados (asociaciones y clubes) sin contactos."),
    ("Tiro con arco", "Federación Chilena de Tiro con Arco (FECHTA)", "César Otárola B.",
     "Av. Ramón Cruz 1176, of. 305, Ñuñoa", "233146938",
     "gerencia@fechta.cl / administracion@fechta.cl / registro@fechta.cl", "fechta.org",
     "Publica sus clubes con presidencia y correo."),
    ("Pádel", "Federación de Pádel de Chile (FEPACHI)", "Fabián Parolin", "", "",
     "secretaria@fepachi.cl / inscripciones@fepachi.cl", "fepachi.cl",
     "No publica asociaciones ni clubes afiliados."),
]

# ================================================================ fútbol

ANFA_WEB = "Sitio de ANFA (anfa.cl/asociaciones)"
FUTBOL_REGIONAL = [
    # región, sede, presidente, web, observación
    ("Arica y Parinacota", "Arica", "Óscar Cornejo Maldonado", "", ""),
    ("Tarapacá", "Iquique", "Elías Zúñiga Rojas", "www.arfa-tarapaca.es.tl", ""),
    ("Antofagasta", "Antofagasta", "Isnaldo Campusano Bugueño", "", ""),
    ("Atacama", "Vallenar", "José Simon Torres", "", ""),
    ("Coquimbo", "La Serena", "Ricardo Vélez Aguilar", "", ""),
    ("Valparaíso", "Valparaíso", "Cristian Ibaceta Escudero", "",
     "ANFA enlaza a arfaquinta.cl, pero ese sitio ya no es de la asociación."),
    ("Metropolitana", "Santiago", "Luis Oliva Vargas", "www.arfarm.cl", ""),
    ("O'Higgins", "Rancagua", "Patricio Puentes González", "www.arfasexta.cl", ""),
    ("Maule", "Talca", "Iván Muñoz González", "www.anfadelmaule.cl", ""),
    ("Biobío", "Concepción", "Juan Jiménez Fuentes", "www.anfaregionbiobio.cl", "Incluye la provincia de Ñuble."),
    ("La Araucanía", "Temuco", "Julio Pincheira Bustos", "www.anfanovenaregion.cl", ""),
    ("Los Ríos", "Valdivia", "Jorge Pantoja Vera", "", ""),
    ("Los Lagos", "Osorno", "Sergio Pérez Catalán", "", ""),
    ("Aysén", "Coyhaique", "Patricio Saldías Lorca", "", ""),
    ("Magallanes", "Punta Arenas", "Osvaldo Oyarzo Villarroel", "", ""),
]

FUENTE_LOCAL = {"anfa.cl": "anfa.cl", "arfasexta.cl": "arfasexta.cl", "anfadelmaule.cl": "anfadelmaule.cl",
                "anfanovenaregion.cl": "anfanovenaregion.cl"}


def futbol():
    reg = [fila(r, f"Asociación Regional de Fútbol Amateur {r}", "Asociación regional", sede, p, "", "", w, o, "anfa.cl")
           for r, sede, p, w, o in FUTBOL_REGIONAL]
    loc = []
    for a in json.loads((DATOS / "futbol_locales.json").read_text(encoding="utf-8")):
        dire = a["direccion"]
        if dire and dire.upper() == dire:
            dire = titulo(dire)
        obs = []
        if a["clubes"]:
            obs.append(f"{a['clubes']} clubes")
        if dire:
            obs.append(dire)
        loc.append(fila(a["region"], a["nombre"], "Asociación local", a["ciudad"], a["presidente"], a["correo"],
                        a["telefono"], "", "; ".join(obs), FUENTE_LOCAL[a["fuente"]]))
    return reg, loc


# ================================================================ básquetbol y vóleibol (de sus generadores)

def basquetbol():
    m = cargar("basq", PROP / "asociaciones-basquetbol" / "generar_listado.py")
    return [fila(r, n, "Asociación", "", p, c, "", red, o, "febachile.cl") for n, r, p, c, red, o in m.ASOCIACIONES]


def voleibol():
    m = cargar("vole", PROP / "fevochi-2027" / "generar_listado_asociaciones.py")
    out = []
    for lugar, r, nombre, contacto, tels, correos, fuente, obs in m.ASOCIACIONES:
        out.append(fila(r, nombre or f"Asociación de {lugar}", "Asociación", lugar, contacto, " / ".join(correos),
                        " / ".join(tels), "", obs, "fevochi.cl"))
    return out


# ================================================================ natación

def natacion():
    out = []
    for a in json.loads((DATOS / "natacion.json").read_text(encoding="utf-8")):
        nombre = titulo(a["nombre"].replace("`", "'"))
        nombre = re.sub(r"\bAsociacion\b", "Asociación", nombre)
        nombre = nombre.replace("Natacion", "Natación").replace("Acuaticos", "Acuáticos").replace("Acuatica", "Acuática")
        out.append(fila(a["region"], nombre, "Asociación", a["comuna"], a["presidente"], a["correo"], a["telefono"], "",
                        a["direccion"], "fechida.cl (libro de socios, junio 2026)"))
    return out


# ================================================================ rugby

RUGBY_OBS = "Chile Rugby no publica contacto por asociación; escribir a institucional@chilerugby.org."
RUGBY = [
    ("", "Association of British Schools Chile (ABSCH)", ""),
    ("Valparaíso", "Asociación Regional de Rugby Valparaíso (ARRV)", "Valparaíso"),
    ("", "ARUSA", ""),
    ("Coquimbo", "Rugby La Serena (ARUSE)", "La Serena"),
    ("Maule", "Asociación de Rugby del Maule", ""),
    ("Biobío", "Asociación de Rugby de Concepción (ARUCO)", "Concepción"),
    ("La Araucanía", "Asociación Rugby Araucanía (ARUA)", ""),
    ("", "ARUS", ""),
    ("", "ARUMA", ""),
]


def rugby():
    out = []
    for r, n, c in RUGBY:
        nota = ""
        if n.startswith("Association"):
            nota = "Agrupa colegios británicos."
        if n in ("ARUSA", "ARUS", "ARUMA"):
            nota = "Nombre completo no publicado (solo la sigla en su logo)."
        f = fila(r, n, "Asociación", c, "", "", "", "", (nota + " " + RUGBY_OBS).strip(), "chile.rugby/donde-jugar")
        f["nota"] = nota
        out.append(f)
    return out


# ================================================================ atletismo (asociación metropolitana y sus clubes)

AARM = "Asociación Atlética Regional Metropolitana (AARM)"
ATLETISMO_CLUBES = [
    # nombre, comuna, presidente, correo, teléfono, web
    ("Club Atlético Caleu", "Til Til", "Álvaro González L.", "ag1.abogados@gmail.com", "+56979779785", "www.atleticocaleu.cl"),
    ("Club Atlético Francés", "Santiago", "Paola Olivari Muñoz", "olivari.paola@gmail.com", "+56997695450", ""),
    ("Club Atlético Melipilla", "Melipilla", "Maricela del Carmen Acevedo Gálvez", "catleticomelipilla@gmail.com", "", ""),
    ("Club Atlético Puente Alto", "Puente Alto", "Elson Bustamante Saavedra", "atletismopuentealto@gmail.com", "", ""),
    ("Club Atlético Santiago", "Recoleta", "Mario Correa Bascuñán", "atleticosantiago@hotmail.com", "227321393",
     "www.atleticosantiago.cl"),
    ("Club Atlético USACH", "Estación Central", "Fernando Vergara Inostroza", "clubatleticousach@hotmail.com",
     "+56985788009", ""),
    ("Club Deportivo Atlético Estudiantes", "Recoleta", "Andrés Rozas Riquelme", "andresr1970u@gmail.com", "", ""),
    ("Club Deportivo Atlético OASSI", "Recoleta", "Luis Nahuelcoy Muñoz", "atletismo.oassi@gmail.com", "992264559", ""),
    ("Club Deportivo Nicolás Carvajal", "Talagante", "Paz Cifuentes", "atleticoncarvajaltalagante@gmail.com", "", ""),
    ("Club Deportivo Portuario", "Macul", "", "portuarioclubdeportivo@gmail.com", "", ""),
    ("Club Deportivo Social y Cultural Harambee", "", "Patricio René Ñanco Millallanco", "", "", ""),
    ("Club Deportivo Universidad Católica", "Las Condes", "Naoshi Matsumoto", "nmc@matyco.cl", "74307166",
     "www.lacatolica.cl"),
    ("Club Social y Deportivo Atlético La Pintana", "La Pintana", "Juan Enrique Ibarra Bustos", "juan.ibarra@buildworld.cl",
     "", "www.atleticolapintana.com"),
    ("Carabineros de Chile", "", "", "", "", ""),
    ("Club Atlético Independencia Fénix", "Independencia", "", "", "", ""),
    ("Ejército de Chile", "", "", "", "", ""),
    ("Escuela Militar", "", "", "", "", ""),
    ("San Ignacio", "", "", "", "", ""),
    ("Universidad de Chile", "", "", "", "", ""),
]


def atletismo():
    out = [fila("Metropolitana", AARM, "Asociación", "Santiago", "", "contacto@aarm.cl", "", "www.aarm.cl",
                "En 2026 FEDACHI informó su suspensión como socia, decisión que la AARM disputa.", "aarm.cl")]
    for n, c, p, m, t, w in ATLETISMO_CLUBES:
        obs = "Club de la AARM" + ("" if (p or m) else "; su ficha no publica contactos")
        out.append(fila("Metropolitana", n, "Club", c, p, m, t, w, obs + ".", "aarm.cl/web/clubes"))
    return out


# ================================================================ bochas

BOCHAS = [
    ("Asociación", "Asociación de Bochas de Arica", "Arica", "Arica y Parinacota"),
    ("Asociación", "Asociación de Bochas de La Serena", "La Serena", "Coquimbo"),
    ("Asociación", "Asociación de Bochas Viña del Mar", "Viña del Mar", "Valparaíso"),
    ("Asociación", "Asociación de Bochas de Marga Marga", "", "Valparaíso"),
    ("Asociación", "Asociación de Bochas de Villa Alemana", "Villa Alemana", "Valparaíso"),
    ("Asociación", "Asociación de Bochas de Curicó", "Curicó", "Maule"),
    ("Club", "Casa Degli Italiani de Arica", "Arica", "Arica y Parinacota"),
    ("Club", "Club Sportiva Italiana de Iquique", "Iquique", "Tarapacá"),
    ("Club", "Club Trentino de La Serena", "La Serena", "Coquimbo"),
    ("Club", "Casa Italia de Viña del Mar", "Viña del Mar", "Valparaíso"),
    ("Club", "Bochas Sporting Bochas de Viña del Mar", "Viña del Mar", "Valparaíso"),
    ("Club", "Club Italo Chileno de Limache", "Limache", "Valparaíso"),
    ("Club", "Circolo Italiano de Villa Alemana", "Villa Alemana", "Valparaíso"),
    ("Club", "Casa Degli Italiani de Quillota", "Quillota", "Valparaíso"),
    ("Club", "Club Villa Italia de San Felipe", "San Felipe", "Valparaíso"),
    ("Club", "Club Deportivo Unión Marga Marga", "", "Valparaíso"),
    ("Club", "Humanitaria de Santiago", "Santiago", "Metropolitana"),
    ("Club", "Stadio Italiano de Santiago", "Santiago", "Metropolitana"),
    ("Club", "Club Metro de Santiago", "Santiago", "Metropolitana"),
    ("Club", "Club Lo Vial de Santiago", "Santiago", "Metropolitana"),
    ("Club", "Club Dep. Centro Argentino de Paine de Bochas de Curicó", "Curicó", "Maule"),
    ("Club", "Club Fetram de Curicó", "Curicó", "Maule"),
    ("Club", "Club Atlético Comercio de Talca", "Talca", "Maule"),
    ("Club", "Club Unión de Constitución", "Constitución", "Maule"),
    ("Club", "Centro Italiano de Talcahuano", "Talcahuano", "Biobío"),
    ("Club", "Stadio Italiano de Concepción", "Concepción", "Biobío"),
    ("Club", "Club Bochas Capitán Pastene", "Capitán Pastene", "La Araucanía"),
]


def bochas():
    obs = "La Federación no publica contactos por afiliado; escribir a fechibo@gmail.com."
    return [fila(r, n, t, c, "", "", "", "", obs, "fechibo.cl/afiliados") for t, n, c, r in BOCHAS]


# ================================================================ tiro con arco

def tiro_con_arco():
    out = []
    for c in json.loads((DATOS / "tiro_con_arco.json").read_text(encoding="utf-8")):
        out.append(fila(c["region"], titulo(c["nombre"]), "Club", c["comuna"], titulo(c["presidente"]), c["correo"],
                        "", "", "", "fechta.org/clubes"))
    return out


# ================================================================ armado

def secciones():
    reg, loc = futbol()
    s = [
        ("Fútbol amateur: asociaciones regionales", "FUTBOL REGIONAL", reg,
         "Las 15 asociaciones regionales de ANFA, con su presidente según el sitio de ANFA."),
        ("Fútbol amateur: asociaciones locales", "FUTBOL LOCAL", loc,
         "Asociaciones locales de ANFA. En O'Higgins, Maule y La Araucanía se suman presidente y contacto "
         "publicados por sus asociaciones regionales."),
        ("Básquetbol", "BASQUETBOL", basquetbol(), "Asociaciones afiliadas a FEBACHILE."),
        ("Vóleibol", "VOLEIBOL", voleibol(), "Asociaciones afiliadas a FEVOCHI."),
        ("Natación", "NATACION", natacion(), "Asociaciones socias de FECHIDA (libro de socios de junio de 2026)."),
        ("Rugby", "RUGBY", rugby(), "Asociaciones que Chile Rugby muestra en su página Dónde jugar. No publica contacto "
         "por asociación: escribir a institucional@chilerugby.org."),
        ("Atletismo", "ATLETISMO", atletismo(),
         "FEDACHI no publica sus asociaciones; se incluye la asociación metropolitana y sus clubes."),
        ("Bochas", "BOCHAS", bochas(), "Asociaciones y clubes afiliados a la Federación Chilena de Bochas. No publica "
         "contactos por afiliado: escribir a fechibo@gmail.com."),
        ("Tiro con arco", "TIRO CON ARCO", tiro_con_arco(), "Clubes afiliados a FECHTA (la federación agrupa clubes)."),
    ]
    for _, _, filas, _ in s:
        filas.sort(key=lambda f: (orden_region(f["region"]), f["tipo"] != "Asociación regional",
                                  f["tipo"] == "Club", f["organizacion"].lower()))
    return s


DEPORTE = {"FUTBOL REGIONAL": "Fútbol", "FUTBOL LOCAL": "Fútbol", "BASQUETBOL": "Básquetbol", "VOLEIBOL": "Vóleibol",
           "NATACION": "Natación", "RUGBY": "Rugby", "ATLETISMO": "Atletismo", "BOCHAS": "Bochas",
           "TIRO CON ARCO": "Tiro con arco"}

NOTAS = [
    f"Datos consultados el {FECHA} en los sitios oficiales de cada federación y del Comité Olímpico de Chile "
    "(coch.cl/federaciones-coch).",
    "Futsal, handball y pádel no publican asociaciones ni clubes con contacto: se incluye solo el contacto de su federación.",
    "El sitio nacional de ANFA no se actualiza desde 2017; sus presidentes regionales pueden haber cambiado.",
    "Teléfonos llevados al formato +56 cuando el número publicado lo permite; los demás quedan como fueron publicados.",
]

AZUL = "141E3C"
ARIAL = "Arial"
COLS_X = [("N°", 5), ("Región", 18), ("Organización", 46), ("Tipo", 16), ("Ciudad o comuna", 18),
          ("Presidente o contacto", 30), ("Correo", 40), ("Teléfono", 22), ("Web o red social", 30),
          ("Observaciones", 48), ("Fuente", 22)]


def hoja(wb, nombre, titulo_, sub, cab, filas, anchos):
    ws = wb.create_sheet(nombre)
    ws.sheet_view.showGridLines = False
    ws["A1"] = titulo_
    ws["A1"].font = Font(name=ARIAL, size=16, bold=True, color=AZUL)
    ws["A2"] = sub
    ws["A2"].font = Font(name=ARIAL, size=10, italic=True, color="5A6080")
    f0 = 4
    for c, (t, w) in enumerate(zip(cab, anchos), 1):
        x = ws.cell(f0, c, t)
        x.font = Font(name=ARIAL, size=10, bold=True, color="FFFFFF")
        x.fill = PatternFill("solid", fgColor=AZUL)
        x.alignment = Alignment(vertical="center")
        ws.column_dimensions[x.column_letter].width = w
    ws.row_dimensions[f0].height = 22
    borde = Border(bottom=Side(style="thin", color="D5DAE8"))
    for i, vals in enumerate(filas, 1):
        r = f0 + i
        for c, v in enumerate(vals, 1):
            x = ws.cell(r, c, v if v not in ("", None) else None)
            x.font = Font(name=ARIAL, size=10)
            x.alignment = Alignment(vertical="top", wrap_text=False)
            x.border = borde
            if r % 2 == 0:
                x.fill = PatternFill("solid", fgColor="F4F6FB")
    fin = f0 + len(filas)
    ws.auto_filter.ref = f"A{f0}:{ws.cell(max(fin, f0), len(cab)).coordinate}"
    ws.freeze_panes = ws.cell(f0 + 1, 3)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)
    ws.print_title_rows = f"{f0}:{f0}"
    return ws, fin


def valores(f, i, deporte=None):
    v = [i, f["region"], f["organizacion"], f["tipo"], f["ciudad"], f["contacto"], f["correo"], f["telefono"], f["web"],
         f["obs"], f["fuente"]]
    return v if deporte is None else [i, deporte] + v[1:]


def excel(secs):
    wb = Workbook()
    wb.remove(wb.active)
    # resumen
    res = []
    for k, (dep, fed, pres, dirc, tel, mails, web, nota) in enumerate(FEDERACIONES, 1):
        hojas = [s for s in secs if DEPORTE[s[1]] == dep or (dep == "Fútbol amateur" and DEPORTE[s[1]] == "Fútbol")]
        n = sum(len(s[2]) for s in hojas)
        con_correo = sum(1 for s in hojas for f in s[2] if f["correo"])
        res.append([k, dep, fed, n or None, con_correo or None, nota])
    ws, fin = hoja(wb, "RESUMEN", "Directorio de asociaciones deportivas de Chile",
                   f"Asociaciones y clubes por deporte, con los contactos que publica cada federación ({FECHA}).",
                   ["N°", "Deporte", "Federación", "Organizaciones listadas", "Con correo", "Qué publica la federación"],
                   res, [5, 16, 50, 14, 12, 70])
    for k, n in enumerate(NOTAS):
        ws.cell(fin + 2 + k, 1, n).font = Font(name=ARIAL, size=9, color="5A6080")
    # federaciones
    fed = [[k, d, f, p, a, telefono(t), m, w, n] for k, (d, f, p, a, t, m, w, n) in enumerate(FEDERACIONES, 1)]
    hoja(wb, "FEDERACIONES", "Federaciones nacionales", "Contacto oficial de cada federación (coch.cl y sitio propio).",
         ["N°", "Deporte", "Federación", "Presidente", "Dirección", "Teléfono", "Correo", "Web", "Asociaciones publicadas"],
         fed, [5, 14, 48, 24, 38, 26, 60, 26, 60])
    # todas juntas
    todas, i = [], 0
    for _, clave, filas, _ in secs:
        for f in filas:
            i += 1
            todas.append(valores(f, i, DEPORTE[clave]))
    cab = [c for c, _ in COLS_X]
    anchos = [w for _, w in COLS_X]
    hoja(wb, "TODAS", "Todas las organizaciones", "Filtra por deporte, región o tipo.",
         [cab[0], "Deporte"] + cab[1:], todas, [anchos[0], 14] + anchos[1:])
    # una hoja por sección
    for tit, clave, filas, intro in secs:
        hoja(wb, clave, tit, intro, cab, [valores(f, i) for i, f in enumerate(filas, 1)], anchos)
    wb.save(XLSX)


# ---------------------------------------------------------------- PDF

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
h1 { font-family: "Playfair"; font-weight: 700; font-size: 19pt; color: var(--navy); margin-top: 8px; }
h1 span { font-size: 10.5pt; color: var(--gris); }
.intro { font-size: 8pt; color: var(--gris); margin-top: 2px; }
table { width: 100%; border-collapse: collapse; margin-top: 8px; table-layout: fixed; }
th { background: var(--navy); color: var(--marfil); font-size: 6pt; letter-spacing: 1.1px; font-weight: 600; text-align: left; padding: 5px 4px; }
td { font-size: 6.9pt; padding: 3.2px 4px; border-bottom: 0.6pt solid var(--linea); vertical-align: top; line-height: 1.3;
     white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
td.w { white-space: normal; overflow-wrap: anywhere; }
tr:nth-child(even) td { background: #FAF8F1; }
td.n { color: var(--oro); font-weight: 600; text-align: center; }
td b { font-weight: 600; color: var(--navy); }
td.g { color: var(--gris); font-size: 6.4pt; }
.notas { margin-top: 8px; font-size: 6.8pt; color: var(--gris); line-height: 1.55; }
.notas b { color: var(--texto); font-weight: 600; }
.pie { position: absolute; left: 18mm; right: 18mm; bottom: 10mm; display: flex; align-items: center; justify-content: space-between;
       border-top: 0.6pt solid var(--linea); padding-top: 5px; font-size: 5.6pt; letter-spacing: 1.6px; color: var(--gris); }
.pie img { height: 9px; }
.pie .num { font-family: "Playfair"; font-size: 8.5pt; letter-spacing: 0; color: var(--navy); }
.cifras { display: flex; gap: 10px; margin-top: 14px; }
.cifra { flex: 1; border: 0.6pt solid var(--linea); padding: 9px 10px; }
.cifra b { display: block; font-family: "Playfair"; font-size: 20pt; color: var(--navy); line-height: 1; }
.cifra span { font-size: 6.6pt; color: var(--gris); letter-spacing: 1px; }
"""


def e(t):
    return html.escape(str(t if t is not None else ""))


def pagina(n, titulo_, cuerpo):
    return ("<section class='page'><div class='cab'><b>DIRECTORIO DE ASOCIACIONES DEPORTIVAS DE CHILE</b>"
            f"<span>{e(titulo_.upper())}</span></div>{cuerpo}"
            "<div class='pie'><span>UN CLUB, UNA FAMILIA.</span>"
            f"<img src='../_recursos/playmaker_logo_horizontal_navy.png' alt='Playmaker'><span class='num'>{n:02d}</span></div></section>")


def tabla(cols, filas):
    cg = "".join(f"<col style='width:{w}mm'>" for _, w, _, _ in cols)
    th = "".join(f"<th>{e(t)}</th>" for t, _, _, _ in cols)
    tr = ""
    for f in filas:
        tds = ""
        for _, _, k, cls in cols:
            v = e(f.get(k, ""))
            if "b" in cls.split():
                v = f"<b>{v}</b>"
            clases = " ".join(c for c in cls.split() if c != "b")
            tds += f"<td class='{clases}'>{v}</td>" if clases else f"<td>{v}</td>"
        tr += f"<tr>{tds}</tr>"
    return f"<table><colgroup>{cg}</colgroup><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"


# columnas del PDF por sección (ancho útil 261 mm). Clases: b negrita, w se ajusta en varias líneas, g gris.
C_STD = [("N°", 7, "i", "n"), ("REGIÓN", 24, "region", "w"), ("ORGANIZACIÓN", 60, "organizacion", "b w"),
         ("CIUDAD", 22, "ciudad", "w"), ("PRESIDENTE O CONTACTO", 38, "contacto", "w"), ("CORREO", 52, "correo", "w"),
         ("TELÉFONO", 30, "telefono", "w"), ("WEB O RED SOCIAL", 28, "web", "g")]
C_LOCAL = [("N°", 7, "i", "n"), ("REGIÓN", 27, "region", "w"), ("ASOCIACIÓN LOCAL", 46, "organizacion", "b w"),
           ("CIUDAD", 26, "ciudad", "w"), ("PRESIDENTE", 42, "contacto", "w"), ("TELÉFONO", 38, "telefono", "w"),
           ("CORREO", 44, "correo", "w"), ("DETALLE", 31, "obs", "g")]
C_NOTA = [("N°", 7, "i", "n"), ("REGIÓN", 28, "region", "w"), ("ORGANIZACIÓN", 92, "organizacion", "b w"),
          ("TIPO", 22, "tipo", ""), ("CIUDAD", 32, "ciudad", "w"), ("OBSERVACIÓN", 80, "nota", "g w")]
C_REG = [("N°", 7, "i", "n"), ("REGIÓN", 28, "region", "w"), ("ASOCIACIÓN REGIONAL", 92, "organizacion", "b w"),
         ("SEDE", 24, "ciudad", "w"), ("PRESIDENTE", 46, "contacto", "w"), ("WEB", 64, "web", "g w")]
C_FED = [("DEPORTE", 21, "dep", "b w"), ("FEDERACIÓN", 64, "fed", "w"), ("PRESIDENTE", 33, "pres", "w"),
         ("TELÉFONO", 34, "tel", "w"), ("CORREO", 76, "mail", "w"), ("WEB", 33, "web", "g w")]
C_BASQ = [("N°", 7, "i", "n"), ("REGIÓN", 26, "region", "w"), ("ORGANIZACIÓN", 70, "organizacion", "b w"),
          ("PRESIDENTE", 44, "contacto", "w"), ("CORREO", 62, "correo", "w"), ("RED SOCIAL", 52, "web", "g")]
COLS_PDF = {"FUTBOL REGIONAL": C_REG, "FUTBOL LOCAL": C_LOCAL, "RUGBY": C_NOTA, "BOCHAS": C_NOTA, "BASQUETBOL": C_BASQ}
ANCHO_UTIL = 261
ALTO_TABLA = 140  # mm disponibles para filas bajo el encabezado de la tabla


def columnas(cols, filas):
    """Quita las columnas sin datos en la sección y reparte su ancho entre las demás (el N° queda fijo)."""
    cols = [c for c in cols if c[2] == "i" or any(f.get(c[2]) for f in filas)]
    fijo = sum(w for _, w, k, _ in cols if k == "i")
    resto = sum(w for _, w, k, _ in cols if k != "i")
    esc = (ANCHO_UTIL - fijo) / resto
    return [(t, w if k == "i" else round(w * esc, 1), k, c) for t, w, k, c in cols]


def alto_fila(f, cols):
    """Alto estimado de una fila en mm, según cuántas líneas ocupa la celda más larga."""
    lineas = 1
    for _, w, k, cls in cols:
        if "w" not in cls.split():
            continue
        txt = str(f.get(k, "") or "")
        ch = 1.42 if "b" in cls.split() else (1.2 if "g" in cls.split() else 1.3)
        util = w - 3
        n, linea = 1, 0.0
        for pal in txt.split(" "):
            largo = len(pal) * ch
            if linea and linea + ch + largo > util:
                n += 1
                linea = 0.0
            linea += (ch if linea else 0) + largo
            while linea > util:
                n += 1
                linea -= util
        lineas = max(lineas, n)
    return 1.9 + 3.2 * lineas


def repartir(filas, cols):
    """Divide las filas en páginas de alto similar, sin pasar el alto disponible."""
    altos = [alto_fila(f, cols) for f in filas]

    def cortar(tope):
        out, act, h = [], [], 0.0
        for f, a in zip(filas, altos):
            if act and h + a > tope:
                out.append(act)
                act, h = [], 0.0
            act.append(f)
            h += a
        return out + ([act] if act else [])

    partes = len(cortar(ALTO_TABLA))
    tope = sum(altos) / partes
    while True:
        trozos = cortar(tope)
        if len(trozos) <= partes:
            return trozos
        tope += 1


def pdf(secs):
    paginas = []
    n = 1
    total = sum(len(s[2]) for s in secs)
    correos = sum(1 for s in secs for f in s[2] if f["correo"])
    # portada y resumen
    cifras = "".join(f"<div class='cifra'><b>{v}</b><span>{t}</span></div>" for v, t in [
        (len(FEDERACIONES), "FEDERACIONES"), (total, "ASOCIACIONES Y CLUBES"), (correos, "CON CORREO"),
        (len(REGIONES), "REGIONES")])
    resumen = []
    for dep, fed, _, _, _, _, _, nota in FEDERACIONES:
        hojas = [s for s in secs if DEPORTE[s[1]] == dep or (dep == "Fútbol amateur" and DEPORTE[s[1]] == "Fútbol")]
        resumen.append(dict(dep=dep, fed=fed, n=sum(len(s[2]) for s in hojas) or "",
                            c=sum(1 for s in hojas for f in s[2] if f["correo"]) or "", nota=nota))
    cols_res = [("DEPORTE", 26, "dep", "b"), ("FEDERACIÓN", 82, "fed", "w"), ("LISTADAS", 18, "n", ""),
                ("CON CORREO", 20, "c", ""), ("QUÉ PUBLICA LA FEDERACIÓN", 115, "nota", "g w")]
    cuerpo = ("<h1>Directorio de asociaciones deportivas de Chile</h1>"
              "<p class='intro'>Asociaciones y clubes de once deportes, de Arica a Magallanes, con los contactos que publica "
              f"cada federación en su sitio oficial. Datos consultados el {FECHA}.</p>"
              f"<div class='cifras'>{cifras}</div>{tabla(cols_res, resumen)}"
              "<div class='notas'>" + "<br>".join(e(x) for x in NOTAS) + "</div>")
    paginas.append(pagina(n, "Resumen", cuerpo))
    n += 1
    # federaciones
    feds = [dict(dep=d, fed=f, pres=p, tel=telefono(t), mail=m, web=w) for d, f, p, a, t, m, w, _ in FEDERACIONES]
    cuerpo = ("<h1>Federaciones nacionales</h1><p class='intro'>Contacto oficial de cada federación, según coch.cl y su "
              "propio sitio. Para futsal, handball y pádel es el único contacto publicado.</p>" + tabla(C_FED, feds))
    paginas.append(pagina(n, "Federaciones", cuerpo))
    n += 1
    # secciones
    for tit, clave, filas, intro in secs:
        filas = [dict(f, i=k) for k, f in enumerate(filas, 1)]
        cols = columnas(COLS_PDF.get(clave, C_STD), filas)
        for p, trozo in enumerate(repartir(filas, cols)):
            cont = "" if p == 0 else " <span>(continuación)</span>"
            cuerpo = (f"<h1>{e(tit)}{cont}</h1><p class='intro'>{e(intro)} {len(filas)} en total.</p>" + tabla(cols, trozo))
            paginas.append(pagina(n, tit, cuerpo))
            n += 1
    HTML.write_text("<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Directorio de asociaciones deportivas"
                    f"</title><style>{CSS}</style></head><body>{''.join(paginas)}</body></html>", encoding="utf-8")
    subprocess.run(["bash", str(PROP / "html_a_pdf.sh"), str(HTML), str(PDF)], check=True)
    return n - 1


def main():
    secs = secciones()
    excel(secs)
    paginas = pdf(secs)
    for tit, _, filas, _ in secs:
        print(f"{tit}: {len(filas)}")
    print(XLSX.name, PDF.name, paginas, "páginas")


if __name__ == "__main__":
    main()
