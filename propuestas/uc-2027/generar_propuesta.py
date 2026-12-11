"""Propuesta gráfica de indumentaria UC 2027 (A4 horizontal), con los renders ya corregidos con logos Playmaker.

Uso:
    python3 propuestas/reemplazar_logos.py propuestas/uc-2027/logos.json   # renders con logos oficiales
    python3 propuestas/uc-2027/generar_propuesta.py                        # propuesta.html y el PDF

Los textos de cada ficha están en FICHAS; el modelo de trabajo (preventa, plazos y calidad) sigue la
propuesta para clubes multirrama. Sin precios: la propuesta económica va después de acordar las prendas.
"""

import subprocess
from html import escape
from pathlib import Path

from PIL import Image

DIR = Path(__file__).resolve().parent
RAIZ = DIR.parent
REC = RAIZ / "_recursos"
IMG = DIR / "img" / "con_logos"
HTML = DIR / "propuesta.html"
PDF = DIR / "Propuesta_UC_2027.pdf"  # con modelo de trabajo (python3 generar_propuesta.py --completa)
PDF_CATALOGO = DIR / "Catalogo_UC_2027.pdf"  # solo la colección, sin detalle comercial (por defecto)

FECHA = "Santiago, diciembre de 2026"
CONTACTO = "sduarte@playmaker.cl, +56 9 3928 3323, www.playmaker.cl"
PIE = "PONTIFICIA UNIVERSIDAD CATÓLICA DE CHILE, TEMPORADA 2027"

