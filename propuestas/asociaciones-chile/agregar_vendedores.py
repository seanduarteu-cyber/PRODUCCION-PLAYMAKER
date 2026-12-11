"""Centraliza la lista de vendedores del directorio de prospección y la usa en todas las columnas "Contactada por".

    python3 propuestas/asociaciones-chile/agregar_vendedores.py entrada.xlsx salida.xlsx

Trabaja sobre el Excel de prospección (una hoja por deporte con las columnas Contactada por, Fecha contacto y
Comentario contacto). Edita el XML del archivo directamente, para conservar todo lo que Excel guardó en él:
  1. Agrega la hoja VENDEDORES con la lista de vendedores y cuántos contactos lleva cada uno por hoja.
  2. Crea el nombre "ListaVendedores" (lista dinámica de esa hoja) y lo usa como origen de todas las listas desplegables.
  3. En cada hoja de deporte, las celdas de vendedor de la fila 1 pasan a leer la hoja VENDEDORES.
  4. Agrega Contactada por (con lista), Fecha contacto y Comentario contacto a la hoja FEDERACIONES.
  5. Quita de los títulos los signos — y →.
"""
import re
import shutil
import sys
import tempfile
import zipfile
from html import escape
from pathlib import Path

VENDEDORES = ["Silvia Urbina", "Sean Duarte", "Javiera Dorival", "Sebastián Lazo"]
FILAS_VEND = 10  # espacio para hasta 10 vendedores (A5:A14)
NOMBRE_HOJA = "VENDEDORES"
LISTA = f"OFFSET({NOMBRE_HOJA}!$A$5,0,0,COUNTA({NOMBRE_HOJA}!$A$5:$A${4 + FILAS_VEND}),1)"

# estilos que ya existen en el archivo (xl/styles.xml)
S_TITULO, S_SUB = 1, 15
S_VEND = [16, 17, 18, 19]          # verde, azul, naranjo y morado de cada vendedor en la fila 1
S_TOTAL = 20                       # celda "Total" de la fila 1
S_CAB, S_CAB_CONTACTO = 21, 22     # encabezados (azul marino y azul de las columnas de contacto)
S_TXT = (23, 24)                   # texto con borde, filas impares y pares
S_NUM = (25, 26)                   # número centrado
S_FECHA = (27, 28)                 # fecha dd-mm-aaaa
DXF_FILA = [71, 70, 69, 68]        # relleno de la fila según vendedor
DXF_CELDA = [67, 66, 65, 64]       # letra de la celda del vendedor


def leer(p):
    return p.read_text(encoding="utf-8")


def col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def celda_txt(ref, texto, estilo):
    return f'<c r="{ref}" s="{estilo}" t="inlineStr"><is><t>{escape(texto, quote=False)}</t></is></c>'


