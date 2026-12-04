import re, sys
from xml.sax.saxutils import escape
D = sys.argv[1]

def textos(arch, nuevos):
    p = f"{D}/ppt/slides/{arch}"
    s = open(p, encoding="utf-8").read()
    partes = re.split(r"(<a:t>[^<]*</a:t>)", s)
    k = 0
    for j, parte in enumerate(partes):
        if parte.startswith("<a:t>"):
            if k in nuevos:
                partes[j] = "<a:t>" + escape(nuevos[k]) + "</a:t>"
            k += 1
    open(p, "w", encoding="utf-8").write("".join(partes))

NUEVOS = {
 "slide15.xml": {0: "NUESTRA FORMA DE TRABAJAR", 1: "CALIDAD, PLAZOS DEFINIDOS Y PREVENTA",
                 3: "Calidad controlada en cada etapa, con muestra aprobada antes de producir.",
                 5: "Plazos definidos: cada rama conoce su fecha de entrega desde el inicio.",
                 7: "Preventa en línea: cada familia compra y paga lo suyo, sin que el club adelante fondos."},
 "slide16.xml": {0: "PREVENTA", 1: "CÓMO FUNCIONA LA PREVENTA",
                 3: "APERTURA", 4: "Cada rama abre su preventa con un enlace propio y una fecha de cierre.",
                 6: "COMPRA EN LÍNEA", 7: "Cada jugador elige prendas, talla, nombre y número, y paga en línea.",
                 9: "PRODUCCIÓN", 10: "Al cierre, el pedido completo pasa a producción, sin planillas ni cobranzas.",
                 12: "ENTREGA", 13: "En la fecha comprometida: por rama en el club o con despacho a domicilio."},
 "slide17.xml": {0: "PLAZOS DEFINIDOS", 1: "SABES CUÁNDO LLEGA CADA PEDIDO",
                 2: "Al cerrar cada preventa, nuestro sistema de planificación calcula la fecha de entrega en días "
                    "hábiles, etapa por etapa, y se la informamos a la rama. Las fechas se fijan según el calendario "
                    "de competencia de cada rama.",
                 3: "Las reposiciones y pedidos adicionales también tienen plazo, según la cantidad de prendas.",
                 4: "30", 5: "días hábiles como máximo, desde el cierre de la preventa hasta la entrega",
                 6: "5", 7: "días hábiles para reposiciones de hasta 10 prendas",
                 8: "15", 9: "días hábiles para reposiciones de más de 20 prendas"},
 "slide18.xml": {0: "CALIDAD", 1: "CALIDAD CONTROLADA EN CADA PEDIDO",
                 2: "8", 3: "ETAPAS CONTROLADAS",
                 4: "MUESTRA ANTES DE PRODUCIR", 5: "Cada rama aprueba el diseño y la muestra física de tela y color.",
                 6: "SUBLIMACIÓN DURADERA", 7: "El diseño no se despega, no se agrieta ni pierde color con el lavado.",
                 8: "REPROCESOS MEDIDOS", 9: "Medimos cada mes los reprocesos y defectos, con metas para bajarlos.",
                 10: "GARANTÍA DE FABRICACIÓN", 11: "Reponemos sin costo las prendas con defectos de fabricación."},
 "slide19.xml": {0: "CALENDARIO DE LA TEMPORADA", 1: "PLAZOS CLAROS PARA CADA RAMA",
                 3: "CATASTRO", 4: "Cada rama informa sus categorías, jugadores y fecha de inicio.",
                 6: "DISEÑO", 7: "El club aprueba el diseño madre y la muestra de cada prenda.",
                 9: "PREVENTA", 10: "Cada rama abre su preventa con fecha de apertura y de cierre.",
                 12: "PRODUCCIÓN", 13: "Al cierre, producimos con fecha de entrega comprometida.",
                 15: "ENTREGA", 16: "Entregamos cada rama antes de su primer partido."},
 "slide20.xml": {0: "EL ACUERDO", 1: "LO QUE APORTA CADA PARTE",
                 2: "PLAYMAKER", 3: "Calidad y diseño",
                 4: "Diseño madre, muestra aprobada y producción controlada en cada etapa.",
                 5: "Plazos comprometidos", 6: "Fecha de entrega por rama y reposiciones en 5 a 15 días hábiles.",
                 7: "Preventa operada", 8: "Enlace por rama, cobro en línea, producción y entrega.",
                 9: "EL CLUB", 10: "Un coordinador", 11: "Una persona del club y un delegado por rama como contacto.",
                 12: "Difusión", 13: "Comparte cada preventa con sus socios y familias.",
                 14: "Calendario", 15: "Informa las fechas de cada rama y aprueba los diseños a tiempo."},
}
for arch, nv in NUEVOS.items():
    textos(arch, nv)

p = f"{D}/ppt/presentation.xml"
x = open(p, encoding="utf-8").read()
x = x.replace('<p14:section name="Modelo comercial"', '<p14:section name="Calidad, plazos y preventa"')
open(p, "w", encoding="utf-8").write(x)
print("ok")
