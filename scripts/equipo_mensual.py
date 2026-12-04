"""Presentación mensual para el equipo de producción: el resultado de entrada (corto y largo plazo), los eventos que más
pesaron, las causas que más se repiten y los puntos de mejora. Sin costos, ventas ni nombres de personas.
Datos en datos_pmk.py; textos del mes en el bloque TEXTOS. Uso: python3 equipo_mensual.py <pptx_base> <salida.pptx>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lxml import etree
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
import datos_pmk as D

# ================================================================== DATOS (derivados de datos_pmk)
CUR, PREV, NEXT = D.MES_ACTUAL, D.shift(D.MES_ACTUAL, -1), D.shift(D.MES_ACTUAL, 1)
W3, W12 = D.ventana(3), D.ventana(12)
MES = f'{D.nombre(CUR)} {D.ym(CUR)[0]}'
MES_ANT, MES_SIG = D.nombre(PREV).lower(), D.nombre(NEXT).lower()


def _row(k):
    d = D.MESES[k]
    return (D.nombre(k) + ('*' if d.get('est') else ''), round(d['prod']), round(d['rep']), round(D.pct(k), 1), d['ev'])


HIST = [_row(k) for k in sorted(D.MESES) if k < CUR]
ACT = _row(CUR)
RUTA = [(D.corto(k), mp, mm, round(D.pct(k), 1) if (k in D.MESES and k < CUR) else None) for k, (mp, mm) in sorted(D.METAS.items())]
CORTOS = [D.corto(k) for k in sorted(D.MESES)] + [D.corto(D.shift(CUR, i)) for i in range(1, 4)]
NOMBRES_CAUSA = ['Armado de mesa / papel', 'Sublimación', 'Perdidas o dañadas en taller', 'Corte', 'Confección', 'Diseño / ficha']

# ================================================================== TEXTOS DEL MES (revisar cada mes)
PATRON_TOP = 'Los 5 nacieron antes de imprimir o cortar: en la confirmación del pedido, el archivo, el molde o el armado de mesa.'
RECURRENTES = [  # (color, título, texto) — nuestra lectura de las causas recurrentes (últimos 3 meses)
    ('E74C3C', 'LA QUE MÁS SE REPITE', 'Piezas ya sublimadas que se perdieron o dañaron en taller: 30 pedidos en 3 meses (13 → 7 → 10).'),
    ('ED6C23', 'LA QUE MÁS METROS SUMÓ', 'Diseño, archivo, molde o ficha: 166 m en 3 meses (9 → 6 → 150 m). Casi todo en noviembre: 108 m son un solo pedido.'),
    ('ED6C23', 'LA MÁS CONSTANTE', 'Armado de mesa / papel: 136 m en 3 meses (64 → 24 → 49 m) y 35 reimpresiones. Aparece todos los meses.'),
    ('27AE60', 'VA BAJANDO', 'Sublimación: 12 → 7 → 5 pedidos. Sigue apareciendo, pero cada mes menos.')]
FRASE_RESULTADO = 'De cada 100 metros, cerca de 10 fueron para repetir. En octubre eran 4 y en septiembre, 6.'
MENSAJE_MEJORA = ['¡FELICITACIONES, EQUIPO!', 'De 13,9% a 4,1% en dos meses: ya estamos bajo la meta de diciembre.', 'Este logro es de todos.']
MENSAJE_MES = ['ESTE MES NOS COSTÓ, Y ESTÁ BIEN DECIRLO.', 'Un caso grande pesó mucho: miremos juntos las causas.',
               'Confiamos en este equipo.']   # None = mensaje automático según el resultado
DESAFIO = 'PRÓXIMO DESAFÍO: DICIEMBRE ≤5%   ·   EN OCTUBRE LO LOGRAMOS (3,7%)'
PUNTOS_TRABAJO = [  # (título, párrafos, dato que lo respalda) — puntos de mejora del mes
    ('REVISAR SEGÚN LA ETAPA',
     ['Reforzamos la revisión de cada proyecto según la etapa en la que está.',
      'Si evitamos que un pendiente pase a la etapa siguiente, evitamos el reproceso.'],
     'Piezas perdidas o dañadas en taller, ya sublimadas: la causa n.º 1 de noviembre (10 de 22 pedidos).'),
    ('DISEÑO: CRITERIOS COMUNES',
     ['Aunamos criterios: todo el equipo de diseño trabaja con los criterios de toda el área.',
      'No hay criterios que solo algunos conozcan.'],
     'Diseño / ficha volvió (0 → 3 pedidos), y archivos o moldes incorrectos sumaron 55 m en noviembre.')]
# ================================================================== ACUERDOS DEL EQUIPO (cambiar solo si cambian)
HORA_LLEGADA = '9:00'
COLACION = ['13:00 a 14:00', '14:00 a 15:00']       # dos turnos
REUNION = ('Lunes a viernes', '9:15')
TRES_PREGUNTAS = ['¿Qué hice ayer?', '¿Qué haré hoy?', '¿Hay alguna condición que me impida cumplir con mi tarea de hoy?']
AGRADECIMIENTO = 'Gracias a cada uno de ustedes por la dedicación que han puesto en sus tareas.'
MEJORA_CONTINUA = ('Siempre hay algo que podemos mejorar: ', 'eso es mejora continua.')
# ==================================================================

SRC, OUT = sys.argv[1], sys.argv[2]
IN = 914400
P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
C = '{http://schemas.openxmlformats.org/drawingml/2006/chart}'
BG, PANEL, PANEL2, MUTED = '000000', '2D2D2D', '1E1E1E', '4A4A4A'
ORANGE, GREEN_F, GREEN, RED_F, RED, WHITE, GREY, LIGHT, BLACK = (
    'ED6C23', '1B7F4A', '27AE60', 'C0392B', 'E74C3C', 'FFFFFF', '9A9A9A', 'D0D0D0', '000000')
MESES_LARGOS = {'SEP': 'SEPTIEMBRE', 'OCT': 'OCTUBRE', 'NOV': 'NOVIEMBRE', 'DIC': 'DICIEMBRE'}

PCT, PCT_ANT = ACT[3], HIST[-1][3]
META_MES = next(r[1] for r in RUTA if MESES_LARGOS[r[0]] == ACT[0])
META_OK = PCT <= META_MES
delta = PCT - PCT_ANT
if delta <= -0.5:
    ESTADO, BAND, FINAL = 'MEJORA', GREEN_F, MENSAJE_MEJORA
elif delta < 0.5:
    ESTADO, BAND = 'SE MANTUVO', ORANGE
    FINAL = ['MANTUVIMOS EL NIVEL. VAMOS POR MÁS.', 'El siguiente paso está en los detalles: revisar el papel antes de sublimar.',
             'Vamos juntos por la meta del próximo mes.']
else:
    ESTADO, BAND = 'NO FUE LO ESPERADO', '2C5F8A'
    FINAL = ['ESTE MES NOS COSTÓ, Y ESTÁ BIEN DECIRLO.', 'Cada error nos muestra dónde mejorar: miremos juntos las causas.',
             'Confiamos en este equipo.']
if MENSAJE_MES:
    FINAL = MENSAJE_MES


def num(v):
    return f'{v:,.0f}'.replace(',', '.')


def pct(v):
    return f'{v:.1f}%'.replace('.', ',')


def sem(v):
    return (GREEN_F, GREEN) if v < 7 else ((ORANGE, ORANGE) if v <= 10 else (RED_F, RED))


prs = Presentation(SRC)
LAYOUT = prs.slides[0].slide_layout
N_ORIG = len(prs.slides)
E = lambda v: Emu(int(round(v * IN)))


def rect(sl, x, y, w, h, fill, line=None, lw=1.0):
    s = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, E(x), E(y), E(w), E(h))
    if fill:
        s.fill.solid(); s.fill.fore_color.rgb = RGBColor.from_string(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = RGBColor.from_string(line); s.line.width = Pt(lw)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def write(shape, paras, size=11, color=WHITE, bold=False, italic=False, align='l', anchor='t', space=0):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        if space:
            p.space_after = Pt(space)
        for run in (para if isinstance(para, list) else [para]):
            text, o = (run, {}) if isinstance(run, str) else run
            r = p.add_run(); r.text = text
            f = r.font; f.name = 'Arial'
            f.size = Pt(o.get('size', size)); f.bold = o.get('bold', bold); f.italic = o.get('italic', italic)
            f.color.rgb = RGBColor.from_string(o.get('color', color))
    return shape


def tb(sl, x, y, w, h, paras, **kw):
    return write(sl.shapes.add_textbox(E(x), E(y), E(w), E(h)), paras if isinstance(paras, list) else [paras], **kw)


def base(sl, kicker, title, tag=True):
    rect(sl, 0, 0, 10, 5.625, BG)
    rect(sl, 0, 0, 0.12, 5.625, ORANGE)
    rect(sl, 0.12, 5.545, 9.88, 0.08, ORANGE)
    if kicker:
        tb(sl, 0.45, 0.30, 8.5, 0.25, kicker, size=10.5, color=ORANGE, bold=True)
    if title:
        tb(sl, 0.45, 0.55, 9.1, 0.55, title, size=24, bold=True)
    if tag:
        tb(sl, 5.6, 5.22, 4.0, 0.2, f'EQUIPO PRODUCCIÓN  ·  {MES}', size=7.5, color=GREY, align='r')


def chart_clean(ch):
    cs = ch._chartSpace
    nf = ('<c:spPr xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" '
          'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>')
    cs.find(f'.//{C}plotArea').append(etree.fromstring(nf))
    sp = etree.fromstring(nf); tx = cs.find(f'{C}txPr')
    (tx.addprevious(sp) if tx is not None else cs.find(f'{C}chart').addnext(sp))
    ch.has_legend = False; ch.has_title = False
    ch.font.name = 'Arial'; ch.font.size = Pt(9); ch.font.color.rgb = RGBColor.from_string(GREY)


def col_chart(sl, x, y, w, h, cats, vals, fills, lcols, labels=None, vmax=16):
    cd = CategoryChartData(); cd.categories = cats; cd.add_series('% reproceso', vals)
    ch = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, E(x), E(y), E(w), E(h), cd).chart
    chart_clean(ch)
    plot = ch.plots[0]; plot.gap_width = 50
    ser = plot.series[0]
    dl = ser.data_labels; dl.show_value = True
    dl.number_format = '0.0"%"'; dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(10); dl.font.bold = True; dl.font.color.rgb = RGBColor.from_string(LIGHT)
    for i, (f, lc) in enumerate(zip(fills, lcols)):
        pt = ser.points[i]
        if f is None:
            pt.format.fill.background()
            pt.format.line.color.rgb = RGBColor.from_string(ORANGE); pt.format.line.width = Pt(1.5)
        else:
            pt.format.fill.solid(); pt.format.fill.fore_color.rgb = RGBColor.from_string(f)
        d = pt.data_label
        d.font.size = Pt(10); d.font.bold = True; d.font.color.rgb = RGBColor.from_string(lc)
        d.position = XL_LABEL_POSITION.OUTSIDE_END
        if labels and labels[i]:
            d.text_frame.text = labels[i]
            for r in d.text_frame.paragraphs[0].runs:
                r.font.size = Pt(10); r.font.bold = True; r.font.color.rgb = RGBColor.from_string(lc)
    va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.maximum_scale = vmax; va.minimum_scale = 0
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(9.5); ca.tick_labels.font.bold = True; ca.tick_labels.font.color.rgb = RGBColor.from_string(GREY)
    ca.format.line.color.rgb = RGBColor.from_string(MUTED); ca.has_major_gridlines = False
    return ch


def notes(sl, text):
    sl.notes_slide.notes_text_frame.text = text


def click_fade(sl, shape):
    spid = shape.shape_id
    xml = (f'<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="5" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="clickEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr><p:cTn id="6" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set><p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="7" dur="800"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst><p:bldLst><p:bldP spid="{spid}" grpId="0" animBg="1"/></p:bldLst></p:timing>')
    sld = sl._element; ext = sld.find(f'{P}extLst'); el = etree.fromstring(xml)
    (ext.addprevious(el) if ext is not None else sld.append(el))


def new_slide():
    sl = prs.slides.add_slide(LAYOUT)
    for sp in list(sl.shapes):
        sp._element.getparent().remove(sp._element)
    return sl


mes_t = ACT[0].capitalize()

# ================================================================== 1. PORTADA (introductoria)
dact = D.MESES[CUR]
sl = new_slide(); base(sl, None, None, tag=False)
tb(sl, 0.45, 1.00, 9, 0.3, 'EQUIPO PRODUCCIÓN  ·  PLAYMAKER', size=13, color=ORANGE, bold=True)
tb(sl, 0.45, 1.40, 9.1, 1.5, ['REVISIÓN MENSUAL', MES], size=44, bold=True)
tb(sl, 0.45, 3.02, 9, 0.35, 'Vamos a ver los resultados del mes.', size=15, color=LIGHT, italic=True)
rect(sl, 0.45, 3.62, 8.9, 0.92, PANEL)
tb(sl, 0.65, 3.72, 8.5, 0.75, ['Hoy vamos a ver:',
                               [('1. Los resultados   →   2. Los eventos que más pesaron   →   3. Las causas que más se repiten   →   ', {}),
                                ('4. Puntos de mejora', {'bold': True, 'color': ORANGE})]], size=11, color=LIGHT, space=4)
tb(sl, 6.6, 4.95, 3.0, 0.25, 'UN CLUB, UNA FAMILIA', size=9, color=ORANGE, bold=True, align='r')
tb(sl, 6.6, 5.20, 3.0, 0.22, 'www.playmaker.cl', size=8.5, color=GREY, italic=True, align='r')
notes(sl, f'Introducción: hoy revisamos {ACT[0].lower()}. Orden: resultados, eventos que más pesaron, causas que más se repiten '
          'y puntos de mejora. Vamos directo a los datos.')


def cat_labels(keys):
    return [D.corto(k, con_anio=(i == 0 or D.ym(k)[1] == 1)) for i, k in enumerate(keys)]


def overlay_sin_registro(sl, cx, cw, cy, chh, n_vacios, pad=0.12):
    if not n_vacios:
        return
    pw = cw - pad - 0.12
    r = rect(sl, cx + pad + 0.02, cy + 0.20, pw * n_vacios / 12 - 0.04, chh - 0.62, None, line=MUTED, lw=0.75)
    r.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    write(r, ['Sin registro', [(f'(medimos desde {D.corto(D.INICIO_REGISTRO).lower()}-26)', {'size': 7.5})]],
          size=8.5, italic=True, color=GREY, align='c', anchor='m')


def chart12(sl, x, y, w, h, keys):
    vals, fills, lcols = [], [], []
    for k in keys:
        if k in D.MESES:
            p = round(D.pct(k), 1)
            f, t = (sem(p) if k == CUR else (MUTED, GREY))
            vals.append(p); fills.append(f); lcols.append(t)
        else:
            vals.append(None); fills.append(MUTED); lcols.append(GREY)
    ch = col_chart(sl, x, y, w, h, cat_labels(keys), vals, fills, lcols)
    for s_ in ch.plots[0].series:
        s_.data_labels.font.size = Pt(8.5)
    ch.category_axis.tick_labels.font.size = Pt(8)
    return ch


def flechas(vals, fmt, last_color):
    runs = []
    for i, v in enumerate(vals):
        if i:
            runs.append(('  →  ', {'color': GREY, 'size': 12}))
        runs.append((fmt(v), {'color': last_color if i == len(vals) - 1 else LIGHT}))
    return runs


# ================================================================== 2. EL RESULTADO: CORTO Y LARGO PLAZO + HOJA DE RUTA
sl = new_slide(); base(sl, '1 · EL RESULTADO', f'{ACT[0]} EN NÚMEROS')
f_act, t_act = sem(PCT)
tb(sl, 0.45, 1.12, 3.3, 1.15, pct(PCT), size=62, bold=True, color=t_act)
tb(sl, 3.60, 1.32, 2.4, 0.3, 'DE REPROCESO', size=14, bold=True)
badge = rect(sl, 3.60, 1.70, 2.40, 0.36, GREEN_F if META_OK else ORANGE)
write(badge, [f'META ≤{META_MES}%  ✓  CUMPLIDA' if META_OK else f'META ≤{META_MES}%: NO ALCANZADA'], size=10, bold=True,
      color=WHITE if META_OK else BLACK, align='c', anchor='m')
tb(sl, 0.45, 2.22, 5.6, 0.45, FRASE_RESULTADO, size=11, color=LIGHT)
WLP = [k for k in W12 if k in D.MESES]       # largo plazo: desde el inicio del registro hasta completar 12 meses
tb(sl, 0.45, 2.70, 5.6, 0.22, 'LARGO PLAZO — ' + ('ÚLTIMOS 12 MESES' if len(WLP) == 12 else f'DESDE {D.nombre(WLP[0])} (INICIO DEL REGISTRO)'),
   size=8.5, color=GREY, bold=True)
chart12(sl, 0.30, 2.86, 5.8, 2.15, WLP)
tb(sl, 0.45, 5.02, 5.6, 0.2, '% de reproceso = metros repetidos ÷ (producción + repetidos). No incluye piezas que nunca salieron.   ·   * Julio estimado', size=7.5, color=GREY, italic=True)
X = 6.35
tb(sl, X, 1.12, 3.25, 0.25, 'CORTO PLAZO — ÚLTIMOS 3 MESES', size=10, bold=True, color=ORANGE)
tiles = [('% DE REPROCESO', [D.pct(k) for k in W3], pct, t_act),
         ('METROS REPETIDOS', [D.MESES[k]['rep'] for k in W3], lambda v: num(v),
          GREEN if ACT[2] < HIST[-1][2] else (WHITE if ACT[2] == HIST[-1][2] else ORANGE)),
         ('PEDIDOS EN EL CHAT', [D.MESES[k]['ev'] for k in W3], lambda v: str(v),
          GREEN if ACT[4] < HIST[-1][4] else (WHITE if ACT[4] == HIST[-1][4] else ORANGE))]
for i, (lab, vals, fmt, lc) in enumerate(tiles):
    y = 1.45 + i * 0.88
    rect(sl, X, y, 3.25, 0.80, PANEL)
    tb(sl, X + 0.15, y + 0.07, 3.0, 0.22, lab + '  (' + ' · '.join(D.corto(k).lower() for k in W3) + ')', size=8, bold=True, color=GREY)
    tb(sl, X + 0.15, y + 0.31, 3.0, 0.45, [flechas(vals, fmt, lc)], size=17, bold=True)
tb(sl, X, 4.12, 3.25, 0.2, 'HOJA DE RUTA — META DE CADA MES', size=8, bold=True, color=GREY)
cw = (3.25 - 3 * 0.05) / 4
for i, (k, (mp, mm)) in enumerate(sorted(D.METAS.items())[-4:]):
    done = k in D.MESES and k <= CUR
    real = D.pct(k) if done else None
    hit = done and real <= mp
    nxt = (not done) and k == NEXT
    r = rect(sl, X + i * (cw + 0.05), 4.34, cw, 0.67, GREEN_F if hit else (RED_F if done else (ORANGE if nxt else PANEL)))
    write(r, [[(f'{D.corto(k)} ≤{mp}%', {'size': 8})],
              [((('✓ ' if hit else '✗ ') + pct(real)) if done else ('próximo' if nxt else f'≤{mm} m'), {'size': 10})]],
          bold=True, color=BLACK if nxt else WHITE, align='c', anchor='m', space=2)
notes(sl, f'{ACT[0].capitalize()} cerró en {pct(PCT)} (meta del mes ≤{META_MES}%: ' + ('cumplida' if META_OK else 'no alcanzada') + '). '
          'Corto plazo: los últimos 3 meses a la derecha. Largo plazo: el gráfico de 12 meses. Abajo, la hoja de ruta mes a mes.')

# ================================================================== 3. LOS EVENTOS QUE MÁS PESARON
TOP = D.EVENTOS_TOP.get(CUR, [])[:5]
if TOP:
    rep_m, prod_m = D.MESES[CUR]['rep'], D.MESES[CUR]['prod']
    sl = new_slide(); base(sl, '2 · LOS EVENTOS MÁS GRANDES', f'LOS {len(TOP)} EVENTOS QUE MÁS PESARON EN {ACT[0]}')
    mx = max(e[2] for e in TOP)
    for i, (proy, fecha, m, antes, origen, que) in enumerate(TOP):
        y = 1.20 + i * 0.665
        rect(sl, 0.45, y, 9.1, 0.62, PANEL if i % 2 == 0 else PANEL2)
        tb(sl, 0.50, y, 0.45, 0.62, str(i + 1), size=22, bold=True, color=ORANGE, align='c', anchor='m')
        tb(sl, 1.05, y + 0.05, 4.75, 0.24, [[(proy, {'bold': True, 'size': 11.5}), (f'   {fecha}   ·   ', {'color': GREY, 'size': 9}),
                                             (origen.upper(), {'color': ORANGE, 'bold': True, 'size': 8.5})]], color=WHITE)
        tb(sl, 1.05, y + 0.28, 4.75, 0.34, que, size=8.5, color=LIGHT)
        bw = max(2.45 * m / mx, 0.04)
        rect(sl, 5.95, y + 0.18, bw, 0.26, ORANGE if i == 0 else 'B4501A')
        tb(sl, 5.95 + bw + 0.08, y, 1.35, 0.62, [[(f'{num(m)} m', {'bold': True, 'size': 12}), (f'  {100 * m / rep_m:.0f}%', {'color': GREY, 'size': 9})]],
           color=WHITE, anchor='m')
    t5 = sum(e[2] for e in TOP); resto = rep_m - t5
    n_otros = D.EVENTOS_N.get(CUR, 0) - len(TOP)
    rect(sl, 0.45, 4.55, 9.1, 0.60, PANEL2, line=ORANGE)
    tb(sl, 0.62, 4.55, 8.8, 0.60, [[(f'Estos {len(TOP)} eventos suman {num(t5)} de los {num(rep_m)} m repetidos ({100 * t5 / rep_m:.0f}%). ', {'bold': True}),
                                    (f'Los otros {n_otros} eventos suman {num(resto)} m: sin estos {len(TOP)}, {ACT[0].lower()} habría quedado en '
                                     f'{pct(100 * resto / (prod_m + resto))} ({D.nombre(PREV).lower()}: {pct(PCT_ANT)}).', {})],
                                   [(PATRON_TOP, {'bold': True, 'color': ORANGE})]], size=9.5, color=WHITE, anchor='m', space=2)
    notes(sl, 'Los eventos más grandes del mes según el Control de Ploteo (un evento = mismo proyecto, día y motivo). '
              'Hablar del proceso donde nació cada uno, no de personas.')

# ================================================================== 4. LAS CAUSAS QUE MÁS SE REPITEN
REC, NS = D.recurrencia(W3)
sl = new_slide(); base(sl, '3 · LO QUE SE REPITE', 'LAS CAUSAS QUE MÁS SE REPITEN')
cols = [('CAUSA', 2.05, 'l')] + [(D.corto(k), 0.50, 'c') for k in W3] + [('3 MESES', 0.66, 'c'), ('REIMPR.', 0.72, 'c'), ('METROS', 0.72, 'c')]
X0, Y0, RH = 0.45, 1.55, 0.40
xs = [X0]
for _, w, _ in cols:
    xs.append(xs[-1] + w)
tb(sl, xs[1], 1.25, xs[5] - xs[1], 0.25, 'PEDIDOS EN EL CHAT', size=8, bold=True, color=GREY, align='c')
tb(sl, xs[5], 1.25, xs[7] - xs[5], 0.25, 'PLOTEO · 3 MESES', size=8, bold=True, color=GREY, align='c')
rect(sl, X0, Y0, xs[-1] - X0, 0.36, ORANGE)
for (t, w, al), x in zip(cols, xs):
    tb(sl, x + 0.08, Y0, w - 0.12, 0.36, t, size=8, bold=True, color=BLACK, align=al, anchor='m')
mx_tot = max(sum(f[1]) for f in REC); mx_n = max(f[2] for f in REC); mx_m = max(f[3] for f in REC)
filas = [(nom, ped, n, m, False) for nom, ped, n, m in REC] + [(NS[0] + ' (no es reproceso)', NS[1], NS[2], NS[3], True)]
sm = (sum(D.REIMPRESIONES_MES[k][0][-1] for k in W3), sum(D.REIMPRESIONES_MES[k][1][-1] for k in W3))
filas.append(('Sin motivo en el ploteo', None, sm[0], sm[1], True))
for i, (nom, ped, n, m, gris) in enumerate(filas):
    y = Y0 + 0.40 + i * RH
    rect(sl, X0, y, xs[-1] - X0, RH - 0.04, PANEL if i % 2 == 0 else PANEL2)
    celdas = [(nom, GREY if gris else WHITE, not gris)]
    if ped is None:
        celdas += [('—', GREY, False)] * 4
    else:
        celdas += [(str(v), GREY if gris else (WHITE if j == len(ped) - 1 else LIGHT), not gris and j == len(ped) - 1) for j, v in enumerate(ped)]
        celdas += [(str(sum(ped)), GREY if gris else (ORANGE if sum(ped) == mx_tot else WHITE), not gris)]
    celdas += [(str(n), GREY if gris else (ORANGE if n == mx_n else WHITE), not gris and n == mx_n),
               (num(m), GREY if gris else (ORANGE if m == mx_m else WHITE), not gris and m == mx_m)]
    for (t, w, al), x, (txt, col, b) in zip(cols, xs, celdas):
        tb(sl, x + 0.08, y, w - 0.12, RH - 0.04, txt, size=(8.5 if gris else 9.5) if al == 'l' else 10.5, bold=b, color=col, align=al,
           anchor='m', italic=gris)
tb(sl, X0, 4.88, 5.65, 0.42, ['Perdidas o dañadas en taller = piezas ya sublimadas que se perdieron o se echaron a perder (pendientes después de '
                             'sublimar + errores de confección). No salieron = piezas que nunca se imprimieron ni armaron: no son reproceso.',
                             'Pedidos: chat PENDIENTES PMK. Reimpresiones y metros: Control de Ploteo. Naranja = el mayor de cada columna.'],
   size=6.5, color=GREY, italic=True)
X = 6.30
for i, (col, tit, txt) in enumerate(RECURRENTES[:4]):
    y = 1.25 + i * 0.93
    rect(sl, X, y, 3.30, 0.86, PANEL)
    rect(sl, X, y, 0.06, 0.86, col)
    tb(sl, X + 0.18, y + 0.07, 3.05, 0.22, tit, size=8.5, bold=True, color=col)
    tb(sl, X + 0.18, y + 0.29, 3.05, 0.56, txt, size=8.5, color=LIGHT)
notes(sl, 'Dos miradas: cuántas veces aparece cada causa (pedidos del chat) y cuántos metros nos costó (Control de Ploteo). '
          'Los pendientes se separan: si la pieza ya estaba sublimada y se perdió o dañó en taller, es reproceso; si nunca salió '
          'en la mesa, no lo es (hay que hacerla por primera vez). '
          f'{sm[0]} reimpresiones del ploteo ({num(sm[1])} m) no tienen motivo: pedir que se registre siempre.')

# ================================================================== 5. PUNTOS DE MEJORA: EL TRABAJO
sl = new_slide(); base(sl, '4 · PUNTOS DE MEJORA', 'CÓMO EVITAMOS EL PRÓXIMO REPROCESO')
ETAPAS = ['DISEÑO / FICHA', 'IMPRESIÓN', 'ARMADO DE MESA', 'SUBLIMACIÓN', 'CORTE', 'CONFECCIÓN']
bw, gap = 1.25, 0.32
for i, et in enumerate(ETAPAS):
    x = 0.45 + i * (bw + gap)
    rect(sl, x, 1.25, bw, 0.62, PANEL)
    rect(sl, x, 1.25, bw, 0.05, GREEN)
    tb(sl, x + 0.04, 1.36, bw - 0.08, 0.25, et, size=9, bold=True, align='c')
    tb(sl, x + 0.04, 1.60, bw - 0.08, 0.22, '✓ revisado', size=8.5, bold=True, color=GREEN, align='c')
    if i:
        tb(sl, x - gap, 1.25, gap, 0.62, '→', size=14, bold=True, color=ORANGE, align='c', anchor='m')
tb(sl, 0.45, 1.98, 9.1, 0.25, 'Revisamos cada proyecto en la etapa en que está, antes de pasarlo a la siguiente.',
   size=10, color=GREY, italic=True)
for i, (tit, parrafos, dato) in enumerate(PUNTOS_TRABAJO):
    x = 0.45 + i * 4.65
    rect(sl, x, 2.40, 4.45, 2.55, PANEL)
    rect(sl, x, 2.40, 4.45, 0.06, ORANGE)
    tb(sl, x + 0.22, 2.55, 0.5, 0.55, str(i + 1), size=30, bold=True, color=ORANGE)
    tb(sl, x + 0.80, 2.64, 3.45, 0.3, tit, size=13, bold=True)
    tb(sl, x + 0.80, 3.02, 3.45, 1.15, parrafos, size=11, color=LIGHT, space=5)
    rect(sl, x + 0.22, 4.28, 4.01, 0.52, PANEL2)
    tb(sl, x + 0.35, 4.28, 3.78, 0.52, dato, size=9.5, bold=True, color=ORANGE, anchor='m')
notes(sl, 'Puntos de mejora en el trabajo. (1) Revisar cada proyecto según la etapa en que está: un pendiente que no pasa a la '
          'etapa siguiente es un reproceso que no ocurre. (2) Diseño: criterios comunes para toda el área; '
          'ningún criterio debe depender de que solo algunos lo conozcan.')

# ================================================================== 6. PUNTOS DE MEJORA: NUESTRO DÍA
sl = new_slide(); base(sl, '4 · PUNTOS DE MEJORA', 'NUESTRO DÍA: HORARIOS Y PLANIFICACIÓN')
bloques = [([HORA_LLEGADA], 'LLEGADA', 'Todo el equipo de producción'),
           ([REUNION[1]], 'REUNIÓN DE PLANIFICACIÓN', REUNION[0]),
           (COLACION, 'COLACIÓN', 'En dos turnos')]
for i, (horas, lab, sub) in enumerate(bloques):
    x = 0.45 + i * 3.1
    rect(sl, x, 1.25, 2.9, 1.30, PANEL)
    rect(sl, x, 1.25, 0.06, 1.30, ORANGE)
    tb(sl, x + 0.25, 1.32, 2.5, 0.62, horas, size=30 if len(horas) == 1 else 15, bold=True, color=ORANGE, anchor='m')
    tb(sl, x + 0.25, 1.98, 2.5, 0.25, lab, size=10.5, bold=True)
    tb(sl, x + 0.25, 2.22, 2.5, 0.25, sub, size=9.5, color=GREY)
tb(sl, 0.45, 2.80, 9.1, 0.25, f'A LA REUNIÓN DE LAS {REUNION[1]} LLEGAMOS CLAROS EN TRES PREGUNTAS', size=10.5, bold=True, color=ORANGE)
for i, q in enumerate(TRES_PREGUNTAS):
    x = 0.45 + i * 3.1
    rect(sl, x, 3.12, 2.9, 1.30, PANEL)
    tb(sl, x + 0.18, 3.12, 0.5, 1.30, str(i + 1), size=30, bold=True, color=ORANGE, anchor='m')
    tb(sl, x + 0.70, 3.12, 2.05, 1.30, q, size=13, bold=True, anchor='m')
tb(sl, 0.45, 4.62, 9.1, 0.3, 'Si algo nos impide avanzar, la reunión es el momento para decirlo y resolverlo juntos.',
   size=10.5, color=LIGHT, italic=True)
notes(sl, f'Reforzar con todo el equipo de producción: llegada a las {HORA_LLEGADA}; colación en dos turnos '
          f'({COLACION[0]} y {COLACION[1]}). Reunión de planificación {REUNION[0].lower()} a las {REUNION[1]}: '
          'cada uno llega con sus tres respuestas claras.')

# ================================================================== 7. MENSAJE FINAL
sl = new_slide(); base(sl, None, None, tag=False)
panel = rect(sl, 0.85, 0.75, 8.3, 2.95, BAND)
write(panel, [[(FINAL[0], {'size': 34, 'bold': True})], [(' ', {'size': 8})], [(FINAL[1], {'size': 16})],
              [(FINAL[2], {'size': 16, 'bold': True})], [(' ', {'size': 8})], [(AGRADECIMIENTO, {'size': 14, 'italic': True})]],
      color=WHITE, align='c', anchor='m', space=2)
panel.text_frame.margin_left = panel.text_frame.margin_right = E(0.3)
tb(sl, 0.85, 3.92, 8.3, 0.3, [[(MEJORA_CONTINUA[0], {}), (MEJORA_CONTINUA[1], {'bold': True, 'color': ORANGE})]],
   size=14, color=WHITE, align='c')
tb(sl, 0.85, 4.35, 8.3, 0.35, DESAFIO, size=15, bold=True, color=ORANGE, align='c')
tb(sl, 0.85, 4.92, 8.3, 0.25, 'UN CLUB, UNA FAMILIA', size=10, bold=True, color=GREY, align='c')
notes(sl, f'RESULTADO DEL MES: {ESTADO} ({pct(PCT_ANT)} → {pct(PCT)}).\n\n'
          'SIEMPRE, cualquiera sea el resultado: agradecer a cada uno su dedicación e invitar a seguir mejorando '
          '(mejora continua: siempre hay algo que podemos mejorar).\n\n'
          'CÓMO ELEGIR EL MENSAJE CADA MES (comparar el % de reproceso con el mes anterior):\n'
          '• MEJORÓ (bajó 0,5 puntos o más) → felicitar (panel verde).\n'
          '• SE MANTUVO (cambio menor a 0,5 puntos) → invitar a mejorar (panel naranja): "Mantuvimos el nivel. Vamos por más."\n'
          '• NO FUE LO ESPERADO (subió más de 0,5 puntos) → reflexión constructiva (panel azul): "Este mes nos costó, y está bien decirlo."\n\n'
          'NO SE MUESTRA AL EQUIPO: costos en pesos, ventas, nombres asociados a errores ni detalles de metodología.')

lst = prs.slides._sldIdLst
for sid in list(lst)[:N_ORIG]:
    rid = sid.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
    lst.remove(sid); prs.part.drop_rel(rid)
prs.core_properties.title = f'PMK Equipo Producción — {MES.title()}'
prs.save(OUT)
print('saved', OUT, ESTADO, len(prs.slides))
