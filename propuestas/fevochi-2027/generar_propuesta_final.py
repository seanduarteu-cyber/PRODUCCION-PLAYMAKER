"""Propuesta final a la FEVOCHI 2027-2028: respuesta a su contrapropuesta del 23 de diciembre de 2026 y a su carta
complementaria (compra directa de las series menores y juveniles).

Uso:
    python3 propuestas/fevochi-2027/generar_propuesta_final.py

Parte de la planilla de valorización corregida (privado/Valorizacion_Ropa_Selecciones_FEVOCHI_2027.xlsm, que no va al
repositorio; si no está, usa la del repositorio) y aplica lo acordado para la propuesta final:
  - Canje único para las dos temporadas del convenio.
  - Selecciones adultas: canje del 100% de 11 prendas por deportista (3 camisetas o tops, 2 shorts, calzas o bikinis,
    2 poleras de presentación, 3 poleras de entrenamiento y 1 buzo).
  - Directorio (5) y equipo administrativo (8): canje de 2 poleras de presentación y 1 polerón institucional.
  - Series menores y juveniles: compra a precio federación (15%, y 20% en poleras de entrenamiento).
  - Cuerpos técnicos (20 de piso y 8 de playa): canje de las 3 poleras de presentación; el buzo, las 3 poleras de
    entrenamiento y los 3 shorts se compran en cada temporada a precio federación.
  - Comisión de 5% sobre ventas gestionadas por la federación, árbitros a precio federación y hasta $1.000.000 al año
    en prendas para actividades de la federación.
Crea propuesta_final_fevochi.html y final/Playmaker_FEVOCHI_Propuesta_Final_2027-2028.pdf. Solo precios: sin costos.
"""

import subprocess
from pathlib import Path

import openpyxl

import generar_pdf as g

DIR = Path(__file__).parent
PLANILLA = DIR / "privado" / "Valorizacion_Ropa_Selecciones_FEVOCHI_2027.xlsm"
if not PLANILLA.exists():
    PLANILLA = DIR / "Valorizacion_Ropa_Selecciones_FEVOCHI_2027.xlsm"
HTML = DIR / "propuesta_final_fevochi.html"
PDF = DIR / "final" / "Playmaker_FEVOCHI_Propuesta_Final_2027-2028.pdf"
FECHA = "Santiago, 28 de diciembre de 2026"

POLERON = ("Polerón institucional", 25900)  # precio general con IVA del polerón canguro Playmaker
ADULTOS_POR = {"Short de juego piso": 2, "Calza de juego piso": 2, "Short de juego playa": 2,
               "Bikini de juego playa": 2, "Polera de presentación": 2}
DIRECTORIO = [("Directorio", 5), ("Equipo administrativo", 8)]
COMISION, TOPE_ACTIVIDADES = 0.05, 1000000
CT_CANJE = "Polera de presentación"  # única prenda de los cuerpos técnicos que va en canje; el resto, a precio federación

pesos, num, pct, pie, cab = g.pesos, g.num, g.pct, g.pie, g.cab


def item(prenda, colores, por, personas, general, precio, canje):
    return {"prenda": prenda, "colores": colores or "", "por": por, "unidades": por * personas, "general": general,
            "precio": precio, "canje": canje}


def datos():
    wb = openpyxl.load_workbook(PLANILLA, data_only=True)
    if wb["RESUMEN"]["G6"].value is None:
        g.PLANILLA = PLANILLA
        wb = g.libro()
    precios, _resumen, _total, _por_prenda, se, ct = g.leer(wb)
    selecciones = []  # [(título, [(categoría, personas, canje, [items])])]
    for titulo, cats in se:
        bloques = []
        for cat, filas, _sub in cats:
            canje = all(f["canje"] == "SÍ" for f in filas)
            personas = next(int(f["unidades"] / f["por"]) for f in filas if f["por"])
            items = []
            for f in filas:
                por = ADULTOS_POR.get(f["prenda"], f["por"]) if canje else f["por"]
                colores = f["colores"] if por == f["por"] else "Por confirmar"
                items.append(item(f["prenda"], colores, por, personas, f["publico"],
                                  f["publico"] if canje else f["federacion"], canje))
            bloques.append((cat, personas, canje, items))
        selecciones.append((titulo, bloques))
    cuerpos = []
    for titulo, cats in ct:
        filas = [f for _c, fs, _s in cats for f in fs]
        personas = filas[0]["personas"]
        items = []
        for f in filas:
            canje = f["prenda"] == CT_CANJE
            items.append(item(f["prenda"], "Por confirmar" if canje else "", f["por"], personas, f["publico"],
                              f["publico"] if canje else f["federacion"], canje))
        cuerpos.append((titulo.replace("CUERPO TÉCNICO ", "").capitalize(), personas, None, items))
    pres = next(p for p in precios if p["prenda"] == "Polera de presentación")["publico"]
    directorio = [(nombre, n, True, [item("Polera de presentación", "Por confirmar", 2, n, pres, pres, True),
                                     item(POLERON[0], "Por confirmar", 1, n, POLERON[1], POLERON[1], True)])
                  for nombre, n in DIRECTORIO]
    return precios, selecciones, cuerpos, directorio