# (sección, render, título, bajada, [(etiqueta, texto)])
FICHAS = [
    ("Fútbol y futsal", "01_futsal_azul", "Futsal, camiseta azul",
     "Camiseta azul con trama diagonal tono sobre tono y short blanco",
     [("Cuello", "Redondo, con ribete blanco y amarillo."),
      ("Mangas", "Puños blanco y amarillo."),
      ("Espalda", "Número blanco en tipografía de bloque."),
      ("Short", "Blanco con franja lateral azul, sigla UC e isotipo Playmaker."),
      ("Aplicaciones", "Sigla UC e isotipo Playmaker al pecho, Santander al centro.")]),
    ("Fútbol y futsal", "02_futsal_blanco", "Futsal, camiseta blanca",
     "Camiseta blanca con franja azul al pecho y short azul",
     [("Cuello", "En V azul con ribete amarillo."),
      ("Cuerpo", "Franja horizontal azul con la sigla UC y costados azules."),
      ("Espalda", "Número azul sobre la franja."),
      ("Short", "Azul con franjas laterales blancas."),
      ("Aplicaciones", "Santander en rojo bajo la franja e isotipo Playmaker al pecho.")]),
    ("Fútbol y futsal", "03_arquero_verde", "Arquero",
     "Camiseta manga larga y short verde flúor",
     [("Cuerpo", "Trama diagonal tono sobre tono y paneles laterales perforados."),
      ("Mangas", "Largas, con puño elasticado."),
      ("Espalda", "Número 1 en azul."),
      ("Short", "Verde flúor con sigla UC e isotipo Playmaker."),
      ("Aplicaciones", "Sigla UC en azul y Santander en rojo al pecho.")]),
    ("Fútbol y futsal", "04_femenino_blanco", "Camiseta femenina",
     "Corte femenino, blanca con franja azul y short con ribete curvo",
     [("Corte", "Entallado, con molde femenino."),
      ("Cuello", "En V bicolor, azul y amarillo."),
      ("Cuerpo", "Franja azul al pecho con la sigla UC y costados perforados."),
      ("Short", "Azul con ribete blanco curvo en el costado."),
      ("Aplicaciones", "Santander en rojo e isotipo Playmaker al pecho.")]),
    ("Fútbol y futsal", "05_masculino_blanco", "Camiseta masculina",
     "Blanca con franja azul al pecho y short azul con franjas blancas",
     [("Cuello", "En V bicolor, azul y amarillo."),
      ("Mangas", "Puños azul y amarillo."),
      ("Espalda", "Número azul sobre la franja."),
      ("Short", "Azul con doble franja lateral blanca."),
      ("Aplicaciones", "Santander en rojo e isotipo Playmaker al pecho.")]),
    ("Balonmano", "25_balonmano_local", "Balonmano, camiseta local",
     "Camiseta reforzada azul con detalles amarillos y short blanco, hombres y mujeres",
     [("Cuerpo", "Azul UC con trama diagonal sublimada, cuello en V con ribete amarillo y costados blancos."),
      ("Construcción", "Calce ajustado y costuras reforzadas en hombros y sisas, para resistir agarres."),
      ("Número", "Al frente y en la espalda, como exige el reglamento de balonmano."),
      ("Short", "Blanco con franja lateral azul, sigla UC e isotipo Playmaker."),
      ("Aplicaciones", "Sigla UC e isotipo Playmaker al pecho, Santander al centro.")]),
    ("Balonmano", "26_balonmano_visita", "Balonmano, camiseta visita",
     "Camiseta reforzada blanca con franja azul y short azul, hombres y mujeres",
     [("Cuerpo", "Blanco con franja azul al pecho, cuello en V azul y costados azules."),
      ("Construcción", "Calce ajustado y costuras reforzadas en hombros y sisas, para resistir agarres."),
      ("Número", "Azul, al frente y en la espalda."),
      ("Short", "Azul con franja lateral amarilla."),
      ("Aplicaciones", "Santander en rojo e isotipo Playmaker al pecho.")]),
    ("Balonmano", "27_balonmano_arquero", "Balonmano, arquero",
     "Polera manga larga y pantalón largo, en dos colores distintos a los del equipo",
     [("Colores", "Versión amarilla y versión gris grafito, para no coincidir con el equipo ni con el rival."),
      ("Polera", "Manga larga con puño elasticado."),
      ("Pantalón", "Largo, con cintura elasticada y cordón."),
      ("Espalda", "Número en azul."),
      ("Aplicaciones", "Sigla UC, Santander e isotipo Playmaker al pecho.")]),
    ("Hockey césped", "06_hockey_mujeres_azul", "Hockey césped mujeres, versión azul",
     "Polera sin mangas, falda con short interior y medias azules",
     [("Cuerpo", "Franja blanca al pecho y paneles laterales microperforados con vivo amarillo."),
      ("Sisa y cuello", "Ribete amarillo."),
      ("Espalda", "Nombre de la universidad y número blanco."),
      ("Falda", "Con short interior, sigla UC y Santander."),
      ("Tela", "Tejido técnico transpirable.")]),
    ("Hockey césped", "07_hockey_mujeres_blanco", "Hockey césped mujeres, versión blanca",
     "Polera blanca con franja azul, falda azul y medias blancas",
     [("Cuerpo", "Franja azul al pecho y paneles laterales microperforados."),
      ("Espalda", "Nombre de la universidad y número azul."),
      ("Falda", "Con short interior y vivo amarillo en el costado."),
      ("Medias", "Blancas, con franjas azul y amarillo y sigla UC."),
      ("Tela", "Tejido técnico transpirable, con mayor libertad de movimiento.")]),
    ("Atletismo", "08_atletismo_top", "Atletismo, top",
     "Top deportivo con franja azul, ribetes amarillos y paneles microperforados",
     [("Corte", "Espalda deportiva y banda elástica inferior."),
      ("Ribetes", "Amarillos en cuello y sisas, con vivo azul en el hombro."),
      ("Espalda", "Nombre de la universidad."),
      ("Aplicaciones", "Sigla UC en la franja, Santander e isotipo Playmaker al pecho.")]),
    ("Atletismo", "09_atletismo_musculosa_cuello_v", "Atletismo, musculosa cuello en V",
     "Musculosa blanca con franja azul y ribetes amarillos",
     [("Cuello", "En V, con ribete amarillo y vivo azul en el hombro."),
      ("Costados", "Paneles microperforados con vivo azul, para mayor respirabilidad."),
      ("Espalda", "Nombre de la universidad."),
      ("Aplicaciones", "Sigla UC en la franja, Santander e isotipo Playmaker al pecho.")]),
    ("Atletismo", "10_atletismo_musculosa_cuello_redondo", "Atletismo, musculosa cuello redondo",
     "La misma musculosa, con cuello redondo",
     [("Cuello", "Redondo, con ribete amarillo y vivo azul en el hombro."),
      ("Costados", "Paneles microperforados con vivo azul, para mayor respirabilidad."),
      ("Espalda", "Nombre de la universidad."),
      ("Aplicaciones", "Sigla UC en la franja, Santander e isotipo Playmaker al pecho.")]),
    ("Tenis de mesa", "11_tenis_mesa", "Tenis de mesa, hombres y mujeres",
     "Polera azul con franja celeste, short para hombres y falda para mujeres",
     [("Polera", "Cortes de hombre y de mujer, con escudo de la universidad en la manga."),
      ("Short y falda", "Azules, con paneles laterales degradados."),
      ("Espalda", "Nombre de la universidad."),
      ("Tela", "Tejido técnico transpirable, de secado rápido, liviano y elástico.")]),
    ("Rugby", "12_rugby_azul", "Rugby, camiseta azul",
     "Camiseta cuello polo amarillo con franja blanca y short azul",
     [("Cuello", "Polo amarillo con tapeta."),
      ("Mangas", "Puños amarillos y escudo de la universidad."),
      ("Espalda", "Nombre de la universidad y número sobre la franja."),
      ("Short", "Azul con franja lateral amarilla y blanca."),
      ("Tela", "Tejido técnico de alta resistencia, costuras reforzadas.")]),
    ("Rugby", "13_rugby_blanco", "Rugby, camiseta blanca",
     "Camiseta blanca con franja azul, cuello polo amarillo y short azul",
     [("Cuello", "Polo amarillo con tapeta."),
      ("Cuerpo", "Franja azul al pecho y paneles laterales microperforados."),
      ("Espalda", "Nombre de la universidad y número azul."),
      ("Short", "Azul con franja lateral amarilla y blanca."),
      ("Tela", "Tejido técnico de alta resistencia, costuras reforzadas.")]),
    ("Tenis", "14_tenis_mujeres", "Tenis mujeres",
     "Polera sin mangas con franja azul y falda con calza interior",
     [("Polera", "Blanca, con ribete amarillo y costados microperforados."),
      ("Espalda", "Nombre de la universidad."),
      ("Falda", "Azul con calza interior y vivo amarillo."),
      ("Tela", "Tejido técnico transpirable y de secado rápido.")]),
    ("Tenis", "15_tenis_hombres", "Tenis hombres",
     "Polera blanca con franja azul y short azul",
     [("Cuello", "Redondo amarillo, con franjas en los hombros."),
      ("Mangas", "Puños amarillos y escudo de la universidad."),
      ("Espalda", "Nombre de la universidad."),
      ("Short", "Azul con vivo amarillo en el costado."),
      ("Tela", "Tejido técnico liviano y respirable, de secado rápido.")]),
    ("Vóleibol", "16_voleibol_mujeres", "Vóleibol mujeres",
     "Polera sin mangas en versión blanca y azul, con calza de vóleibol",
     [("Cuello", "En V bicolor."),
      ("Cuerpo", "Franja con la sigla UC, número al frente y vivo lateral sutil."),
      ("Espalda", "Nombre de la universidad y número."),
      ("Calza", "De vóleibol, con ajuste deportivo."),
      ("Tela", "Liviana, transpirable, elástica y de secado rápido.")]),
    ("Vóleibol", "24_voleibol_hombres", "Vóleibol hombres",
     "Polera y short en versión blanca y azul",
     [("Cuello", "De vóleibol, bicolor azul y amarillo."),
      ("Hombro", "Corte deportivo."),
      ("Espalda", "Nombre de la universidad y número."),
      ("Short", "Con tajalí lateral en amarillo."),
      ("Tela", "Tejido técnico respirable.")]),
    ("Vóleibol playa", "19_voleibol_playa", "Vóleibol playa, hombres y mujeres",
     "Musculosa y short para hombres, top y bikini deportivo para mujeres",
     [("Hombres", "Musculosa blanca con franja azul y short azul con paneles amarillos."),
      ("Mujeres", "Top con franja azul y bikini azul con ribetes amarillos."),
      ("Espalda", "Nombre de la universidad y número."),
      ("Tela", "Tejido técnico transpirable, resistente al sol y la arena.")]),
    ("Básquetbol", "17_basquetbol_blanco_y_azul", "Básquetbol, opción A",
     "Musculosa y short en versión blanca y azul, hombres y mujeres",
     [("Cuello", "En V deportivo, con ribete amarillo."),
      ("Cuerpo", "Franja con la sigla UC y número al frente."),
      ("Short", "Con tajalí lateral y vivo sutil en el costado."),
      ("Tela", "Tejido técnico liviano, transpirable y de secado rápido.")]),
    ("Básquetbol", "18_basquetbol_blanco_detalle", "Básquetbol, opción B",
     "Versión blanca con paneles laterales azules y ribetes amarillos",
     [("Cuello", "En V azul con ribete amarillo."),
      ("Costados", "Paneles de ventilación y corte lateral con tajalí."),
      ("Short", "Blanco con paneles laterales azules y amarillos."),
      ("Tela", "Tejido técnico liviano y respirable.")]),
    ("Presentación y abrigo", "20_buzo_presentacion", "Buzo de presentación",
     "Chaqueta con cierre completo y pantalón, en tela cortaviento repelente al agua",
     [("Chaqueta", "Cuello alto, cierre completo y bolsillos con cierre."),
      ("Pantalón", "Cintura elasticada con cordón y ajuste en la basta."),
      ("Franja lateral", "Institucional, con el nombre de la universidad."),
      ("Aplicaciones", "Sigla UC, escudo en la manga, Santander en la espalda y logo Playmaker.")]),
    ("Presentación y abrigo", "21_poleron_canguro", "Polerón canguro",
     "Franela con capucha ajustable y bolsillo canguro",
     [("Capucha", "Ajustable, con cordón."),
      ("Franja", "Institucional blanca con la sigla UC bordada."),
      ("Manga", "Escudo de la universidad y nombre en la manga izquierda."),
      ("Tela", "Franela premium, cálida, resistente y de calce deportivo.")]),
    ("Presentación y abrigo", "22_polera_presentacion", "Polera de presentación",
     "Polera cuello polo, blanca con hombros azules",
     [("Cuello", "Polo azul con tapeta de tres botones."),
      ("Cuerpo", "Blanco con hombros azules y vivos laterales."),
      ("Manga", "Escudo de la universidad y nombre en la manga."),
      ("Aplicaciones", "Sigla UC, Santander en rojo e isotipo Playmaker al pecho.")]),
    ("Presentación y abrigo", "23_polera_algodon", "Polera de algodón",
     "Polera blanca con franja azul, cuello y puños amarillos",
     [("Cuello", "Redondo amarillo con ribete azul."),
      ("Cuerpo", "Franja horizontal azul con la sigla UC."),
      ("Espalda", "Nombre de la universidad."),
      ("Aplicaciones", "Santander en rojo, escudo en la manga y logo Playmaker al pecho.")]),
]

