"""Directorio de asociaciones y clubes deportivos de Chile, ordenado como árbol, en Excel y PDF.

    python3 propuestas/asociaciones-chile/generar_directorio.py

Ordena todo por Región, luego Deporte, luego Asociación con sus clubes. Los clubes que no dependen de una
asociación publicada quedan en su región, agrupados según el listado del que vienen (clubes profesionales
ANFP, clubes de hockey, clubes de rugby por región, clubes afiliados directamente a su federación).

Las asociaciones y sus contactos son los que cada federación publica en su sitio oficial (10 de diciembre de 2026);
los clubes, los de chilehockey.cl, anfp.cl, rugbychile.cl, aarm.cl, fechibo.cl y fechta.org (11 de diciembre de 2026).
Los datos extensos están en datos/*.json; básquetbol y vóleibol se toman de sus propios generadores.
Crea Directorio_Asociaciones_Deportivas_Chile.xlsx, directorio.html y Directorio_Asociaciones_Deportivas_Chile.pdf.
"""
import html
import importlib.util
import json
import re
import subprocess
from collections import Counter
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
FECHA = "10 y 11 de diciembre de 2026"

REGIONES = ["Arica y Parinacota", "Tarapacá", "Antofagasta", "Atacama", "Coquimbo", "Valparaíso", "Metropolitana",
            "O'Higgins", "Maule", "Ñuble", "Biobío", "La Araucanía", "Los Ríos", "Los Lagos", "Aysén", "Magallanes"]
SIN_REGION = "Alcance nacional o región no publicada"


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
    """Normaliza a +56 9 XXXX XXXX (móvil), +56 2 XXXX XXXX (Santiago) o +56 XX XXX XXXX (fijo de regiones);
    si no se puede, deja el número como fue publicado."""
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
        if len(d) == 9 and d[0] in "92":
            out.append(f"+56 {d[0]} {d[1:5]} {d[5:]}")
        elif len(d) == 9 and d[0] in "345678":
            out.append(f"+56 {d[:2]} {d[2:5]} {d[5:]}")
        elif d:
            out.append(p.strip())
    return " / ".join(out)


def cargar(modulo, archivo):
    spec = importlib.util.spec_from_file_location(modulo, archivo)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def web_corta(w):
    return re.sub(r"^https?:?//", "", (w or "").strip()).rstrip("/")


def ent(region_, deporte, nombre, clase, tipo, grupo, cabeza=False, ciudad="", contacto="", correo="", tel="", web="",
        obs="", fuente=""):
    """Una organización del directorio.

    clase: "asociacion" o "club". grupo: nombre de la asociación de la que depende, o del listado del que viene.
    cabeza: True si la organización encabeza su propio grupo (una asociación, con o sin clubes debajo)."""
    return dict(region=region(region_), deporte=deporte, organizacion=nombre, clase=clase, tipo=tipo,
                grupo=nombre if cabeza else grupo, cabeza=cabeza, ciudad=ciudad, contacto=contacto,
                correo=(correo or "").lower().strip(), telefono=telefono(tel), web=web_corta(web), obs=obs, fuente=fuente)


def cargar_json(nombre):
    return json.loads((DATOS / nombre).read_text(encoding="utf-8"))


# ================================================================ federaciones

FEDERACIONES = [
    # deporte, federación, presidente, dirección, teléfono, correos, web, qué publica
    ("Fútbol", "Federación de Fútbol de Chile (ANFP)", "Pablo Milad A.", "Av. Quilín 5635, Peñalolén", "228101815",
     "ffch@anfpchile.cl", "anfp.cl", "Publica sus 46 clubes profesionales con presidente y web, sin correo ni teléfono."),
    ("Fútbol amateur", "Asociación Nacional de Fútbol Amateur (ANFA)", "Justo Álvarez Gil", "Sazié 2351, Santiago",
     "228334356", "anfainformaciones@anfa.cl", "anfa.cl",
     "15 asociaciones regionales y sus asociaciones locales. No publica contactos de sus clubes."),
    ("Futsal", "Federación de Fútbol de Chile (ANFP), Liga de Futsal", "Pablo Milad A.", "Av. Quilín 5635, Peñalolén",
     "228101815", "ffch@anfpchile.cl", "anfp.cl", "No publica asociaciones ni clubes de futsal."),
    ("Básquetbol", "Federación de Básquetbol de Chile (FEBACHILE)", "Karin Heerwagen Bustos",
     "Av. Ramón Cruz 1176, of. 405, Ñuñoa", "937832484", "febachile@gmail.com / k.heerwagen@febachile.cl", "febachile.cl",
     "Publica sus asociaciones con presidencia y correo. No publica clubes."),
    ("Vóleibol", "Federación de Vóleibol de Chile (FEVOCHI)", "Jorge Pino M.", "Av. Ramón Cruz 1176, of. 404, Ñuñoa",
     "233099453 / 988390703", "presidencia@fevochi.cl / gerente@fevochi.cl / info@fevochi.cl", "fevochi.cl",
     "Publica sus asociaciones con contacto. No publica clubes."),
    ("Natación", "Federación Chilena de Deportes Acuáticos (FECHIDA)", "Claudia Molkenbuhr S.",
     "Ramón Cruz 1176, of. 208, Ñuñoa", "233146521", "presidencia@fechida.cl / administracion@fechida.cl / info@fechida.cl",
     "fechida.cl", "Publica su libro de socios (asociaciones) con presidencia, correo y teléfono. No publica clubes."),
    ("Rugby", "Federación Deportiva Nacional de Rugby (Chile Rugby)", "Cristián Rudloff G.",
     "Av. Fernando Castillo Velasco 11095, La Reina", "993596276", "institucional@chilerugby.org", "chile.rugby",
     "Muestra sus asociaciones solo como logos. Los clubes por región vienen de rugbychile.cl, sin contactos."),
    ("Hockey", "Federación Chilena de Hockey sobre Césped", "Andrés de Witt", "Ramón Cruz 1176, of. 205, Ñuñoa", "",
     "gerencia@chilehockey.cl / secretaria@chilehockey.cl", "chilehockey.cl",
     "No tiene asociaciones regionales. Publica sus clubes con correo y teléfono."),
    ("Atletismo", "Federación Atlética de Chile (FEDACHI)", "Luis Figueroa Loncón", "Santo Toribio 660, Ñuñoa",
     "226350334", "fedachi@fedachi.cl", "fedachi.cl",
     "No publica asociaciones. Se incluye la asociación metropolitana con sus clubes."),
    ("Handball", "Federación Chilena de Balonmano", "Elizardo Vera F.", "Av. Ramón Cruz 1176, of. 505, Ñuñoa",
     "233060246", "presidente@balonmanochile.cl / manuel.alarcon@balonmanochile.cl / asistec@balonmanochile.cl",
     "balonmanochile.cl", "Su sitio web no está operativo; no hay asociaciones ni clubes publicados."),
    ("Bochas", "Federación Chilena de Bochas (FECHIBO)", "Pablo Muñoz Palma", "Ureta Cox 1047, San Miguel", "225551959",
     "fechibo@gmail.com", "fechibo.cl", "Publica sus afiliados (asociaciones y clubes) sin contactos."),
    ("Tiro con arco", "Federación Chilena de Tiro con Arco (FECHTA)", "César Otárola B.",
     "Av. Ramón Cruz 1176, of. 305, Ñuñoa", "233146938",
     "gerencia@fechta.cl / administracion@fechta.cl / registro@fechta.cl", "fechta.org",
     "Agrupa clubes, no asociaciones. Publica sus clubes con presidencia y correo."),
    ("Pádel", "Federación de Pádel de Chile (FEPACHI)", "Fabián Parolin", "", "",
     "secretaria@fepachi.cl / inscripciones@fepachi.cl", "fepachi.cl",
     "No publica asociaciones ni clubes afiliados."),
]