def sumas(bloques):
    unidades = sum(i["unidades"] for b in bloques for i in b[3])
    canje = sum(i["unidades"] * i["general"] for b in bloques for i in b[3] if i["canje"])
    compra = sum(i["unidades"] * i["precio"] for b in bloques for i in b[3] if not i["canje"])
    general_compra = sum(i["unidades"] * i["general"] for b in bloques for i in b[3] if not i["canje"])
    personas = sum(b[1] for b in bloques)
    return {"personas": personas, "unidades": unidades, "canje": canje, "compra": compra,
            "ahorro": general_compra - compra}


def tabla_detalle(bloques, persona, rotulos=True):
    filas = []
    for cat, _personas, canje, items in bloques:
        if rotulos:
            filas.append(f'<tr class="sec"><td colspan="7">{(cat + (" (canje único)" if canje else "")).upper()}</td></tr>')
        for i in items:
            filas.append(
                f'<tr><td>{i["prenda"]}</td><td>{i["colores"]}</td><td class="n">{num(i["por"])}</td>'
                f'<td class="n">{num(i["unidades"])}</td><td class="n">{pesos(i["precio"])}</td>'
                f'<td class="canje">{pesos(i["unidades"] * i["general"]) if i["canje"] else ""}</td>'
                f'<td class="n b">{"" if i["canje"] else pesos(i["unidades"] * i["precio"])}</td></tr>')
        s = sumas([(cat, _personas, canje, items)])
        filas.append(f'<tr class="sub"><td colspan="3">{"Total " + cat if rotulos else "Total"}</td>'
                     f'<td class="n">{num(s["unidades"])}</td><td></td>'
                     f'<td class="canje">{pesos(s["canje"]) if s["canje"] else ""}</td>'
                     f'<td class="n">{pesos(s["compra"]) if s["compra"] else ""}</td></tr>')
    return (f'<table class="tabla val det"><colgroup><col class="p"><col class="c"><col class="x"><col class="u">'
            f'<col class="m"><col class="m"><col class="m"></colgroup><tr><th>PRENDA</th><th>COLORES</th>'
            f'<th class="n">POR {persona.upper()}</th><th class="n">UNIDADES</th><th class="n">PRECIO UNITARIO</th>'
            f'<th class="n">VALOR CANJE</th><th class="n">VALOR COMPRA</th></tr>{"".join(filas)}</table>')


CSS_EXTRA = """
table.resp { table-layout: fixed; }
table.resp th:nth-child(1) { width: 22%; } table.resp th:nth-child(2) { width: 37%; } table.resp th:nth-child(3) { width: 41%; }
table.resp td { font-size: 7.9pt; padding: 6px 8px; line-height: 1.4; }
table.resp td:first-child { font-weight: 600; color: var(--navy); }
table.resp td.ok { color: var(--navy); }
table.resp td b { color: var(--oro); font-weight: 600; }
.cond h2 { margin-top: 13px; }
.cond ul.puntos li { font-size: 8.1pt; margin-bottom: 4px; }
.cond .intro { font-size: 8.6pt; margin-top: 8px; }
table.det col.p { width: 31%; } table.det col.x { width: 10%; }
table.det th { letter-spacing: 0.6px; }
table.precios { table-layout: fixed; } table.precios th:first-child { width: 25%; }
table.tabla.precios th, table.tabla.precios th.n { white-space: normal; line-height: 1.3; vertical-align: bottom; letter-spacing: 0.8px; }
"""