PASOS_PREVENTA = [
    ("Apertura", "Cada selección abre su preventa con un enlace propio y una fecha de cierre."),
    ("Compra en línea", "Cada deportista elige sus prendas, talla, nombre y número, y paga en línea."),
    ("Producción", "Al cierre, el pedido completo pasa a producción, sin planillas ni cobranzas."),
    ("Entrega", "En la fecha comprometida: por selección en la universidad o con despacho a domicilio."),
]
PLAZOS = [
    ("30", "días hábiles como máximo, desde el cierre de la preventa hasta la entrega"),
    ("5", "días hábiles para reposiciones de hasta 10 prendas"),
    ("10", "días hábiles para reposiciones de 11 a 20 prendas"),
    ("15", "días hábiles para reposiciones de más de 20 prendas"),
]
CALIDAD = [
    ("Muestra antes de producir", "Cada selección aprueba el diseño y la muestra física de tela y color."),
    ("Sublimación duradera", "El diseño no se despega, no se agrieta ni pierde color con el lavado."),
    ("Reprocesos medidos", "Medimos cada mes los reprocesos y defectos, con metas para bajarlos."),
    ("Garantía de fabricación", "Reponemos sin costo las prendas con defectos de fabricación."),
]
CALENDARIO = [
    ("Catastro", "Cada selección informa sus deportistas, tallas y fecha de inicio de competencia."),
    ("Diseño", "La universidad aprueba el diseño y la muestra de cada prenda."),
    ("Preventa", "Cada selección abre su preventa con fecha de apertura y de cierre."),
    ("Producción", "Al cierre, producimos con fecha de entrega comprometida."),
    ("Entrega", "Entregamos cada selección antes de su primera competencia."),
]
APORTE_PM = [
    ("Calidad y diseño", "Diseño por disciplina, muestra aprobada y producción controlada en cada etapa."),
    ("Plazos comprometidos", "Fecha de entrega por selección y reposiciones en 5 a 15 días hábiles."),
    ("Preventa operada", "Enlace por selección, cobro en línea, producción y entrega."),
]
APORTE_UC = [
    ("Un coordinador", "Una persona de la universidad y un delegado por selección como contacto."),
    ("Difusión", "Comparte cada preventa con sus deportistas y la comunidad UC."),
    ("Calendario", "Informa las fechas de cada selección y aprueba los diseños a tiempo."),
]
PROXIMOS = [
    ("Revisión de la colección", "La universidad revisa las láminas y define qué prendas tendrá cada selección."),
    ("Catastro por disciplina", "Cada selección informa deportistas, tallas y fecha de inicio de competencia."),
    ("Cierre de diseño y muestras", "Ajustamos colores y aplicaciones, y entregamos muestras físicas para aprobar."),
    ("Propuesta económica y preventas", "Con las prendas acordadas, presentamos los valores y abrimos las preventas."),
]