# orden de los deportes dentro de cada región, y sigla de la federación que se muestra junto al deporte
DEPORTES = {"Fútbol": "ANFA (amateur) y ANFP (profesional)", "Básquetbol": "FEBACHILE", "Vóleibol": "FEVOCHI",
            "Rugby": "Chile Rugby", "Hockey": "Federación Chilena de Hockey sobre Césped", "Atletismo": "FEDACHI",
            "Natación": "FECHIDA", "Bochas": "FECHIBO", "Tiro con arco": "FECHTA"}

# listados de clubes que no dependen de una asociación: nombre del grupo y su nota
G_ANFP = "Clubes profesionales (ANFP)"
G_HOCKEY_FED = "Clubes federados"
G_HOCKEY_OTROS = "Otros clubes listados por la federación"
G_RUGBY = "Clubes de rugby de la región"
G_BOCHAS = "Clubes afiliados a la federación"
G_ARCO = "Clubes afiliados a FECHTA"
NOTA_GRUPO = {
    G_ANFP: "Presidente y sitio web según anfp.cl; la ANFP no publica correo ni teléfono por club.",
    G_HOCKEY_FED: "Correo y teléfono según chilehockey.cl.",
    G_HOCKEY_OTROS: "Están en la página de clubes de chilehockey.cl pero no en su nómina de federados.",
    G_RUGBY: "Listado de rugbychile.cl, sin contactos ni asociación indicada; se omiten los colegios.",
    G_BOCHAS: "Afiliados directos de FECHIBO; la federación no publica contactos (fechibo@gmail.com).",
    G_ARCO: "Presidente y correo según fechta.org.",
}
ORDEN_GRUPOS = [G_ANFP, G_HOCKEY_FED, G_HOCKEY_OTROS, G_RUGBY, G_BOCHAS, G_ARCO]

# ================================================================ fútbol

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


def asoc_regional(r):
    return f"Asociación Regional de Fútbol Amateur {r}"


def futbol():
    out = [ent(r, "Fútbol", asoc_regional(r), "asociacion", "Asociación regional", "", True, sede, p, "", "", w, o,
               "anfa.cl") for r, sede, p, w, o in FUTBOL_REGIONAL]
    for a in cargar_json("futbol_locales.json"):
        dire = a["direccion"]
        if dire and dire.upper() == dire:
            dire = titulo(dire)
        obs = []
        if a["clubes"]:
            obs.append(f"{a['clubes']} clubes")
        if dire:
            obs.append(dire)
        r = region(a["region"])
        out.append(ent(r, "Fútbol", a["nombre"], "asociacion", "Asociación local", asoc_regional(r), False, a["ciudad"],
                       a["presidente"], a["correo"], a["telefono"], "", "; ".join(obs), a["fuente"]))
    for c in cargar_json("clubes_futbol_anfp.json"):
        out.append(ent(c["region"], "Fútbol", c["nombre"], "club", "Club profesional", G_ANFP, False, c["ciudad"],
                       c["presidente"], "", "", c["web"], f"Estadio: {c['estadio']}.", "anfp.cl/clubes"))
    return out


# ================================================================ básquetbol y vóleibol (de sus generadores)

def basquetbol():
    m = cargar("basq", PROP / "asociaciones-basquetbol" / "generar_listado.py")
    return [ent(r, "Básquetbol", n, "asociacion", "Asociación", "", True, "", p, c, "", red, o, "febachile.cl")
            for n, r, p, c, red, o in m.ASOCIACIONES]