def main(entrada, salida):
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(entrada) as z:
        z.extractall(tmp)
    xl = tmp / "xl"
    wb = leer(xl / "workbook.xml")
    rels = leer(xl / "_rels" / "workbook.xml.rels")
    hojas = re.findall(r'<sheet name="([^"]+)" sheetId="(\d+)" r:id="(rId\d+)"/>', wb)
    destino = dict(re.findall(r'Id="(rId\d+)" Type="[^"]+/worksheet" Target="([^"]+)"', rels))
    archivo = {html_unescape(n): xl / destino[rid] for n, _, rid in hojas}
    ss_path = xl / "sharedStrings.xml"
    ss = leer(ss_path)
    textos = [re.sub(r"<[^>]+>", "", t) for t in re.findall(r"<si>(.*?)</si>", ss, re.S)]

    # 1. hojas de deporte: las que tienen la lista de vendedores en $I$1:$L$1
    deportes = []
    for nombre, p in archivo.items():
        s = leer(p)
        m = re.search(r'type="list"[^>]*sqref="([A-Z]+)(\d+):([A-Z]+)(\d+)"[^>]*>(?:<[^>]+>)*?<formula1>\$I\$1:\$L\$1</formula1>', s)
        if not m:
            continue
        rango = f"${m.group(1)}${m.group(2)}:${m.group(3)}${m.group(4)}"
        deportes.append((nombre, rango, s))
        s = s.replace("<formula1>$I$1:$L$1</formula1>", "<formula1>ListaVendedores</formula1>")
        for k, letra in enumerate("IJKL"):
            s, n = re.subn(rf'<c r="{letra}1" s="(\d+)" t="s"><v>\d+</v></c>',
                           lambda mm, k=k, letra=letra: (f'<c r="{letra}1" s="{mm.group(1)}" t="str"><f>{NOMBRE_HOJA}!$A${5 + k}</f>'
                                                         f'<v>{escape(VENDEDORES[k], quote=False)}</v></c>'), s)
            assert n == 1, (nombre, letra)
        p.write_text(s, encoding="utf-8")

    # 2. FEDERACIONES: columnas de contacto con lista, fecha y comentario
    pf = archivo["FEDERACIONES"]
    s = leer(pf)
    ultima = max(int(r) for r in re.findall(r'<row r="(\d+)"', s))
    s = s.replace('<dimension ref="A1:I17"/>', f'<dimension ref="A1:L{ultima}"/>')
    s = s.replace("</cols>", '<col min="10" max="10" width="22" customWidth="1"/><col min="11" max="11" width="17" '
                  'customWidth="1"/><col min="12" max="12" width="40" customWidth="1"/></cols>')
    for r in range(4, ultima + 1):
        if r == 4:
            nuevas = "".join(celda_txt(f"{c}4", t, S_CAB_CONTACTO) for c, t in
                             zip("JKL", ["Contactada por", "Fecha contacto", "Comentario contacto"]))
        else:
            par = r % 2 == 0
            nuevas = (f'<c r="J{r}" s="{S_TXT[par]}"/><c r="K{r}" s="{S_FECHA[par]}"/><c r="L{r}" s="{S_TXT[par]}"/>')
        s, n = re.subn(rf'(<row r="{r}" )spans="1:9"(.*?)</row>', lambda mm: f"{mm.group(1)}spans=\"1:12\"{mm.group(2)}{nuevas}</row>", s)
        assert n == 1, r
    s = s.replace('<autoFilter ref="A4:I17"', f'<autoFilter ref="A4:L{ultima}"')
    cf = ""
    for k in range(len(VENDEDORES)):
        cf += (f'<conditionalFormatting sqref="A5:L{ultima}"><cfRule type="expression" dxfId="{DXF_FILA[k]}" priority="{k + 1}">'
               f'<formula>$J5={NOMBRE_HOJA}!$A${5 + k}</formula></cfRule></conditionalFormatting>')
    for k in range(len(VENDEDORES)):
        cf += (f'<conditionalFormatting sqref="J5:J{ultima}"><cfRule type="expression" dxfId="{DXF_CELDA[k]}" '
               f'priority="{k + 5}"><formula>$J5={NOMBRE_HOJA}!$A${5 + k}</formula></cfRule></conditionalFormatting>')
    dv = ('<dataValidations count="2"><dataValidation type="list" allowBlank="1" showInputMessage="1" showErrorMessage="1" '
          f'errorTitle="Vendedor" error="Elige un vendedor de la lista." sqref="J5:J{ultima}"><formula1>ListaVendedores</formula1>'
          '</dataValidation><dataValidation type="date" operator="greaterThan" allowBlank="1" showInputMessage="1" '
          'showErrorMessage="1" errorTitle="Fecha" error="Ingresa una fecha válida (dd-mm-aaaa)." '
          f'sqref="K5:K{ultima}"><formula1>43831</formula1></dataValidation></dataValidations>')
    s = s.replace("<pageMargins", cf + dv + "<pageMargins", 1)
    pf.write_text(s, encoding="utf-8")

    # 3. hoja VENDEDORES
    cab = ["Vendedor"] + [n for n, _, _ in deportes] + ["Federaciones", "Total"]
    fuentes = [(n, r) for n, r, _ in deportes] + [("FEDERACIONES", f"$J$5:$J${ultima}")]
    filas = [f'<row r="1" ht="20" customHeight="1">{celda_txt("A1", "Vendedores", S_TITULO)}</row>',
             '<row r="2">' + celda_txt("A2", "Esta lista alimenta la columna Contactada por de todas las hojas. Para agregar "
                                       "o cambiar un vendedor, escríbelo en la columna A (los colores de cada hoja usan los "
                                       "cuatro primeros).", S_SUB) + "</row>",
             f'<row r="4" ht="22" customHeight="1">' + "".join(celda_txt(f"{col(i)}4", t, S_CAB) for i, t in enumerate(cab, 1))
             + "</row>"]
    marcados = contar_marcados(archivo, deportes, textos)
    totales = [0] * (len(cab) - 1)
    for i in range(FILAS_VEND):
        r = 5 + i
        par = r % 2 == 0
        nombre = VENDEDORES[i] if i < len(VENDEDORES) else ""
        celdas = celda_txt(f"A{r}", nombre, S_VEND[i]) if nombre else f'<c r="A{r}" s="{S_TXT[par]}"/>'
        suma = 0
        for j, (hoja_, rango) in enumerate(fuentes):
            c = col(j + 2)
            v = marcados.get((hoja_, nombre), 0) if nombre else ""
            suma += v or 0
            totales[j] += v or 0
            celdas += (f'<c r="{c}{r}" s="{S_NUM[par]}"{"" if nombre else " t=\"str\""}><f>IF($A{r}="","",COUNTIF(\'{escape(hoja_)}\'!'
                       f'{rango},$A{r}))</f><v>{v}</v></c>')
        c_tot = col(len(fuentes) + 2)
        totales[-1] += suma if nombre else 0
        celdas += (f'<c r="{c_tot}{r}" s="{S_NUM[par]}"{"" if nombre else " t=\"str\""}><f>IF($A{r}="","",SUM(B{r}:'
                   f'{col(len(fuentes) + 1)}{r}))</f><v>{suma if nombre else ""}</v></c>')
        filas.append(f'<row r="{r}">{celdas}</row>')
    r_tot = 5 + FILAS_VEND
    celdas = celda_txt(f"A{r_tot}", "Total", S_TOTAL)
    for j in range(len(fuentes) + 1):
        c = col(j + 2)
        celdas += f'<c r="{c}{r_tot}" s="{S_TOTAL}"><f>SUM({c}5:{c}{r_tot - 1})</f><v>{totales[j]}</v></c>'
    filas.append(f'<row r="{r_tot}">{celdas}</row>')
    ultima_col = col(len(cab))
    cols = '<col min="1" max="1" width="24" customWidth="1"/>' + "".join(
        f'<col min="{i}" max="{i}" width="14" customWidth="1"/>' for i in range(2, len(cab) + 1))
    hoja_xml = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                '<sheetPr><tabColor rgb="FF2E4A7D"/></sheetPr>'
                f'<dimension ref="A1:{ultima_col}{r_tot}"/><sheetViews><sheetView showGridLines="0" workbookViewId="0"/>'
                f'</sheetViews><sheetFormatPr defaultRowHeight="14.5"/><cols>{cols}</cols><sheetData>{"".join(filas)}'
                '</sheetData><pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.3" footer="0.3"/></worksheet>')
    n_hoja = 1 + max(int(x) for x in re.findall(r"worksheets/sheet(\d+)\.xml", rels))
    (xl / "worksheets" / f"sheet{n_hoja}.xml").write_text(hoja_xml, encoding="utf-8")
    rid = f"rId{1 + max(int(x) for x in re.findall(r'Id=\"rId(\d+)\"', rels))}"
    rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/'
                        f'2006/relationships/worksheet" Target="worksheets/sheet{n_hoja}.xml"/></Relationships>')
    # la cadena de cálculo se descarta: Excel la rehace al abrir
    rels = re.sub(r'<Relationship Id="rId\d+" Type="[^"]+/calcChain" Target="calcChain.xml"/>', "", rels)
    (xl / "calcChain.xml").unlink(missing_ok=True)
    (xl / "_rels" / "workbook.xml.rels").write_text(rels, encoding="utf-8")
    ct_path = tmp / "[Content_Types].xml"
    ct = leer(ct_path)
    ct = re.sub(r'<Override PartName="/xl/calcChain.xml"[^>]*/>', "", ct)
    ct = ct.replace("</Types>", f'<Override PartName="/xl/worksheets/sheet{n_hoja}.xml" ContentType="application/'
                    'vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
    ct_path.write_text(ct, encoding="utf-8")

    # 4. libro: hoja nueva después de la última de deporte, nombre "ListaVendedores", recálculo al abrir
    pos = 1 + max(i for i, (n, _, _) in enumerate(hojas) if html_unescape(n) in {d for d, _, _ in deportes})
    id_hoja = 1 + max(int(i) for _, i, _ in hojas)
    ultima_dep = re.findall(r'<sheet name="[^"]+" sheetId="\d+" r:id="rId\d+"/>', wb)[pos - 1]
    wb = wb.replace(ultima_dep, ultima_dep + f'<sheet name="{NOMBRE_HOJA}" sheetId="{id_hoja}" r:id="{rid}"/>')
    wb = re.sub(r'localSheetId="(\d+)"', lambda m: f'localSheetId="{int(m.group(1)) + (int(m.group(1)) >= pos)}"', wb)
    wb = wb.replace("FEDERACIONES!$A$4:$I$17", f"FEDERACIONES!$A$4:$L${ultima}")
    wb = wb.replace("</definedNames>", f'<definedName name="ListaVendedores">{LISTA}</definedName></definedNames>')
    wb = re.sub(r"<calcPr([^>]*?)/>", lambda m: f'<calcPr{m.group(1).replace(" fullCalcOnLoad=\"1\"", "")} fullCalcOnLoad="1"/>', wb)
    (xl / "workbook.xml").write_text(wb, encoding="utf-8")
    app_path = tmp / "docProps" / "app.xml"
    if app_path.exists():
        app = leer(app_path)
        n_hojas = len(hojas)
        app = app.replace(f"<vt:i4>{n_hojas}</vt:i4>", f"<vt:i4>{n_hojas + 1}</vt:i4>", 1)
        app = re.sub(r'<TitlesOfParts><vt:vector size="(\d+)"',
                     lambda m: f'<TitlesOfParts><vt:vector size="{int(m.group(1)) + 1}"', app)
        anterior = re.findall(r"<vt:lpstr>([^<]+)</vt:lpstr>", app.split("<TitlesOfParts>")[1])[pos - 1]
        app = app.replace(f"<vt:lpstr>{anterior}</vt:lpstr>", f"<vt:lpstr>{anterior}</vt:lpstr><vt:lpstr>{NOMBRE_HOJA}</vt:lpstr>", 1)
        app_path.write_text(app, encoding="utf-8")

    # 5. textos: sin — ni →, el vendedor bien escrito y la indicación en FEDERACIONES
    ss = ss.replace(" — Directorio de prospección", ": directorio de prospección")
    ss = ss.replace("Ordenado por nivel → región → comuna.", "Ordenado por nivel, región y comuna.")
    ss = ss.replace("<t>Chon Duarte</t>", "<t>Sean Duarte</t>")
    ss = ss.replace("<t>Contacto oficial de cada federación (coch.cl y sitio propio).</t>",
                    "<t>Contacto oficial de cada federación (coch.cl y sitio propio). Para registrar un contacto elige el "
                    "vendedor en la columna J; la fila se colorea.</t>")
    ss_path.write_text(ss, encoding="utf-8")

    # empaquetar con el mismo orden de partes que el original
    with zipfile.ZipFile(entrada) as z:
        orden = [i.filename for i in z.infolist()]
    nuevas = sorted(str(p.relative_to(tmp)) for p in tmp.rglob("*") if p.is_file())
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre in [n for n in orden if (tmp / n).exists()] + [n for n in nuevas if n not in orden]:
            z.write(tmp / nombre, nombre)
    shutil.rmtree(tmp)
    print("Hojas con lista de vendedores:", ", ".join(d for d, _, _ in deportes) + ", FEDERACIONES")
    print("Guardado en", salida)


def html_unescape(s):
    return s.replace("&amp;", "&").replace("&apos;", "'").replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">")


def contar_marcados(archivo, deportes, textos):
    """Cuántas filas ya tiene marcadas cada vendedor en cada hoja de deporte (valor inicial de las fórmulas)."""
    out = {}
    for nombre, rango, s in deportes:
        c = rango.split(":")[0].strip("$").rstrip("0123456789").strip("$")
        for fila, v in re.findall(rf'<c r="{c}(\d+)"[^>]*t="s"[^>]*><v>(\d+)</v>', s):
            if int(fila) >= 5:
                t = textos[int(v)].replace("Chon Duarte", "Sean Duarte")
                out[(nombre, t)] = out.get((nombre, t), 0) + 1
    return out


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