TXT_COMERCIAL = (" Esta propuesta no incluye valores: primero acordamos las prendas de cada selección y luego "
                 "presentamos la propuesta económica.</p><p>Junto con el diseño, proponemos una forma de trabajo con "
                 "calidad controlada, plazos definidos y preventa en línea para cada selección.")

CSS = """
@font-face { font-family: Poppins; src: url('{rec}/fonts/Poppins-Regular.ttf'); font-weight: 400; }
@font-face { font-family: Poppins; src: url('{rec}/fonts/Poppins-SemiBold.ttf'); font-weight: 600; }
@font-face { font-family: Playfair; src: url('{rec}/fonts/PlayfairDisplay-Bold.ttf'); font-weight: 700; }
@font-face { font-family: Playfair; src: url('{rec}/fonts/PlayfairDisplay-Italic.ttf'); font-style: italic; }
@page { size: 297mm 210mm; margin: 0; }
:root { --navy: #141E3C; --oro: #B8963E; --crema: #F7F3E7; --gris: #5B6072; --linea: #DAD4C3;
        --azul: #0B3D9E; --amarillo: #F2C31B; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #fff; }
body { font-family: Poppins, sans-serif; color: var(--navy); -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.pag { width: 297mm; height: 210mm; position: relative; overflow: hidden; page-break-after: always;
       padding: 13mm 15mm 0 15mm; background: #fff; }
.pag:last-child { page-break-after: auto; }
.marco { position: absolute; inset: 6mm; border: 0.3mm solid var(--oro); pointer-events: none; }
.crema { background: var(--crema); }
.navy { background: var(--navy); color: #fff; }
.cab { display: flex; justify-content: space-between; align-items: baseline; font-size: 6.6pt;
       letter-spacing: 1.6pt; text-transform: uppercase; color: var(--oro); font-weight: 600;
       border-bottom: 0.3mm solid var(--oro); padding-bottom: 2mm; }
.cab .der { color: var(--gris); font-weight: 400; }
.navy .cab .der { color: #B9BCCB; }
h1 { font-family: Playfair; font-weight: 700; font-size: 25pt; margin-top: 5mm; line-height: 1.1; }
.bajada { font-family: Playfair; font-style: italic; color: var(--gris); font-size: 10.5pt; margin-top: 1.2mm; }
.pie { position: absolute; left: 15mm; right: 15mm; bottom: 9mm; display: flex; justify-content: space-between;
       align-items: center; border-top: 0.3mm solid var(--oro); padding-top: 2mm; font-size: 5.8pt;
       letter-spacing: 1.4pt; color: var(--gris); }
.navy .pie { color: #B9BCCB; }
.pie img { height: 4.2mm; }
p { font-size: 9pt; line-height: 1.6; }
.etq { font-size: 6.4pt; letter-spacing: 1.6pt; text-transform: uppercase; color: var(--oro); font-weight: 600; }

/* portada */
.portada { padding: 0; display: flex; }
.portada .txt { width: 58%; padding: 22mm 16mm 0 22mm; position: relative; }
.portada .foto { width: 42%; height: 100%; background-size: cover; background-position: center; }
.portada .logo { height: 24mm; }
.portada .tipo { margin-top: 12mm; }
.portada h1 { font-size: 31pt; margin-top: 4mm; }
.portada .sub { font-family: Playfair; font-style: italic; font-size: 12.5pt; color: #C9CCDA; margin-top: 4mm; }
.barra { display: flex; height: 2.4mm; width: 62mm; margin-top: 7mm; }
.barra i { flex: 1; }
.firma { position: absolute; left: 22mm; bottom: 20mm; border-top: 0.3mm solid #3A4466; padding-top: 4mm; width: 120mm; }
.firma .nom { font-family: Playfair; font-weight: 700; font-size: 13pt; margin-top: 2mm; }
.firma .dat { font-size: 7.4pt; color: #B9BCCB; margin-top: 1mm; line-height: 1.6; }

/* sobre la propuesta */
.dos { display: grid; grid-template-columns: 1.05fr 1fr; gap: 12mm; margin-top: 6mm; }
.dos p { font-size: 9.8pt; }
.dos p + p { margin-top: 3.5mm; }
.paleta { display: flex; gap: 4mm; margin-top: 3mm; }
.paleta div { width: 30mm; }
.paleta i { display: block; height: 11mm; border: 0.3mm solid #CFC8B4; }
.paleta span { display: block; font-size: 6.4pt; color: var(--gris); margin-top: 1.4mm; font-style: italic; }
.criterios { background: var(--navy); color: #fff; padding: 6mm 7mm; outline: 0.3mm solid var(--oro); outline-offset: -2mm; }
.criterios .fila { display: grid; grid-template-columns: 28mm 1fr; gap: 4mm; padding: 2.6mm 0;
                   border-bottom: 0.2mm solid #2C3658; font-size: 7.8pt; line-height: 1.5; }
.criterios .fila:last-child { border-bottom: 0; }
.criterios .fila b { font-size: 6.4pt; letter-spacing: 1.4pt; text-transform: uppercase; font-weight: 600; padding-top: 0.6mm; }
.nota { margin-top: 5mm; }
.nota p { font-size: 8pt; color: var(--gris); margin-top: 1.5mm; }

/* catálogo */
.cols { columns: 3; column-gap: 10mm; margin-top: 6mm; }
.grupo { break-inside: avoid; margin-bottom: 5mm; }
.grupo .etq { border-bottom: 0.3mm solid var(--linea); padding-bottom: 1.4mm; margin-bottom: 1mm; display: block; }
.item { display: grid; grid-template-columns: 13mm 1fr auto; font-size: 7.8pt; padding: 1.2mm 0;
        border-bottom: 0.2mm solid #EEEAE0; }
.item .cod { color: var(--gris); font-family: Playfair; font-style: italic; }
.item .fic { color: var(--gris); font-size: 6.8pt; }

/* fichas */
.ficha { display: grid; gap: 6mm; margin-top: 3.5mm; height: 147mm; }
.ficha.h { grid-template-columns: 213mm 1fr; }
.ficha.v { grid-template-columns: 137mm 1fr; }
.render { background: #FAF9F5; border: 0.3mm solid var(--linea); display: flex; align-items: center;
          justify-content: center; padding: 2.5mm; height: 100%; }
.render img { max-width: 100%; max-height: 100%; display: block; }
.specs { display: flex; flex-direction: column; justify-content: center; }
.spec { padding: 2.6mm 0; border-bottom: 0.2mm solid var(--linea); }
.spec:last-child { border-bottom: 0; }
.spec p { font-size: 8.2pt; line-height: 1.5; margin-top: 0.8mm; }
.tallas { display: flex; gap: 3mm; align-items: baseline; border-top: 0.3mm solid var(--oro);
          border-bottom: 0.3mm solid var(--oro); padding: 2mm 0; margin-bottom: 2mm; font-size: 8.2pt; }

/* separador de sección */
.sep { display: flex; flex-direction: column; justify-content: center; padding-left: 30mm; }
.sep .num { font-family: Playfair; font-style: italic; font-size: 16pt; color: var(--oro); }
.sep h1 { font-size: 38pt; margin-top: 3mm; }
.sep .sub { font-family: Playfair; font-style: italic; font-size: 13pt; color: #C9CCDA; margin-top: 4mm; max-width: 170mm; line-height: 1.5; }

/* modelo de trabajo */
.pilares { display: grid; grid-template-columns: repeat(3, 1fr); gap: 9mm; margin-top: 11mm; }
.pilar { border-top: 0.6mm solid var(--oro); padding-top: 4mm; }
.pilar .n { font-family: Playfair; font-weight: 700; font-size: 34pt; color: var(--oro); line-height: 1; }
.pilar h3 { font-size: 13pt; font-weight: 600; margin-top: 3mm; }
.pilar p { font-size: 10pt; margin-top: 2mm; color: #2B3350; }
.pasos { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6mm; margin-top: 6mm; }
.paso { background: #fff; border: 0.3mm solid var(--linea); padding: 6mm; min-height: 46mm; }
.crema .paso { background: #fff; }
.paso .n { font-family: Playfair; font-style: italic; font-size: 20pt; color: var(--oro); }
.paso h3 { font-size: 10pt; font-weight: 600; letter-spacing: 1pt; text-transform: uppercase; margin-top: 1.5mm; }
.paso p { font-size: 9.6pt; margin-top: 2mm; line-height: 1.55; }
.plazos { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6mm; margin-top: 8mm; }
.plazo { background: var(--navy); color: #fff; padding: 7mm 6mm; min-height: 40mm; }
.plazo .n { font-family: Playfair; font-weight: 700; font-size: 40pt; color: var(--amarillo); line-height: 1; }
.plazo p { font-size: 9.6pt; margin-top: 2.5mm; line-height: 1.5; }
.sub2 { margin-top: 12mm; font-size: 7.6pt; }
.cal { display: grid; grid-template-columns: repeat(5, 1fr); gap: 0; margin-top: 5mm; }
.cal .c { border-left: 0.3mm solid var(--oro); padding: 0 4mm; }
.cal .c:first-child { border-left: 0; padding-left: 0; }
.cal .n { font-family: Playfair; font-style: italic; color: var(--oro); font-size: 17pt; }
.cal h3 { font-size: 10pt; font-weight: 600; letter-spacing: 1pt; text-transform: uppercase; margin-top: 1mm; }
.cal p { font-size: 9.4pt; margin-top: 2mm; line-height: 1.55; }
.calidad { display: grid; grid-template-columns: 52mm 1fr 1fr; gap: 7mm; margin-top: 6mm; align-items: stretch; }
.ocho { background: var(--navy); color: #fff; padding: 6mm; display: flex; flex-direction: column; justify-content: center; }
.ocho .n { font-family: Playfair; font-weight: 700; font-size: 58pt; color: var(--amarillo); line-height: 1; }
.ocho span { font-size: 7.4pt; letter-spacing: 1.6pt; margin-top: 2mm; }
.cq { border-top: 0.3mm solid var(--linea); padding: 3mm 0; }
.cq h3 { font-size: 10.6pt; font-weight: 600; }
.cq p { font-size: 9.2pt; margin-top: 1.2mm; line-height: 1.5; }
.partes { display: grid; grid-template-columns: 1fr 1fr; gap: 10mm; margin-top: 7mm; }
.parte { border: 0.3mm solid var(--linea); background: #fff; padding: 6mm 7mm; }
.parte.osc { background: var(--navy); color: #fff; border-color: var(--navy); }
.parte .etq { font-size: 7.4pt; }
.parte .f { border-top: 0.2mm solid var(--linea); padding: 3.2mm 0; }
.parte.osc .f { border-color: #2C3658; }
.parte h3 { font-size: 10.6pt; font-weight: 600; }
.parte p { font-size: 9.2pt; margin-top: 1.2mm; line-height: 1.5; }

/* cierre */
.cierre { display: grid; grid-template-columns: 1.25fr 1fr; gap: 14mm; margin-top: 12mm; }
.prox { border-bottom: 0.2mm solid #2C3658; padding: 6mm 0; display: grid; grid-template-columns: 14mm 1fr; }
.prox .n { font-family: Playfair; font-weight: 700; font-size: 19pt; color: var(--oro); }
.prox h3 { font-size: 11.4pt; font-weight: 600; }
.prox p { font-size: 9.4pt; color: #C9CCDA; margin-top: 1.2mm; line-height: 1.5; }
.contacto { border: 0.3mm solid var(--oro); padding: 14mm 8mm; text-align: center; align-self: center; }
.contacto .lema { font-family: Playfair; font-style: italic; font-size: 16pt; }
.contacto .raya { width: 30mm; height: 0.3mm; background: var(--oro); margin: 6mm auto; }
.contacto .nom { font-family: Playfair; font-weight: 700; font-size: 17pt; }
.contacto .dat { font-size: 8.8pt; color: #C9CCDA; margin-top: 1.6mm; line-height: 1.7; }
.contacto img { height: 9mm; margin-top: 7mm; }
"""