def voleibol():
    m = cargar("vole", PROP / "fevochi-2027" / "generar_listado_asociaciones.py")
    return [ent(r, "Vóleibol", nombre or f"Asociación de {lugar}", "asociacion", "Asociación", "", True, lugar, contacto,
                " / ".join(correos), " / ".join(tels), "", obs, "fevochi.cl")
            for lugar, r, nombre, contacto, tels, correos, fuente, obs in m.ASOCIACIONES]


# ================================================================ natación

def natacion():
    out = []
    for a in cargar_json("natacion.json"):
        nombre = titulo(a["nombre"].replace("`", "'"))
        nombre = re.sub(r"\bAsociacion\b", "Asociación", nombre)
        nombre = nombre.replace("Natacion", "Natación").replace("Acuaticos", "Acuáticos").replace("Acuatica", "Acuática")
        out.append(ent(a["region"], "Natación", nombre, "asociacion", "Asociación", "", True, a["comuna"], a["presidente"],
                       a["correo"], a["telefono"], "", a["direccion"], "fechida.cl (libro de socios, junio 2026)"))
    return out


# ================================================================ rugby

RUGBY_OBS = "Chile Rugby no publica contacto por asociación; escribir a institucional@chilerugby.org."
RUGBY = [
    # región, asociación, sede, nota, fuente
    ("", "Association of British Schools Chile (ABSCH)", "", "Agrupa colegios británicos.", "chile.rugby/donde-jugar"),
    ("Arica y Parinacota", "Asociación de Rugby de Arica", "Arica",
     "Rugbychile.cl indica qué clubes de Arica reconoce.", "rugbychile.cl"),
    ("Coquimbo", "Asociación de Rugby de La Serena (ARUSE)", "La Serena", "", "chile.rugby/donde-jugar"),
    ("Valparaíso", "Asociación Regional de Rugby Valparaíso (ARRV)", "Valparaíso", "", "chile.rugby/donde-jugar"),
    ("Metropolitana", "ARUSA", "Santiago",
     "Sigla de su logo; según rugbychile.cl organiza el torneo de los clubes de Santiago.", "chile.rugby/donde-jugar"),
    ("Maule", "Asociación de Rugby del Maule", "", "", "chile.rugby/donde-jugar"),
    ("Biobío", "Asociación de Rugby de Concepción (ARUCO)", "Concepción", "", "chile.rugby/donde-jugar"),
    ("La Araucanía", "Asociación Rugby Araucanía (ARUA)", "", "", "chile.rugby/donde-jugar"),
    ("Los Lagos", "Asociación de Rugby del Sur (ARUS)", "",
     "Según rugbychile.cl sus torneos reúnen clubes de Los Ríos y Los Lagos.", "chile.rugby/donde-jugar"),
    ("", "ARUMA", "", "Nombre completo y región no publicados (solo la sigla en su logo).", "chile.rugby/donde-jugar"),
]


def rugby():
    out = [ent(r, "Rugby", n, "asociacion", "Asociación", "", True, c, obs=(nota + " " + RUGBY_OBS).strip(), fuente=fu)
           for r, n, c, nota, fu in RUGBY]
    datos = cargar_json("clubes_rugby.json")
    for r, clubes in datos.items():
        if r.startswith("_"):
            continue
        for c in clubes:
            nombre, ciudad, obs = c[:3]
            asoc = c[3] if len(c) > 3 else ""
            web = c[4] if len(c) > 4 else ""
            out.append(ent(r, "Rugby", nombre, "club", "Club", asoc or G_RUGBY, False, ciudad, web=web, obs=obs,
                           fuente="rugbychile.cl/clubes"))
    return out


# ================================================================ hockey

def hockey():
    out = []
    for c in cargar_json("clubes_hockey.json"):
        obs = "; ".join(x for x in [c["direccion"], c["obs"]] if x)
        out.append(ent(c["region"], "Hockey", c["nombre"], "club", "Club", G_HOCKEY_FED if c["federado"] else G_HOCKEY_OTROS,
                       False, c["ciudad"], c["contacto"], c["correo"], c["telefono"], c["web"], obs,
                       "chilehockey.cl/clubes" if c["federado"] else "chilehockey.cl/clubes-hockey"))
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
    out = [ent("Metropolitana", "Atletismo", AARM, "asociacion", "Asociación", "", True, "Santiago", "", "contacto@aarm.cl",
               "", "www.aarm.cl", "En 2026 FEDACHI informó su suspensión como socia, decisión que la AARM disputa.",
               "aarm.cl")]
    for n, c, p, m, t, w in ATLETISMO_CLUBES:
        obs = "" if (p or m) else "Su ficha en aarm.cl no publica contactos."
        out.append(ent("Metropolitana", "Atletismo", n, "club", "Club", AARM, False, c, p, m, t, w, obs, "aarm.cl/web/clubes"))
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
    obs = "La federación no publica contactos por afiliado; escribir a fechibo@gmail.com."
    out = []
    for t, n, c, r in BOCHAS:
        if t == "Asociación":
            out.append(ent(r, "Bochas", n, "asociacion", t, "", True, c, obs=obs, fuente="fechibo.cl/afiliados"))
        else:
            out.append(ent(r, "Bochas", n, "club", t, G_BOCHAS, False, c, obs=obs, fuente="fechibo.cl/afiliados"))
    return out


# ================================================================ tiro con arco