def main():
    precios, selecciones, cuerpos, directorio = datos()
    adultos = [b for _t, bs in selecciones for b in bs if b[2]]
    menores = [b for _t, bs in selecciones for b in bs if not b[2]]
    s_ad, s_dir, s_men = sumas(adultos), sumas(directorio), sumas(menores)
    todo = sumas(adultos + directorio + menores + cuerpos)
    canje, compra = todo["canje"], todo["compra"]
    ahorro_conv, compra_conv = 2 * todo["ahorro"], 2 * compra
    beneficio = canje + ahorro_conv  # canje único para el convenio más el descuento de dos temporadas de compras
    todos = adultos + directorio + menores + cuerpos
    u_canje = sum(i["unidades"] for b in todos for i in b[3] if i["canje"])
    u_compra = sum(i["unidades"] for b in todos for i in b[3] if not i["canje"])
    parte = lambda bs, cj: [(b[0], b[1], cj, [i for i in b[3] if i["canje"] == cj]) for b in bs]
    ct_canje, ct_compra = parte(cuerpos, True), parte(cuerpos, False)
    s_ctc, s_ctv = sumas(ct_canje), sumas(ct_compra)
    neto = round(compra / 1.19)
    paginas = []

    # 1. portada
    paginas.append(f"""<section class="page portada">
  <div class="logos"><img class="pm" src="../_recursos/playmaker_logo_horizontal_blanco.png" alt="Playmaker"><i></i>
    <img class="fev" src="logo_fevochi.png" alt="Federación de Vóleibol de Chile"></div>
  <div class="kicker">PROPUESTA FINAL 2027-2028</div>
  <h1>Selecciones Nacionales<br>de Vóleibol</h1>
  <p class="sub">Respuesta a la contrapropuesta de la Federación de Vóleibol de Chile del 23 de diciembre de 2026 y a su carta complementaria</p>
  <div class="regla"></div>
  <div class="ligas"><div><b>{num(u_canje)}</b><span>prendas en canje único</span></div><div><b>{num(u_compra)}</b><span>prendas de compra por temporada</span></div><div><b>{pesos(beneficio)}</b><span>beneficio del convenio</span></div></div>
  <div class="firma"><small>PRESENTADA POR</small><b>Sean Duarte</b><span>Gerente General, Playmaker SpA</span><span>sduarte@playmaker.cl, +56 9 3928 3323</span><span>{FECHA}</span></div>
  {pie(1)}
</section>""")

    # 2. respuesta punto por punto
    resp = [
        ("Selecciones adultas", "Canje del 100%: 3 camisetas, 2 shorts o calzas, 2 poleras de presentación, 3 poleras "
         "de entrenamiento y 1 buzo por deportista.",
         f"<b>Aceptado,</b> en un canje único para las dos temporadas: esas 11 prendas para las 4 selecciones adultas, "
         f"{num(s_ad['personas'])} deportistas y {num(s_ad['unidades'])} prendas."),
        ("Directorio y equipo administrativo", "2 poleras de presentación y 1 polerón institucional por persona, para "
         f"{num(s_dir['personas'])} personas.", f"<b>Aceptado,</b> dentro del canje único: {num(s_dir['unidades'])} prendas."),
        ("Selecciones menores y juveniles", "Compra directa a valores preferenciales (carta complementaria).",
         "<b>Precio federación:</b> 15% de descuento sobre el precio general, y 20% en poleras de entrenamiento."),
        ("Cuerpos técnicos", "Canje del 100%: 3 poleras de entrenamiento, 3 de presentación, 3 shorts y 1 buzo por "
         "persona.", f"<b>Canje de las 3 poleras de presentación</b> por persona, dentro del canje único "
         f"({num(s_ctc['unidades'])} prendas). El buzo, las poleras de entrenamiento y los shorts se compran en cada "
         "temporada a <b>precio federación</b>."),
        ("Comisión sobre ventas", "8% sobre las ventas en asociaciones, clubes afiliados y tiendas en eventos de la "
         "federación.", f"<b>{pct(COMISION)} sobre la venta neta</b> de las ventas nuevas que gestione la federación "
         f"desde la firma del convenio. No incluye las compras de las series menores y juveniles (página {6 + len(selecciones)})."),
        ("Árbitros federados", "50% de descuento en su indumentaria oficial.",
         "<b>Precio federación:</b> 15% de descuento, y 20% en poleras de entrenamiento."),
        ("Actividades de la federación", "Participación en eventos solidarios, ayuda a deportistas y otras actividades.",
         f"<b>Hasta {pesos(TOPE_ACTIVIDADES)} al año</b> en prendas, valorizadas a precio general."),
        ("Vigencia", "Dos años, de enero de 2027 al 1 de enero de 2029.", "<b>Aceptado:</b> temporadas 2027 y 2028, con un canje único para todo el convenio."),
    ]
    filas = "".join(f'<tr><td>{a}</td><td>{b}</td><td class="ok">{c}</td></tr>' for a, b, c in resp)
    paginas.append(f"""<section class="page">
  {cab("RESPUESTA A LA CONTRAPROPUESTA")}
  <h1>Propuesta final</h1>
  <p class="intro">Agradecemos la contrapropuesta del 23 de diciembre y la carta en que la federación confirma la compra directa de la indumentaria de sus selecciones menores y juveniles. Recogemos sus solicitudes en esta propuesta final: aceptamos en canje, en los términos pedidos, la indumentaria de las selecciones adultas, el directorio y el equipo administrativo, y sumamos las poleras de presentación de los cuerpos técnicos. El canje es único para las dos temporadas del convenio; las compras se indican por temporada.</p>
  <div class="cifras">
    <div><small>VALOR DEL CANJE</small><b>{pesos(canje)}</b><span>único para el convenio 2027-2028, a precio general</span></div>
    <div><small>PRENDAS EN CANJE</small><b>{num(u_canje)}</b><span>adultos, directorio, administración y presentación de cuerpos técnicos</span></div>
    <div><small>COMPRAS POR TEMPORADA</small><b>{pesos(compra)}</b><span>series menores y cuerpos técnicos, a precio federación</span></div>
    <div><small>BENEFICIO TOTAL</small><b>{pesos(beneficio)}</b><span>en el convenio: canje más descuento de dos temporadas de compras</span></div>
  </div>
  <h2>PUNTO POR PUNTO</h2>
  <table class="tabla resp"><tr><th>TEMA</th><th>SOLICITUD DE LA FEDERACIÓN</th><th>PROPUESTA FINAL DE PLAYMAKER</th></tr>{filas}</table>
  {pie(2)}
</section>""")

    # 3. valorización por grupo
    def fila(nombre, s, sub=False):
        clase = ' class="sub"' if sub else ""
        return (f'<tr{clase}><td>{nombre}</td><td class="n">{num(s["personas"])}</td><td class="n">{num(s["unidades"])}</td>'
                f'<td class="canje">{pesos(s["canje"]) if s["canje"] else ""}</td>'
                f'<td class="n b">{pesos(s["compra"]) if s["compra"] else ""}</td></tr>')
    nom = {"SELECCIÓN MASCULINA PISO": "Masculina de piso", "SELECCIÓN FEMENINA PISO": "Femenina de piso",
           "SELECCIÓN MASCULINA VÓLEIBOL PLAYA": "Masculina de playa", "SELECCIÓN FEMENINA VÓLEIBOL PLAYA": "Femenina de playa"}
    sec = lambda t: f'<tr class="sec"><td colspan="5">{t}</td></tr>'
    filas = [sec("CANJE ÚNICO PARA EL CONVENIO 2027-2028")]
    filas += [fila(f"Selección {nom[t].lower()}, adultos", sumas([b for b in bs if b[2]])) for t, bs in selecciones]
    filas += [fila(f"Cuerpo técnico {b[0].lower()}, poleras de presentación", sumas([b])) for b in ct_canje]
    filas += [fila(f"{n}", sumas([b])) for n, b in zip([d[0] for d in DIRECTORIO], directorio)]
    filas.append(fila("Total canje", sumas(adultos + ct_canje + directorio), True))
    filas.append(sec("COMPRA POR TEMPORADA A PRECIO FEDERACIÓN: SERIES MENORES Y JUVENILES"))
    def cats(bs):
        nombres = [b[0] if b[0].startswith("U") else b[0].lower() for b in bs if not b[2]]
        return ", ".join(nombres[:-1]) + " y " + nombres[-1] if len(nombres) > 1 else nombres[0]
    filas += [fila(f"Selección {nom[t].lower()}, {cats(bs)}", sumas([b for b in bs if not b[2]])) for t, bs in selecciones]
    filas.append(fila("Total series menores y juveniles", s_men, True))
    filas.append(sec("COMPRA POR TEMPORADA A PRECIO FEDERACIÓN: CUERPOS TÉCNICOS"))
    filas += [fila(f"Cuerpo técnico {b[0].lower()}, buzo, entrenamiento y shorts", sumas([b])) for b in ct_compra]
    filas.append(fila("Total cuerpos técnicos", s_ctv, True))
    filas.append(fila("Total compras por temporada", sumas(menores + ct_compra), True))
    filas.append(f'<tr class="total"><td>TOTAL DEL CONVENIO 2027-2028</td><td class="n"></td>'
                 f'<td class="n">{num(u_canje + 2 * u_compra)}</td><td class="n">{pesos(canje)}</td><td class="n">{pesos(compra_conv)}</td></tr>')
    paginas.append(f"""<section class="page">
  {cab("VALORIZACIÓN DEL CONVENIO")}
  <h1>Valorización del convenio</h1>
  <p class="intro">Las selecciones adultas, el directorio y el equipo administrativo reciben su indumentaria en un canje único para las dos temporadas, valorizado a precio general, y los cuerpos técnicos sus poleras de presentación. Las series menores y juveniles, y el resto de la indumentaria de los cuerpos técnicos, se compran en cada temporada a precio federación. Las cantidades corresponden a la proyección de la federación.</p>
  <table class="tabla val res"><tr><th>GRUPO</th><th class="n">PERSONAS</th><th class="n">PRENDAS</th><th class="n">VALOR CANJE</th><th class="n">VALOR COMPRA</th></tr>{"".join(filas)}</table>
  <p class="leyenda">Valores en pesos chilenos con IVA incluido. Las compras de cada temporada suman {pesos(neto)} neto más {pesos(compra - neto)} de IVA. El total del convenio considera el canje único y dos temporadas de compras. Beneficio total para la federación en el convenio: {pesos(beneficio)}, que suma el canje ({pesos(canje)}) y el descuento sobre las compras de las dos temporadas ({pesos(ahorro_conv)}).</p>
  {pie(3)}
</section>""")

    # 4. precios por prenda
    uso = {}
    for b in adultos + directorio + menores + cuerpos:
        for i in b[3]:
            u = uso.setdefault(i["prenda"], {"canje": 0, "compra": 0})
            u["canje" if i["canje"] else "compra"] += i["unidades"]
    filas = []
    for p in precios + [{"prenda": POLERON[0], "publico": POLERON[1], "descuento": None, "federacion": None}]:
        u = uso.get(p["prenda"])
        if not u:
            continue
        fed = f'{pesos(p["federacion"])} <span class="suave">({pct(p["descuento"])})</span>' if p["federacion"] else "Solo canje"
        filas.append(f'<tr><td>{p["prenda"]}</td><td class="n">{pesos(p["publico"])}</td><td class="n b">{fed}</td>'
                     f'<td class="canje">{num(u["canje"]) if u["canje"] else ""}</td><td class="n b">{num(u["compra"]) if u["compra"] else ""}</td></tr>')
    filas.append(f'<tr class="total"><td colspan="3">TOTAL</td><td class="n">{num(u_canje)}</td><td class="n">{num(u_compra)}</td></tr>')
    paginas.append(f"""<section class="page">
  {cab("PRECIOS POR PRENDA")}
  <h1>Precios por prenda</h1>
  <p class="intro">El precio general valoriza el canje. El precio federación es el que pagan las series menores y juveniles, los cuerpos técnicos y los árbitros federados.</p>
  <table class="tabla val precios"><tr><th>PRENDA</th><th class="n">PRECIO GENERAL</th><th class="n">PRECIO FEDERACIÓN</th><th class="n">UNIDADES EN CANJE ÚNICO</th><th class="n">UNIDADES DE COMPRA POR TEMPORADA</th></tr>{"".join(filas)}</table>
  <p class="leyenda">Precios unitarios en pesos chilenos con IVA incluido. Mismo precio para todas las tallas.</p>
  <div class="nota-caja"><b>CONDICIONES DE LA PROPUESTA</b>El convenio es por dos temporadas, 2027 y 2028. El canje es único para todo el convenio, y las compras de las series menores y juveniles y de los cuerpos técnicos se indican por temporada. Las cantidades, colores y diseños se confirman con la federación antes de producir, y el valor final se ajusta a las cantidades confirmadas. En las prendas de canje que pasan de 3 a 2 unidades, los colores se definen con la federación.</div>
  {pie(4)}
</section>""")

    # 5 a 8: detalle por selección; 8: cuerpos técnicos y directorio
    n = 5
    for titulo, bloques in selecciones:
        persona = "jugador" if "MASCULINA" in titulo else "jugadora"
        paginas.append(f"""<section class="page detalle">
  {cab("DETALLE POR SELECCIÓN")}
  <h1>Selección {nom[titulo].lower().replace("de playa", "de vóleibol playa")}</h1>
  {tabla_detalle(bloques, persona)}
  <p class="leyenda">Canje único para el convenio, valorizado a precio general. Las demás categorías compran por temporada a precio federación. Valores con IVA incluido.</p>
  {pie(n)}
</section>""")
        n += 1
    cuerpo = "".join(f'<h2>CUERPO TÉCNICO {b[0].upper()} ({num(b[1])} PERSONAS)</h2>' + tabla_detalle([b], "persona", False)
                     for b in cuerpos)
    dire = "".join(f'<h2>{b[0].upper()} ({num(b[1])} PERSONAS), EN CANJE ÚNICO</h2>' + tabla_detalle([b], "persona", False)
                   for b in directorio)
    paginas.append(f"""<section class="page detalle">
  {cab("DETALLE POR GRUPO")}
  <h1>Cuerpos técnicos, directorio y administración</h1>
  {cuerpo}{dire}
  <p class="leyenda">Cuerpos técnicos: canje único de las poleras de presentación, valorizado a precio general; el resto se compra por temporada a precio federación. Directorio y equipo administrativo: canje único para el convenio, valorizado a precio general. Valores con IVA incluido.</p>
  {pie(n)}
</section>""")
    n += 1

    # condiciones comerciales
    li = lambda xs: "<ul class=\"puntos\">" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    paginas.append(f"""<section class="page cond">
  {cab("CONDICIONES COMERCIALES")}
  <h1>Condiciones del convenio</h1>
  <h2>COMISIÓN POR VENTAS GESTIONADAS POR LA FEDERACIÓN</h2>
  {li([f"<b>{pct(COMISION)} sobre la venta neta</b>, sin IVA, solo de las ventas nuevas que gestione la federación desde la firma del convenio, una vez facturadas y pagadas.",
       "Cuentan como gestionadas: las ventas a asociaciones y clubes afiliados que la federación presente formalmente a Playmaker, por carta o correo, y que queden en un registro de referidos firmado por ambas partes; las ventas en stands de eventos oficiales de la federación cuando el espacio se entregue sin costo; y las ventas online hechas con un código o enlace propio de la federación.",
       "No cuentan: las compras de las selecciones menores y juveniles, de los cuerpos técnicos y de los árbitros federados; las prendas de canje; los clientes que ya eran de Playmaker antes del convenio; ni los clubes y asociaciones que lleguen por gestión propia de Playmaker.",
       "Liquidación trimestral, con un informe de ventas por referido. La federación puede cobrarla en dinero, contra factura, o en indumentaria valorizada a precio general."])}
  <h2>ÁRBITROS FEDERADOS</h2>
  {li(["Precio federación en su indumentaria oficial: 15% de descuento sobre el precio general, y 20% en poleras de entrenamiento.",
       "Compra directa a Playmaker o a través de la federación, con acreditación de árbitro vigente."])}
  <h2>ACTIVIDADES DE LA FEDERACIÓN</h2>
  {li([f"Hasta {pesos(TOPE_ACTIVIDADES)} al año en prendas, valorizadas a precio general, para eventos solidarios, apoyo a deportistas y otras actividades de la federación.",
       "Cada actividad se acuerda por escrito con anticipación."])}
  <h2>CANJE ÚNICO</h2>
  {li([f"Un solo canje para todo el convenio, temporadas 2027 y 2028: {num(u_canje)} prendas para las selecciones adultas, el directorio, el equipo administrativo y las poleras de presentación de los cuerpos técnicos, valorizadas en {pesos(canje)} a precio general.",
       "Las entregas se coordinan con la federación según su calendario de competencias."])}
  <h2>COMPRAS A PRECIO FEDERACIÓN</h2>
  {li(["Compra directa a Playmaker, a precio federación, de la indumentaria indicada en esta propuesta para cada temporada: la de las series menores y juveniles, y el buzo, las poleras de entrenamiento y los shorts de los cuerpos técnicos.",
       "El canje considera las compras de las series menores y juveniles indicadas para las dos temporadas. Si las compras son menores, las entregas de canje pendientes se ajustan en la misma proporción."])}
  <h2>CONTRAPARTIDAS DE LA FEDERACIÓN</h2>
  {li(["Playmaker como proveedor oficial y exclusivo de indumentaria de las selecciones nacionales de piso y playa durante el convenio.",
       "Logo de Playmaker en los uniformes de juego, entrenamiento y presentación de las selecciones.",
       "Presencia de marca en las competencias que organice la federación, con espacio para stand sin costo.",
       "Activaciones y publicaciones en las redes sociales de la federación, y uso de la imagen de las selecciones en la comunicación de Playmaker.",
       "Presentación formal de Playmaker a las asociaciones y clubes afiliados."])}
  {pie(n)}
</section>""")
    n += 1

    # cierre
    paginas.append(f"""<section class="page portada cierre">
  <div class="kicker">PRÓXIMOS PASOS</div>
  <h1>De la propuesta a la cancha</h1>
  <div class="pasos-cierre">
    <div><em>01</em><div><b>Aceptación de la propuesta</b><p>La federación confirma esta propuesta final, las cantidades del canje y las compras de cada temporada.</p></div></div>
    <div><em>02</em><div><b>Firma del convenio</b><p>Las condiciones de esta propuesta se formalizan en un convenio firmado por ambas partes.</p></div></div>
    <div><em>03</em><div><b>Diseños y tallas</b><p>Playmaker presenta los diseños y colores para su aprobación, y la federación entrega la curva de tallas por categoría.</p></div></div>
    <div><em>04</em><div><b>Producción y entrega</b><p>Confección en planta propia en Santiago y entrega por selección, según el calendario de competencias.</p></div></div>
  </div>
  <p class="lema">"Un club, una familia."</p>
  <div class="firma"><b>Sean Duarte</b><span>Gerente General, Playmaker SpA</span><span>sduarte@playmaker.cl, +56 9 3928 3323, www.playmaker.cl</span></div>
  {pie(n)}
</section>""")

    css = (DIR / "estilo_valorizacion.css").read_text(encoding="utf-8")
    HTML.write_text(f"""<!doctype html>
<!-- Generado por generar_propuesta_final.py: no editar a mano. -->
<html lang="es"><head><meta charset="utf-8"><title>Propuesta final FEVOCHI 2027-2028 | Playmaker</title>
<style>
{css}{CSS_EXTRA}</style></head><body>
{chr(10).join(paginas)}
</body></html>
""", encoding="utf-8")
    PDF.parent.mkdir(exist_ok=True)
    subprocess.run(["bash", str(DIR.parent / "html_a_pdf.sh"), str(HTML), str(PDF)], check=True, stdout=subprocess.DEVNULL)
    print(f"OK  {PDF.name}  ({n} páginas)")
    for k, s in (("adultos", s_ad), ("directorio", s_dir), ("menores", s_men), ("ct canje", s_ctc), ("ct compra", s_ctv), ("total", todo)):
        print(f"  {k:10} personas {s['personas']:4} prendas {s['unidades']:5} canje {s['canje']:>11,} compra {s['compra']:>11,} ahorro {s['ahorro']:>11,}")
    print(f"  beneficio convenio {beneficio:,}  neto compras por temporada {neto:,}  compras convenio {compra_conv:,}")


if __name__ == "__main__":
    main()
