import re, sys
from xml.sax.saxutils import escape
D = sys.argv[1]
P = f"{D}/ppt/presentation.xml"
x = open(P, encoding="utf-8").read()
ids = re.findall(r'<p:sldId id="\d+" r:id="rId\d+"/>', x)
por_id = {re.search(r'id="(\d+)"', s).group(1): s for s in ids}
orden = [str(i) for i in range(256, 267)] + [str(i) for i in range(270, 276)] + ["267", "268", "269"]
assert set(orden) == set(por_id), (orden, list(por_id))
nuevo = "<p:sldIdLst>" + "".join(por_id[i] for i in orden) + "</p:sldIdLst>"
x = re.sub(r"<p:sldIdLst>.*?</p:sldIdLst>", nuevo, x, flags=re.S)
open(P, "w", encoding="utf-8").write(x)

# archivo de cada posición
rels = open(f"{D}/ppt/_rels/presentation.xml.rels", encoding="utf-8").read()
rid_arch = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="slides/(slide\d+\.xml)"', rels))
rid_arch.update({a: b for b, a in re.findall(r'Target="slides/(slide\d+\.xml)"[^>]*Id="(rId\d+)"', rels)})
posicion = {}
for i, sid in enumerate(orden, start=1):
    rid = re.search(r'r:id="(rId\d+)"', por_id[sid]).group(1)
    posicion[rid_arch[rid]] = i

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
 "slide15.xml": {0: "MODELO COMERCIAL", 1: "UN CONVENIO POR TEMPORADA PARA TODO EL CLUB",
                 3: "Precios preferentes para el primer equipo y las categorías.",
                 5: "Canje para los primeros equipos, según el volumen del club.",
                 7: "Tienda oficial para socios, con un royalty a favor del club."},
 "slide16.xml": {0: "TRES PRECIOS", 1: "UN PRECIO PARA CADA COMPRADOR",
                 3: "PRECIO PÚBLICO", 4: "Socios e hinchas en la tienda oficial. Es la base de los otros precios.",
                 6: "PRIMER EQUIPO", 7: "Compras de los jugadores fuera del canje, con un 20% bajo el precio público.",
                 9: "CATEGORÍAS", 10: "Compra única de cada categoría o rama, con un 15% bajo el precio público.",
                 12: "PRECIOS FIJOS", 13: "Precios con IVA incluido, fijos durante toda la temporada del convenio."},
 "slide17.xml": {0: "PRIMEROS EQUIPOS", 1: "CANJE SEGÚN EL VOLUMEN DEL CLUB",
                 2: "Los primeros equipos reciben su indumentaria sin costo, valorizada a precio público. El canje se "
                    "gana con las compras de las categorías: mientras más compra el club, mayor es el porcentaje de canje.",
                 3: "Meta: $1 de canje por cada $4 de compras. El canje se entrega en proporción a lo que pagan las categorías.",
                 4: "15%", 5: "de canje con compras de las categorías hasta $15 millones",
                 6: "20%", 7: "de canje con compras desde $15 millones",
                 8: "25%", 9: "de canje con compras desde $25 millones"},
 "slide18.xml": {0: "TIENDA OFICIAL", 1: "LA TIENDA DEL CLUB, SIN COSTO NI OPERACIÓN",
                 2: "12%", 3: "ROYALTY PARA EL CLUB",
                 4: "PREVENTA EN LÍNEA", 5: "Cada socio compra y paga en playmaker.cl, en ventanas de preventa.",
                 6: "DESPACHO A DOMICILIO", 7: "Playmaker envía a cada comprador; el envío lo paga quien compra.",
                 8: "EN DINERO O EN COMPRAS", 9: "El royalty se cobra en dinero, o en compras con un 20% adicional.",
                 10: "NO CUENTA PARA EL CANJE", 11: "Se calcula sobre la venta neta y vale por la temporada."},
 "slide19.xml": {0: "CALENDARIO Y PAGOS", 1: "PLAZOS CLAROS PARA CADA RAMA",
                 3: "CONVENIO", 4: "Firmamos el convenio de la temporada para todas las ramas.",
                 6: "CANTIDADES", 7: "Cada rama confirma sus jugadores y recibe su orden de compra.",
                 9: "DISEÑO", 10: "El club aprueba el diseño madre y sus aplicaciones.",
                 12: "PAGO", 13: "Cada categoría hace un pago único por el total de su ropa.",
                 15: "ENTREGA", 16: "Producimos y entregamos cada rama antes de su primer partido."},
 "slide20.xml": {0: "EL CONVENIO", 1: "LO QUE APORTA CADA PARTE",
                 2: "PLAYMAKER", 3: "Indumentaria y canje",
                 4: "Diseño exclusivo, producción propia y canje para los primeros equipos.",
                 5: "Tienda oficial", 6: "Preventa en línea, despacho a domicilio y royalty para el club.",
                 7: "Servicio en la temporada", 8: "Reposiciones en 5 a 15 días hábiles y garantía de fabricación.",
                 9: "EL CLUB", 10: "Exclusividad", 11: "Playmaker es el proveedor oficial de las ramas del convenio.",
                 12: "Compra de sus categorías", 13: "Cada categoría compra su indumentaria con un pago único.",
                 14: "Imagen y difusión", 15: "Fotos, publicaciones y eventos; la tienda se difunde a los socios."},
 "slide14.xml": {3: "Sean Duarte  |  ", 4: "CEO", 5: "+56 9 3928 3323  |  sduarte@playmaker.cl",
                 6: "www.playmaker.cl  |  [@instagram]"},
}
for arch, nv in NUEVOS.items():
    textos(arch, nv)

# número de página: último texto numérico de cada lámina de contenido
for arch, pos in posicion.items():
    p = f"{D}/ppt/slides/{arch}"
    s = open(p, encoding="utf-8").read()
    ts = list(re.finditer(r"<a:t>(\d+)</a:t>", s))
    todos = re.findall(r"<a:t>[^<]*</a:t>", s)
    if ts and todos and todos[-1] == ts[-1].group(0):
        m = ts[-1]
        s = s[:m.start()] + f"<a:t>{pos}</a:t>" + s[m.end():]
        open(p, "w", encoding="utf-8").write(s)

# separadores: sin "·" ni "—"
import glob
for p in glob.glob(f"{D}/ppt/slides/*.xml") + glob.glob(f"{D}/ppt/slideLayouts/*.xml"):
    s = open(p, encoding="utf-8").read()
    s2 = (s.replace("Playmaker · Un club, una familia", "Playmaker | Un club, una familia")
           .replace("PLAYMAKER  ·  ", "PLAYMAKER  |  ")
           .replace("Camiseta y falda · ficha de tallas", "Camiseta y falda, ficha de tallas")
           .replace("<a:t>— [Nombre, cargo, club]</a:t>", "<a:t>| [Nombre, cargo, club]</a:t>"))
    if s2 != s:
        open(p, "w", encoding="utf-8").write(s2)
print("posiciones:", sorted(posicion.items(), key=lambda t: t[1]))