def tiro_con_arco():
    return [ent(c["region"], "Tiro con arco", titulo(c["nombre"]), "club", "Club", G_ARCO, False, c["comuna"],
                titulo(c["presidente"]), c["correo"], fuente="fechta.org/clubes")
            for c in cargar_json("tiro_con_arco.json")]


# ================================================================ árbol

def organizaciones():
    return futbol() + basquetbol() + voleibol() + rugby() + hockey() + atletismo() + natacion() + bochas() + tiro_con_arco()


def tiene_dato(f):
    return bool(f["contacto"] or f["correo"] or f["telefono"] or f["web"])


def arbol(filas):
    """Región, luego deporte, luego grupos. Un grupo es una asociación (cabeza) con sus clubes o asociaciones locales
    (hijos), o un listado de clubes sin asociación publicada. Devuelve [(región, [(deporte, [grupo, ...]), ...]), ...]."""
    grupos, sedes = {}, {}
    for f in filas:
        if f["cabeza"]:
            grupos[(f["region"], f["deporte"], "A", f["organizacion"])] = dict(
                titulo=f["organizacion"], cabeza=f, nota="", hijos=[], orden=(0 if "regional" in f["tipo"] else 1, ""))
            sedes[(f["deporte"], f["organizacion"])] = f["region"]
    for f in filas:
        if f["cabeza"]:
            continue
        propio = (f["region"], f["deporte"], "A", f["grupo"])
        if propio in grupos:
            grupos[propio]["hijos"].append(f)
            continue
        k = (f["region"], f["deporte"], "L", f["grupo"])
        if k not in grupos:
            sede = sedes.get((f["deporte"], f["grupo"]))
            tit = f"{f['grupo']} (sede en {sede or SIN_REGION.lower()})" if (f["deporte"], f["grupo"]) in sedes else f["grupo"]
            pos = ORDEN_GRUPOS.index(f["grupo"]) if f["grupo"] in ORDEN_GRUPOS else -1
            grupos[k] = dict(titulo=tit, cabeza=None, nota=NOTA_GRUPO.get(f["grupo"], ""), hijos=[], orden=(2 + pos, ""))
        grupos[k]["hijos"].append(f)
    t = {}
    for (r, d, _, _), g in grupos.items():
        g["hijos"].sort(key=lambda f: f["organizacion"].lower())
        t.setdefault(r, {}).setdefault(d, []).append(g)
    deps = list(DEPORTES)
    out = []
    for r in sorted(t, key=lambda r: (orden_region(r), r)):
        lista = []
        for d in sorted(t[r], key=deps.index):
            gs = sorted(t[r][d], key=lambda g: (g["orden"][0], g["titulo"].lower()))
            lista.append((d, gs))
        out.append((r or SIN_REGION, lista))
    return out


def recorrer(t):
    """Organizaciones en el orden del árbol, con su región, deporte y nivel (1 asociación o listado, 2 dentro de ella)."""
    for r, deps in t:
        for d, gs in deps:
            for g in gs:
                if g["cabeza"]:
                    yield g, g["cabeza"], 1
                for f in g["hijos"]:
                    yield g, f, 2


def cuenta(filas):
    filas = list(filas)
    return dict(asoc=sum(f["clase"] == "asociacion" for f in filas), clubes=sum(f["clase"] == "club" for f in filas),
                correo=sum(bool(f["correo"]) for f in filas), tel=sum(bool(f["telefono"]) for f in filas),
                total=len(filas))


def de_federacion(dep, filas):
    if dep == "Fútbol":
        return [f for f in filas if f["deporte"] == "Fútbol" and f["clase"] == "club"]
    if dep == "Fútbol amateur":
        return [f for f in filas if f["deporte"] == "Fútbol" and f["clase"] == "asociacion"]
    return [f for f in filas if f["deporte"] == dep]


NOTAS = [
    f"Asociaciones consultadas el 10 y clubes el 11 de diciembre de 2026, en los sitios oficiales de cada federación, "
    "del Comité Olímpico de Chile (coch.cl) y, para los clubes de rugby, en rugbychile.cl.",
    "Orden: región, deporte, asociación y sus clubes. Los clubes que no dependen de una asociación publicada quedan en "
    "su región, bajo el nombre del listado del que vienen.",
    "Básquetbol, vóleibol y natación publican asociaciones pero no clubes; futsal, handball y pádel no publican ninguno "
    "de los dos (se incluye solo su federación).",
    "ANFA no publica contactos de sus clubes amateur; se listan sus asociaciones locales con presidente. El sitio nacional "
    "de ANFA no se actualiza desde 2017.",
    "El listado de clubes de rugby no tiene fecha y puede estar desactualizado. Teléfonos en formato +56 cuando el número "
    "publicado lo permite; los demás quedan como fueron publicados.",
]

# ================================================================ Excel

AZUL = "141E3C"
ORO_CLARO = "EFEADB"
ARIAL = "Arial"
BORDE = Border(bottom=Side(style="thin", color="D5DAE8"))


def hoja(wb, nombre, titulo_, sub, cab, filas, anchos, filtro=True):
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
    for i, vals in enumerate(filas, 1):
        r = f0 + i
        for c, v in enumerate(vals, 1):
            x = ws.cell(r, c, v if v not in ("", None) else None)
            x.font = Font(name=ARIAL, size=10)
            x.alignment = Alignment(vertical="top", wrap_text=False)
            x.border = BORDE
            if filtro and r % 2 == 0:
                x.fill = PatternFill("solid", fgColor="F4F6FB")
    fin = f0 + len(filas)
    if filtro:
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