def e(t):
    return escape(t, quote=True)


class Doc:
    def __init__(self):
        self.paginas = []

    def pagina(self, cuerpo, clase="", pie=True, marco=True):
        n = len(self.paginas) + 1
        claro = "navy" not in clase
        logo = REC / ("playmaker_logo_horizontal_navy.png" if claro else "playmaker_logo_horizontal_blanco.png")
        p = (f'<div class="pie"><span>{e(PIE)}</span><img src="{logo.as_uri()}"><span>{n:02d}</span></div>'
             if pie else "")
        m = '<div class="marco"></div>' if marco else ""
        self.paginas.append(f'<section class="pag {clase}">{m}{cuerpo}{p}</section>')


def cab(izq, der):
    return f'<div class="cab"><span>{izq}</span><span class="der">{der}</span></div>'


def construir(completa=False):
    d = Doc()
    fichas = [f for f in FICHAS if (IMG / f"{f[1]}.jpg").exists()]
    faltan = [f[1] for f in FICHAS if f not in fichas]
    if faltan:
        print("Sin render todavía, quedan fuera:", ", ".join(faltan))
    secciones = list(dict.fromkeys(s for s, *_ in fichas))
    codigos = {f[1]: f"UC-{i:02d}" for i, f in enumerate(fichas, 1)}

    # 1. portada
    foto = (DIR / "img" / "portada.jpg").as_uri()  # panel de detalle del render 01 (x 1090 a 1536)
    barra = "".join(f'<i style="background:{c}"></i>' for c in ("#0B3D9E", "#FFFFFF", "#F2C31B"))
    d.pagina(f"""
      <div class="txt">
        <img class="logo" src="{(REC / 'playmaker_logo_blanco.png').as_uri()}">
        <div class="etq tipo">{'Propuesta de indumentaria deportiva' if completa else 'Catálogo de indumentaria deportiva'}</div>
        <h1>Pontificia Universidad<br>Católica de Chile</h1>
        <div class="sub">Selecciones deportivas, temporada 2027</div>
        <div class="barra">{barra}</div>
        <div class="firma">
          <div class="etq">Presentada por</div>
          <div class="nom">Sean Duarte</div>
          <div class="dat">CEO, Playmaker SpA<br>{e(CONTACTO)}<br>{e(FECHA)}</div>
        </div>
      </div>
      <div class="foto" style="background-image:url('{foto}')"></div>""",
             clase="navy portada", pie=False, marco=False)

    # 2. sobre esta propuesta
    paleta = "".join(f'<div><i style="background:{c}"></i><span>{n} {c}</span></div>'
                     for n, c in (("Azul UC", "#0B3D9E"), ("Blanco", "#FFFFFF"), ("Amarillo", "#F2C31B")))
    crit = [("Identidad", "Sigla UC, escudo de la universidad en la manga, Santander como auspiciador e "
                          "isotipo Playmaker en todas las prendas."),
            ("Impresión", "Sublimación total en las prendas de juego: el diseño no se despega, no se agrieta "
                          "ni pierde color con el uso o el lavado."),
            ("Tallaje", "Curva completa de XXS a XXXXL, con moldes de hombre y de mujer según la prenda."),
            ("Producción", "Fabricación en planta propia en Santiago, con control directo de diseño, "
                           "sublimación, corte y confección."),
            ("Compra", "Preventa en línea por selección, con plazos de entrega definidos desde el inicio.")]
    if not completa:
        crit = crit[:-1]
    filas = "".join(f'<div class="fila"><b>{a}</b><span>{e(b)}</span></div>' for a, b in crit)
    d.pagina(f"""{cab('Sección 01', 'Alcance de la propuesta')}
      <h1>Sobre esta propuesta</h1>
      <div class="dos">
        <div>
          <p>Playmaker presenta la propuesta gráfica de indumentaria para las selecciones deportivas de la
          Pontificia Universidad Católica de Chile, temporada 2027. El documento reúne {len(fichas)} diseños para
          {len(secciones) - 1} disciplinas y la línea de presentación y abrigo, desarrollados sobre la identidad
          visual de la universidad: azul, blanco y amarillo, con el auspicio de Santander.</p>
          <p>Cada diseño se presenta en su ficha, con vista frontal, espalda y detalles.{TXT_COMERCIAL if completa else ""}</p>
          <div class="etq" style="margin-top:7mm">Paleta UC</div>
          <div class="paleta">{paleta}</div>
        </div>
        <div>
          <div class="criterios"><div class="etq" style="margin-bottom:2mm">Criterios comunes a toda la línea</div>{filas}</div>
          <div class="nota"><div class="etq">Nota</div>
          <p>Los colores finales se confirman con muestra física de tela antes de producir, y la ubicación
          definitiva de escudos y auspiciadores se ajusta según lo que indique la universidad.</p></div>
        </div>
      </div>""", clase="crema")

    # 3. catálogo
    grupos = ""
    pag_ficha = {}
    pag = 4  # portada, sobre la propuesta y catálogo; luego las fichas
    for s in secciones:
        items = ""
        for sec, img, tit, *_ in fichas:
            if sec != s:
                continue
            pag_ficha[img] = pag
            items += (f'<div class="item"><span class="cod">{codigos[img]}</span><span>{e(tit)}</span>'
                      f'<span class="fic">pág. {pag:02d}</span></div>')
            pag += 1
        grupos += f'<div class="grupo"><span class="etq">{e(s)}</span>{items}</div>'
    pag_modelo = pag
    d.pagina(f"""{cab('Sección 02', 'Índice de la colección')}
      <h1>Colección UC 2027</h1>
      <div class="bajada">{len(fichas)} diseños en {len(secciones)} líneas. Cada uno tiene su ficha en las
      páginas siguientes{f"; el modelo de trabajo parte en la página {pag_modelo:02d}" if completa else ""}.</div>
      <div class="cols">{grupos}</div>""")

    # 4. fichas, en el orden del índice
    for s in secciones:
        for sec, img, tit, baj, specs in (f for f in fichas if f[0] == s):
            ruta = IMG / f"{img}.jpg"
            w, h = Image.open(ruta).size
            orient = "h" if w >= h else "v"
            sp = "".join(f'<div class="spec"><div class="etq">{e(a)}</div><p>{e(b)}</p></div>' for a, b in specs)
            n = codigos[img]
            d.pagina(f"""{cab(f'Ficha {n[3:]} &nbsp; {e(sec)}', n)}
              <h1 style="font-size:20pt;margin-top:3.5mm">{e(tit)}</h1>
              <div class="bajada">{e(baj)}</div>
              <div class="ficha {orient}">
                <div class="render"><img src="{ruta.as_uri()}"></div>
                <div class="specs"><div class="tallas"><span class="etq">Tallas</span><span>XXS a XXXXL</span></div>{sp}</div>
              </div>""")

    if not completa:  # cierre del catálogo, sin detalle comercial
        sig = [("Revisión de la colección", "La universidad revisa las fichas y define qué prendas tendrá cada selección."),
               ("Ajustes de diseño", "Ajustamos colores, aplicaciones y ubicación de escudos y auspiciadores."),
               ("Muestras físicas", "Entregamos muestras de tela y color para aprobar antes de producir.")]
        prox = "".join(f'<div class="prox"><div class="n">{i:02d}</div><div><h3>{a}</h3><p>{e(b)}</p></div></div>'
                       for i, (a, b) in enumerate(sig, 1))
        d.pagina(f"""{cab('Siguientes pasos', 'Colección UC 2027')}
          <h1>De la colección a la cancha</h1>
          <div class="cierre">
            <div>{prox}</div>
            <div class="contacto">
              <div class="lema">Hecho en Chile para las selecciones UC</div>
              <div class="raya"></div>
              <div class="nom">Sean Duarte</div>
              <div class="dat">CEO, Playmaker SpA<br>{e(CONTACTO)}</div>
              <img src="{(REC / 'playmaker_logo_horizontal_blanco.png').as_uri()}">
            </div>
          </div>""", clase="navy")
        return guardar(d, pag_ficha)

    # 5. modelo de trabajo
    d.pagina(f"""<div class="sep" style="height:180mm">
        <div class="num">Modelo de trabajo</div><h1>Calidad, plazos<br>definidos y preventa</h1>
        <div class="sub">Cada selección sabe desde el inicio qué recibe, cuándo lo recibe y cómo se compra,
        sin que la universidad adelante fondos ni gestione cobranzas.</div></div>""", clase="navy")

    pil = [("01", "Calidad controlada", "Muestra aprobada antes de producir y control en cada etapa del proceso."),
           ("02", "Plazos definidos", "Cada selección conoce su fecha de entrega desde el inicio de la preventa."),
           ("03", "Preventa en línea", "Cada deportista compra y paga lo suyo, sin que la universidad adelante fondos.")]
    pilares = "".join(f'<div class="pilar"><div class="n">{a}</div><h3>{b}</h3><p>{e(c)}</p></div>' for a, b, c in pil)
    pasos = "".join(f'<div class="paso"><div class="n">{i:02d}</div><h3>{a}</h3><p>{e(b)}</p></div>'
                    for i, (a, b) in enumerate(PASOS_PREVENTA, 1))
    d.pagina(f"""{cab('Sección 03', 'Modelo de trabajo')}
      <h1>Cómo funciona la preventa</h1>
      <div class="bajada">Un enlace por selección, cobro en línea y entrega en la fecha comprometida</div>
      <div class="pilares">{pilares}</div>
      <div class="pasos" style="margin-top:13mm">{pasos}</div>""", clase="crema")

    plazos = "".join(f'<div class="plazo"><div class="n">{a}</div><p>{e(b)}</p></div>' for a, b in PLAZOS)
    cal = "".join(f'<div class="c"><div class="n">{i:02d}</div><h3>{a}</h3><p>{e(b)}</p></div>'
                  for i, (a, b) in enumerate(CALENDARIO, 1))
    d.pagina(f"""{cab('Sección 03', 'Plazos definidos')}
      <h1>Sabes cuándo llega cada pedido</h1>
      <p style="margin-top:4mm;max-width:240mm;font-size:10pt">Al cerrar cada preventa, nuestro sistema de planificación calcula
      la fecha de entrega en días hábiles, etapa por etapa, y se la informamos a la selección. Las fechas se fijan
      según el calendario de competencia de cada disciplina. Las reposiciones y pedidos adicionales también tienen
      plazo, según la cantidad de prendas.</p>
      <div class="plazos">{plazos}</div>
      <div class="etq sub2">Calendario de la temporada</div>
      <div class="cal">{cal}</div>""")

    cq = "".join(f'<div class="cq"><h3>{a}</h3><p>{e(b)}</p></div>' for a, b in CALIDAD)
    mitad = len(CALIDAD) // 2
    cq1 = "".join(f'<div class="cq"><h3>{a}</h3><p>{e(b)}</p></div>' for a, b in CALIDAD[:mitad])
    cq2 = "".join(f'<div class="cq"><h3>{a}</h3><p>{e(b)}</p></div>' for a, b in CALIDAD[mitad:])
    del cq
    pm = "".join(f'<div class="f"><h3>{a}</h3><p>{e(b)}</p></div>' for a, b in APORTE_PM)
    uc = "".join(f'<div class="f"><h3>{a}</h3><p>{e(b)}</p></div>' for a, b in APORTE_UC)
    d.pagina(f"""{cab('Sección 03', 'Calidad y compromisos')}
      <h1>Calidad controlada en cada pedido</h1>
      <div class="calidad">
        <div class="ocho"><div class="n">8</div><span>ETAPAS CONTROLADAS</span></div>
        <div>{cq1}</div><div>{cq2}</div>
      </div>
      <div class="etq" style="margin-top:8mm">Lo que aporta cada parte</div>
      <div class="partes" style="margin-top:3mm">
        <div class="parte osc"><div class="etq">Playmaker</div>{pm}</div>
        <div class="parte"><div class="etq">La universidad</div>{uc}</div>
      </div>""", clase="crema")

    # 6. cierre
    prox = "".join(f'<div class="prox"><div class="n">{i:02d}</div><div><h3>{a}</h3><p>{e(b)}</p></div></div>'
                   for i, (a, b) in enumerate(PROXIMOS, 1))
    d.pagina(f"""{cab('Próximos pasos', 'De la propuesta a la competencia')}
      <h1>De la propuesta a la competencia</h1>
      <div class="cierre">
        <div>{prox}</div>
        <div class="contacto">
          <div class="lema">Hecho en Chile para las selecciones UC</div>
          <div class="raya"></div>
          <div class="nom">Sean Duarte</div>
          <div class="dat">CEO, Playmaker SpA<br>{e(CONTACTO)}</div>
          <img src="{(REC / 'playmaker_logo_horizontal_blanco.png').as_uri()}">
        </div>
      </div>""", clase="navy")

    return guardar(d, pag_ficha)


def guardar(d, pag_ficha):
    css = CSS.replace("{rec}", REC.as_uri())
    HTML.write_text(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Colección UC 2027</title>'
                    f'<style>{css}</style></head><body>{"".join(d.paginas)}</body></html>', encoding="utf-8")
    return len(d.paginas), pag_ficha


if __name__ == "__main__":
    import sys
    completa = "--completa" in sys.argv
    salida = PDF if completa else PDF_CATALOGO
    n, _ = construir(completa)
    subprocess.run(["bash", str(RAIZ / "html_a_pdf.sh"), str(HTML), str(salida)], check=True)
    print(f"OK  {salida.name}: {n} páginas")