def excel(t, filas):
    wb = Workbook()
    wb.remove(wb.active)
    # resumen por deporte
    res = []
    for k, (dep, fed, *_, nota) in enumerate(FEDERACIONES, 1):
        c = cuenta(de_federacion(dep, filas))
        res.append([k, dep, fed, c["asoc"] or None, c["clubes"] or None, c["correo"] or None, c["tel"] or None, nota])
    ws, fin = hoja(wb, "RESUMEN", "Directorio de asociaciones y clubes deportivos de Chile",
                   f"Por región, deporte y asociación, con los contactos publicados ({FECHA}). "
                   "La hoja ÁRBOL tiene el orden jerárquico; LISTADO, todas las organizaciones para filtrar.",
                   ["N°", "Deporte", "Federación", "Asociaciones", "Clubes", "Con correo", "Con teléfono",
                    "Qué publica la federación"], res, [5, 16, 50, 13, 10, 12, 13, 80])
    for k, n in enumerate(NOTAS):
        ws.cell(fin + 2 + k, 1, n).font = Font(name=ARIAL, size=9, color="5A6080")
    # resumen por región
    reg = []
    for k, (r, deps) in enumerate(t, 1):
        c = cuenta(f for _, f, _ in recorrer([(r, deps)]))
        reg.append([k, r, c["asoc"] or None, c["clubes"] or None, c["correo"] or None, c["tel"] or None,
                    ", ".join(d for d, _ in deps)])
    hoja(wb, "REGIONES", "Resumen por región", "Asociaciones y clubes encontrados en cada región.",
         ["N°", "Región", "Asociaciones", "Clubes", "Con correo", "Con teléfono", "Deportes con datos"], reg,
         [5, 34, 13, 10, 12, 13, 90])
    # federaciones
    fed = [[k, d, f, p, a, telefono(tl), m, w, n] for k, (d, f, p, a, tl, m, w, n) in enumerate(FEDERACIONES, 1)]
    hoja(wb, "FEDERACIONES", "Federaciones nacionales", "Contacto oficial de cada federación (coch.cl y sitio propio).",
         ["N°", "Deporte", "Federación", "Presidente", "Dirección", "Teléfono", "Correo", "Web", "Qué publica"],
         fed, [5, 14, 48, 24, 38, 26, 60, 26, 70])
    arbol_xlsx(wb, t)
    # listado plano
    plano = [[f["n"], f["region"] or SIN_REGION, f["deporte"], "" if f["cabeza"] else g["titulo"], f["organizacion"],
              f["tipo"], f["ciudad"], f["contacto"], f["correo"], f["telefono"], f["web"], f["obs"], f["fuente"]]
             for g, f, _ in recorrer(t)]
    hoja(wb, "LISTADO", "Todas las organizaciones", "Una fila por asociación o club. Filtra por región, deporte o tipo.",
         ["N°", "Región", "Deporte", "Asociación o listado", "Organización", "Tipo", "Ciudad o comuna",
          "Presidente o contacto", "Correo", "Teléfono", "Web o red social", "Observaciones", "Fuente"],
         plano, [6, 22, 13, 44, 46, 17, 20, 30, 38, 24, 32, 48, 24])
    wb.save(XLSX)


def arbol_xlsx(wb, t):
    """Hoja jerárquica: región, deporte, asociación o listado y organizaciones, con niveles de esquema plegables."""
    cab = ["N°", "Organización", "Tipo", "Ciudad o comuna", "Presidente o contacto", "Correo", "Teléfono",
           "Web o red social", "Observaciones", "Fuente"]
    ws, _ = hoja(wb, "ÁRBOL", "Directorio por región",
                 "Región, deporte, asociación y sus clubes. Use los botones 1 a 4 del margen izquierdo para plegar o desplegar.",
                 cab, [], [6, 62, 18, 20, 30, 38, 24, 32, 48, 24], filtro=False)
    ws.sheet_properties.outlinePr.summaryBelow = False
    ws.freeze_panes = "C5"
    r = 5
    n_col = len(cab)

    def banda(texto, nivel, fondo, color, negrita=True, cursiva=False, tam=10, indent=0, extra=""):
        nonlocal r
        ws.cell(r, 2, texto)
        if extra:
            ws.cell(r, 5, extra)
        for c in range(1, n_col + 1):
            x = ws.cell(r, c)
            x.fill = PatternFill("solid", fgColor=fondo) if fondo else PatternFill()
            x.font = Font(name=ARIAL, size=tam, bold=negrita, italic=cursiva, color=color)
            x.alignment = Alignment(vertical="center", indent=indent if c == 2 else 0)
            x.border = BORDE
        if nivel:
            ws.row_dimensions[r].outline_level = nivel
        r += 1

    for reg, deps in t:
        c = cuenta(f for _, f, _ in recorrer([(reg, deps)]))
        banda(reg.upper(), 0, AZUL, "FFFFFF", tam=11,
              extra=f"{c['asoc']} asociaciones, {c['clubes']} clubes, {c['correo']} con correo")
        ws.row_dimensions[r - 1].height = 20
        for d, gs in deps:
            banda(d, 1, ORO_CLARO, AZUL, indent=1, extra=f"Federación: {DEPORTES[d]}")
            for g in gs:
                filas_g = ([(g["cabeza"], 2)] if g["cabeza"] else []) + [(f, 3) for f in g["hijos"]]
                if not g["cabeza"]:
                    banda(g["titulo"], 2, None, "5A6080", negrita=True, cursiva=True, indent=2, extra=g["nota"])
                for f, nivel in filas_g:
                    vals = [f["n"], f["organizacion"], f["tipo"], f["ciudad"], f["contacto"], f["correo"], f["telefono"],
                            f["web"], f["obs"], f["fuente"]]
                    for col, v in enumerate(vals, 1):
                        x = ws.cell(r, col, v if v not in ("", None) else None)
                        x.font = Font(name=ARIAL, size=10, bold=(nivel == 2 and col == 2), color=AZUL if col == 2 else None)
                        x.alignment = Alignment(vertical="top", indent=(nivel if col == 2 else 0))
                        x.border = BORDE
                    ws.row_dimensions[r].outline_level = nivel
                    r += 1


# ================================================================ PDF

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
table.z tr:nth-child(even) td { background: #FAF8F1; }
td.n { color: var(--oro); font-weight: 600; text-align: center; }
td b { font-weight: 600; color: var(--navy); }
td.g { color: var(--gris); font-size: 6.4pt; }
tr.reg td { background: var(--navy); color: var(--marfil); font-size: 7.4pt; letter-spacing: 1.8px; font-weight: 600; padding: 4.5px 6px; border: 0; }
tr.reg td span { float: right; letter-spacing: 0.6px; font-weight: 400; font-size: 6.4pt; color: #D9D2A6; }
tr.dep td { background: #EFEADB; color: var(--navy); font-size: 7.2pt; font-weight: 600; padding: 3.4px 6px; }
tr.dep td span { font-weight: 400; color: var(--gris); font-size: 6.4pt; margin-left: 8px; }
tr.grp td { white-space: normal; padding: 3.4px 4px 3px 10px; font-size: 6.8pt; color: var(--navy); font-weight: 600; font-style: italic; }
tr.grp td span { font-weight: 400; font-style: normal; color: var(--gris); font-size: 6.3pt; margin-left: 6px; }
td.o1 { padding-left: 10px; }
td.o2 { padding-left: 20px; }
tr.par td { white-space: normal; padding-left: 20px; color: var(--gris); font-size: 6.4pt; line-height: 1.4; }
tr.par td i { font-style: normal; color: var(--texto); font-weight: 600; }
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
    return ("<section class='page'><div class='cab'><b>DIRECTORIO DE ASOCIACIONES Y CLUBES DEPORTIVOS DE CHILE</b>"
            f"<span>{e(titulo_.upper())}</span></div>{cuerpo}"
            "<div class='pie'><span>UN CLUB, UNA FAMILIA.</span>"
            f"<img src='../_recursos/playmaker_logo_horizontal_navy.png' alt='Playmaker'><span class='num'>{n:02d}</span></div></section>")


def celdas(cols, f):
    tds = ""
    for _, _, k, cls in cols:
        v = e(f.get(k, ""))
        if "b" in cls.split():
            v = f"<b>{v}</b>"
        clases = " ".join(c for c in cls.split() if c != "b")
        tds += f"<td class='{clases}'>{v}</td>" if clases else f"<td>{v}</td>"
    return tds


def tabla(cols, filas, cebra=True):
    cg = "".join(f"<col style='width:{w}mm'>" for _, w, _, _ in cols)
    th = "".join(f"<th>{e(t)}</th>" for t, _, _, _ in cols)
    tr = "".join(f"<tr>{celdas(cols, f)}</tr>" for f in filas)
    return (f"<table class='{'z' if cebra else ''}'><colgroup>{cg}</colgroup><thead><tr>{th}</tr></thead>"
            f"<tbody>{tr}</tbody></table>")


ANCHO_UTIL = 261
ALTO_TABLA = 146  # mm disponibles para filas bajo el encabezado de la tabla, en las páginas del árbol

C_FED = [("DEPORTE", 21, "dep", "b w"), ("FEDERACIÓN", 64, "fed", "w"), ("PRESIDENTE", 33, "pres", "w"),
         ("TELÉFONO", 34, "tel", "w"), ("CORREO", 76, "mail", "w"), ("WEB", 33, "web", "g w")]
# columnas del árbol (suman 261 mm). Clases: b negrita, w se ajusta en varias líneas, g gris.
C_ARBOL = [("ORGANIZACIÓN", 77, "organizacion", "w"), ("CIUDAD", 23, "ciudad", "w"),
           ("PRESIDENTE O CONTACTO", 36, "contacto", "w"), ("CORREO", 52, "correo", "w"),
           ("TELÉFONO", 31, "telefono", "w"), ("WEB O RED SOCIAL", 42, "web", "g w")]


def lineas(txt, ancho, ch):
    """Cuántas líneas ocupa un texto en una celda de `ancho` mm con caracteres de `ch` mm en promedio."""
    util = ancho - 3
    n, linea = 1, 0.0
    for pal in str(txt or "").split(" "):
        largo = len(pal) * ch
        if linea and linea + ch + largo > util:
            n += 1
            linea = 0.0
        linea += (ch if linea else 0) + largo
        while linea > util:
            n += 1
            linea -= util
    return n


def alto(fila):
    k = fila["k"]
    if k == "reg":
        return 6.4
    if k == "dep":
        return 5.2
    if k == "grp":
        return 2.2 + 3.1 * lineas(fila["txt"] + " " + fila["info"], ANCHO_UTIL - 4, 1.25)
    if k == "par":
        return 2.1 + 3.1 * lineas(fila["txt"], ANCHO_UTIL - 8, 1.2)
    n = 1
    for i, (_, w, key, cls) in enumerate(C_ARBOL):
        ancho = w - (5 if i == 0 and fila["niv"] == 2 else (2 if i == 0 else 0))
        ch = 1.42 if (i == 0 and fila["niv"] == 1) else (1.2 if "g" in cls.split() else 1.3)
        n = max(n, lineas(fila.get(key, ""), ancho, ch))
    return 1.9 + 3.2 * n


def filas_pdf(t):
    """Convierte el árbol en filas de tabla: banda de región, banda de deporte, cabeza de listado, organización y
    párrafo con los clubes que no tienen ningún contacto publicado."""
    rows = []
    for r, deps in t:
        c = cuenta(f for _, f, _ in recorrer([(r, deps)]))
        partes = [f"{c['asoc']} asociaciones" if c["asoc"] else "", f"{c['clubes']} clubes" if c["clubes"] else "",
                  f"{c['correo']} con correo" if c["correo"] else ""]
        rows.append(dict(k="reg", region=r, txt=r.upper(), info=", ".join(p for p in partes if p)))
        for d, gs in deps:
            rows.append(dict(k="dep", region=r, dep=d, txt=d, info=DEPORTES[d]))
            for g in gs:
                if g["cabeza"]:
                    rows.append(dict(g["cabeza"], k="ent", niv=1, region=r, dep=d))
                else:
                    rows.append(dict(k="grp", region=r, dep=d, txt=g["titulo"], info=g["nota"]))
                con = [f for f in g["hijos"] if tiene_dato(f)]
                sin = [f for f in g["hijos"] if not tiene_dato(f)]
                rows += [dict(f, k="ent", niv=2, region=r, dep=d) for f in con]
                if sin:
                    rows.append(dict(k="par", region=r, dep=d, txt=parrafo(sin, bool(con))))
    return rows


def parrafo(sin, hay_otros):
    ciudades = Counter(f["ciudad"] for f in sin if f["ciudad"])
    comun = ""
    if ciudades:
        cdad, veces = ciudades.most_common(1)[0]
        if veces >= max(3, len(sin) / 2):
            comun = cdad
    nombres = []
    for f in sin:
        n = f["organizacion"]
        if f["ciudad"] and f["ciudad"] != comun and f["ciudad"].lower() not in n.lower():
            n += f" ({f['ciudad']})"
        nombres.append(n)
    if comun and all(comun.lower() in f["organizacion"].lower() for f in sin if f["ciudad"] == comun):
        comun = ""  # la ciudad ya va en cada nombre
    club = sin[0]["clase"] == "club"
    uno = len(sin) == 1
    clase = ("club" if uno else "clubes") if club else ("asociación" if uno else "asociaciones")
    if uno and hay_otros:
        pre = f"{'Otro' if club else 'Otra'} {clase} sin contacto publicado"
    elif hay_otros:
        pre = f"{'Otros' if club else 'Otras'} {len(sin)} {clase} sin contacto publicado"
    else:
        pre = f"{len(sin)} {clase} sin contacto publicado"
    if comun:
        pre += f", en {comun} salvo que se indique"
    return pre + ": " + ", ".join(nombres) + "."


def html_fila(f):
    k, ncol = f["k"], len(C_ARBOL)
    if k == "reg":
        cont = " (continuación)" if f.get("cont") else ""
        return f"<tr class='reg'><td colspan='{ncol}'>{e(f['txt'] + cont.upper())}<span>{e(f['info'])}</span></td></tr>"
    if k == "dep":
        cont = " (continuación)" if f.get("cont") else ""
        return f"<tr class='dep'><td colspan='{ncol}'>{e(f['txt'] + cont)}<span>{e(f['info'])}</span></td></tr>"
    if k == "grp":
        cont = " (continuación)" if f.get("cont") else ""
        return f"<tr class='grp'><td colspan='{ncol}'>{e(f['txt'] + cont)}<span>{e(f['info'])}</span></td></tr>"
    if k == "par":
        pre, _, resto = f["txt"].partition(": ")
        return f"<tr class='par'><td colspan='{ncol}'><i>{e(pre)}:</i> {e(resto)}</td></tr>"
    tds = celdas(C_ARBOL, f)
    org = e(f["organizacion"])
    org = f"<b>{org}</b>" if f["niv"] == 1 else org
    tds = tds.replace(f"<td class='w'>{e(f['organizacion'])}</td>", f"<td class='w o{f['niv']}'>{org}</td>", 1)
    return f"<tr>{tds}</tr>"


def paginar(rows):
    """Reparte las filas en páginas sin pasar ALTO_TABLA. Una banda (región, deporte o listado) nunca queda sola al pie
    de una página, y cada página que sigue una región o un deporte empieza repitiendo su banda como continuación."""
    paginas, act, h = [], [], 0.0
    ctx = {"reg": None, "dep": None, "grp": None}
    i = 0
    while i < len(rows):
        f = rows[i]
        # una banda va siempre junto con la fila siguiente
        bloque = [f]
        j = i + 1
        while bloque[-1]["k"] in ("reg", "dep", "grp") and j < len(rows):
            bloque.append(rows[j])
            j += 1
        a = sum(alto(x) for x in bloque)
        if act and h + a > ALTO_TABLA:
            paginas.append(act)
            act, h = [], 0.0
            repetir = []
            if f["k"] != "reg" and ctx["reg"]:
                repetir.append(ctx["reg"])
                if f["k"] != "dep" and ctx["dep"]:
                    repetir.append(ctx["dep"])
                    if (f["k"] == "par" or (f["k"] == "ent" and f["niv"] == 2)) and ctx["grp"]:
                        repetir.append(ctx["grp"])
            for x in repetir:
                act.append(dict(x, cont=True))
                h += alto(x)
        for x in bloque:
            if x["k"] == "reg":
                ctx = {"reg": x, "dep": None, "grp": None}
            elif x["k"] == "dep":
                ctx.update(dep=x, grp=None)
            elif x["k"] == "grp":
                ctx["grp"] = x
            elif x["k"] == "ent" and x["niv"] == 1:
                ctx["grp"] = dict(k="grp", txt=x["organizacion"], info="")
            act.append(x)
            h += alto(x)
        i = j
    if act:
        paginas.append(act)
    return paginas


def pdf(t, filas):
    paginas = []
    n = 1
    c = cuenta(filas)
    # portada y resumen por deporte
    cifras = "".join(f"<div class='cifra'><b>{v}</b><span>{tx}</span></div>" for v, tx in [
        (len(FEDERACIONES), "FEDERACIONES"), (c["asoc"], "ASOCIACIONES"), (c["clubes"], "CLUBES"),
        (c["correo"], "CON CORREO"), (len(t), "REGIONES")])
    resumen = []
    for dep, fed, *_, nota in FEDERACIONES:
        cd = cuenta(de_federacion(dep, filas))
        resumen.append(dict(dep=dep, fed=fed, a=cd["asoc"] or "", cl=cd["clubes"] or "", c=cd["correo"] or "", nota=nota))
    cols_res = [("DEPORTE", 24, "dep", "b"), ("FEDERACIÓN", 76, "fed", "w"), ("ASOCIACIONES", 21, "a", ""),
                ("CLUBES", 15, "cl", ""), ("CON CORREO", 18, "c", ""), ("QUÉ PUBLICA LA FEDERACIÓN", 107, "nota", "g w")]
    cuerpo = ("<h1>Directorio de asociaciones y clubes deportivos de Chile</h1>"
              "<p class='intro'>Asociaciones y clubes de doce deportes, de Arica a Magallanes, ordenados por región, deporte y "
              f"asociación, con los contactos que publica cada federación. Datos consultados el {FECHA}.</p>"
              f"<div class='cifras'>{cifras}</div>{tabla(cols_res, resumen)}"
              "<div class='notas'>" + "<br>".join(e(x) for x in NOTAS) + "</div>")
    paginas.append(pagina(n, "Resumen", cuerpo))
    n += 1
    # federaciones
    feds = [dict(dep=d, fed=f, pres=p, tel=telefono(tl), mail=m, web=w) for d, f, p, a, tl, m, w, _ in FEDERACIONES]
    cuerpo = ("<h1>Federaciones nacionales</h1><p class='intro'>Contacto oficial de cada federación, según coch.cl y su "
              "propio sitio. Para futsal, handball y pádel es el único contacto publicado.</p>" + tabla(C_FED, feds))
    paginas.append(pagina(n, "Federaciones", cuerpo))
    n += 1
    # resumen por región
    reg = []
    for r, deps in t:
        cr = cuenta(f for _, f, _ in recorrer([(r, deps)]))
        reg.append(dict(r=r, a=cr["asoc"] or "", cl=cr["clubes"] or "", c=cr["correo"] or "", tl=cr["tel"] or "",
                        d=", ".join(d for d, _ in deps)))
    cols_reg = [("REGIÓN", 58, "r", "b"), ("ASOCIACIONES", 22, "a", ""), ("CLUBES", 16, "cl", ""),
                ("CON CORREO", 19, "c", ""), ("CON TELÉFONO", 21, "tl", ""), ("DEPORTES CON DATOS", 125, "d", "g w")]
    cuerpo = ("<h1>Resumen por región</h1><p class='intro'>En las páginas siguientes cada región abre con una banda azul; "
              "dentro, cada deporte con su federación, cada asociación en negrita con sus clubes debajo, y los clubes sin "
              "asociación publicada bajo el nombre de su listado.</p>" + tabla(cols_reg, reg))
    paginas.append(pagina(n, "Regiones", cuerpo))
    n += 1
    # árbol
    cg = "".join(f"<col style='width:{w}mm'>" for _, w, _, _ in C_ARBOL)
    th = "".join(f"<th>{e(tx)}</th>" for tx, _, _, _ in C_ARBOL)
    for trozo in paginar(filas_pdf(t)):
        regs = []
        for x in trozo:
            if x["k"] == "reg" and x["region"] not in regs:
                regs.append(x["region"])
        nombres = [e(x) for x in regs]
        if trozo[0].get("cont"):
            nombres[0] += " <span>(continuación)</span>"
        tit = ", ".join(nombres[:-1]) + (" y " if len(nombres) > 1 else "") + nombres[-1]
        cuerpo = (f"<h1>{tit}</h1><table><colgroup>{cg}</colgroup><thead><tr>{th}</tr></thead><tbody>"
                  + "".join(html_fila(x) for x in trozo) + "</tbody></table>")
        paginas.append(pagina(n, "Directorio por región", cuerpo))
        n += 1
    HTML.write_text("<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Directorio de asociaciones y "
                    f"clubes deportivos</title><style>{CSS}</style></head><body>{''.join(paginas)}</body></html>",
                    encoding="utf-8")
    subprocess.run(["bash", str(PROP / "html_a_pdf.sh"), str(HTML), str(PDF)], check=True)
    return n - 1


def main():
    filas = organizaciones()
    t = arbol(filas)
    for k, (_, f, _) in enumerate(recorrer(t), 1):
        f["n"] = k
    excel(t, filas)
    paginas = pdf(t, filas)
    c = cuenta(filas)
    print(f"{c['total']} organizaciones: {c['asoc']} asociaciones, {c['clubes']} clubes, {c['correo']} con correo, "
          f"{c['tel']} con teléfono")
    for r, deps in t:
        cr = cuenta(f for _, f, _ in recorrer([(r, deps)]))
        print(f"  {r}: {cr['asoc']} asociaciones, {cr['clubes']} clubes")
    print(XLSX.name, PDF.name, paginas, "páginas")


if __name__ == "__main__":
    main()
