"""Datos mensuales PMK (fuente: Control de Ploteo + chat PENDIENTES PMK, vía PMK_Maestro_2026.xlsx).
Para un mes nuevo: agregar una entrada en MESES (y sus causas en CAUSAS_MES) y cambiar MES_ACTUAL.
Los informes usan: corto plazo = últimos 3 meses; largo plazo = ventana de 12 meses."""

MES_ACTUAL = '2026-11'
INICIO_REGISTRO = '2026-05'

NOMBRES = {1: 'ENERO', 2: 'FEBRERO', 3: 'MARZO', 4: 'ABRIL', 5: 'MAYO', 6: 'JUNIO', 7: 'JULIO', 8: 'AGOSTO',
           9: 'SEPTIEMBRE', 10: 'OCTUBRE', 11: 'NOVIEMBRE', 12: 'DICIEMBRE'}
CORTOS = {1: 'ENE', 2: 'FEB', 3: 'MAR', 4: 'ABR', 5: 'MAY', 6: 'JUN', 7: 'JUL', 8: 'AGO', 9: 'SEP', 10: 'OCT', 11: 'NOV', 12: 'DIC'}

# prod/rep/antes en metros (Control de Ploteo); ev = pedidos en el chat; pr = prendas; est = mes estimado.
# Las piezas que nunca salieron (no venían en la mesa o la impresión, falta de paño, no ingresadas en la ficha) NO son
# reproceso: sus metros están sumados a prod y sus pedidos no cuentan en ev/pr (ver NO_SALIERON_MES).
MESES = {
    '2026-05': dict(prod=1898.35, rep=124.55, antes=3.50, ev=20, pr=43),
    '2026-06': dict(prod=1870.40, rep=142.40, antes=2.50, ev=51, pr=132),
    '2026-07': dict(prod=1911.85, rep=234.15, antes=3.18, ev=44, pr=235, est=True),
    '2026-08': dict(prod=1734.53, rep=266.37, antes=0.00, ev=49, pr=172),
    '2026-09': dict(prod=2100.73, rep=124.16, antes=2.94, ev=46, pr=338),
    '2026-10': dict(prod=2204.76, rep=84.99, antes=2.96, ev=22, pr=68),
    '2026-11': dict(prod=2190.72, rep=245.35, antes=92.06, ev=22, pr=303),
}
# piezas que nunca salieron (no son reproceso): (pedidos del chat, filas del ploteo, metros). Julio: metros estimados.
NO_SALIERON_MES = {
    '2026-05': (5, 7, 8.45), '2026-06': (4, 9, 6.55), '2026-07': (4, None, 10.85), '2026-08': (8, 12, 12.50),
    '2026-09': (5, 4, 2.97), '2026-10': (6, 9, 9.73), '2026-11': (6, 10, 8.26),
}

CATEGORIAS = ['Mesa/Papel', 'Sublimación', 'Pendiente', 'Corte', 'Confección', 'Diseño/Ficha']
# pedidos del chat por causa (orden de CATEGORIAS). "Pendiente" = pieza ya sublimada que se perdió o dañó en taller.
CAUSAS_MES = {
    '2026-08': [13, 12, 11, 4, 4, 5],
    '2026-09': [7, 12, 7, 7, 6, 7],
    '2026-10': [2, 7, 6, 6, 1, 0],
    '2026-11': [3, 5, 9, 1, 1, 3],
}
# meses sin desglose mensual completo, sólo agregado (mayo–julio)
CAUSAS_AGREGADAS = {('2026-05', '2026-07'): [48, 36, 11, 9, 7, 4]}

# hoja de ruta: meta % y metros por mes
METAS = {'2026-09': (11, 235), '2026-10': (8, 165), '2026-11': (6, 121), '2026-12': (5, 100)}
META_FINAL = 5

# uso de la línea ETAPA en el chat (registros con ETAPA / total)
ETAPA_CHAT = {'2026-10': (24, 28), '2026-11': (28, 28)}

COSTO_M_COMPLETO, COSTO_M_ANTES = 6000, 2400   # $6.000/m = tela 40% + mesa/ploteo 40% + sublimación 20%

# ------------------------------------------------------------------ Control de Ploteo (salida de analisis_ploteo.py)
# reimpresiones por causa, sin piezas que nunca salieron: ([filas], [metros]) en el orden de CATEGORIAS + 'Sin motivo'
# (la causa sale del motivo registrado; si no hay motivo, del área responsable)
CATEGORIAS_PLOTEO = CATEGORIAS + ['Sin motivo']
REIMPRESIONES_MES = {
    '2026-08': ([19, 16, 4, 4, 6, 12, 3], [129.2, 16.9, 4.0, 20.9, 4.6, 80.7, 10.1]),
    '2026-09': ([11, 9, 3, 8, 11, 7, 5], [63.6, 9.2, 2.4, 16.4, 20.3, 9.3, 2.8]),
    '2026-10': ([10, 6, 1, 7, 3, 2, 2], [23.7, 30.6, 5.4, 11.9, 2.1, 6.4, 5.0]),
    '2026-11': ([14, 6, 0, 6, 8, 6, 17], [48.7, 12.4, 0, 4.9, 3.7, 150.5, 25.1]),
}
# eventos de reproceso del mes (un evento = mismo proyecto, mismo día y mismo motivo en el Control de Ploteo)
EVENTOS_N = {'2026-11': 56}
# los más grandes: (proyecto, fecha, metros, metros frenados antes de sublimar, origen, qué pasó)
EVENTOS_TOP = {
    '2026-11': [
        ('Grupo Dragón', '04-11', 108.3, 92.055, 'Confirmación del pedido',
         'Pasó a producción sin el OK del cliente: se repitieron frentes y mangas de 200 camisetas (170 alcanzaron a frenarse antes de sublimar).'),
        ('THX Agility', '20-11', 19.0, 0, 'Archivo / diseño', 'El diseño impreso tenía diferencias con el montaje.'),
        ('Blavitgul', '03-11', 13.0, 0, 'Molde', 'Se usó un molde incorrecto en la mesa. El 25-11 sumó 8 m más por un archivo incorrecto.'),
        ('Hockey Pumas', '30-11', 13.0, 0, 'Molde',
         'Se entregó a corte un molde incorrecto (el 18-11 ya se había repetido una camiseta cortada con otro molde).'),
        ('Slam', '30-11', 8.3, 0, 'Armado de mesa', 'Error de diseño al armar la mesa.'),
    ],
}
# grupos para leer recurrencia (unen las categorías del chat y del ploteo)
GRUPOS = [('Perdidas o dañadas en taller', ['Pendiente', 'Confección']), ('Sublimación', ['Sublimación']),
          ('Armado de mesa / papel', ['Mesa/Papel']), ('Corte', ['Corte']), ('Diseño, archivo, molde o ficha', ['Diseño/Ficha'])]


# ------------------------------------------------------------------ cálculos
def ym(key):
    y, m = key.split('-'); return int(y), int(m)


def shift(key, n):
    y, m = ym(key); t = y * 12 + (m - 1) + n
    return f'{t // 12:04d}-{t % 12 + 1:02d}'


def nombre(key):
    return NOMBRES[ym(key)[1]]


def corto(key, con_anio=False):
    y, m = ym(key)
    c = CORTOS[m] + ('*' if MESES.get(key, {}).get('est') else '')
    return f'{c} {str(y)[2:]}' if con_anio else c


def pct(key):
    d = MESES[key]; return 100 * d['rep'] / (d['prod'] + d['rep'])


def costo(key):
    d = MESES[key]; return d['antes'] * COSTO_M_ANTES + (d['rep'] - d['antes']) * COSTO_M_COMPLETO


def ventana(n, hasta=None):
    hasta = hasta or MES_ACTUAL
    return [shift(hasta, -i) for i in range(n - 1, -1, -1)]


def total(keys):
    ks = [k for k in keys if k in MESES]
    t = {f: sum(MESES[k][f] for k in ks) for f in ('prod', 'rep', 'antes', 'ev', 'pr')}
    t['pct'] = 100 * t['rep'] / (t['prod'] + t['rep']) if ks else None
    t['costo'] = sum(costo(k) for k in ks)
    t['meses'] = len(ks)
    return t


def causas_total(keys):
    tot = [0] * len(CATEGORIAS)
    for k in keys:
        if k in CAUSAS_MES:
            tot = [a + b for a, b in zip(tot, CAUSAS_MES[k])]
    for (a, b), v in CAUSAS_AGREGADAS.items():
        if all(k in keys for k in ventana(ym(b)[1] - ym(a)[1] + 1, b)):
            tot = [x + y for x, y in zip(tot, v)]
    return tot


def costo_evento(e):
    return e[3] * COSTO_M_ANTES + (e[2] - e[3]) * COSTO_M_COMPLETO


def recurrencia(keys):
    """Grupos de reproceso: (nombre, pedidos del chat por mes, reimpresiones en ploteo, metros en ploteo), de mayor a menor
    en pedidos; y aparte las piezas que nunca salieron (no son reproceso)."""
    out = []
    for nom, cs in GRUPOS:
        ped = [sum(CAUSAS_MES[k][CATEGORIAS.index(c)] for c in cs) for k in keys]
        n = sum(REIMPRESIONES_MES[k][0][CATEGORIAS_PLOTEO.index(c)] for k in keys for c in cs)
        m = sum(REIMPRESIONES_MES[k][1][CATEGORIAS_PLOTEO.index(c)] for k in keys for c in cs)
        out.append((nom, ped, n, m))
    ns = ('No salieron: nunca se imprimieron', [NO_SALIERON_MES[k][0] for k in keys],
          sum(NO_SALIERON_MES[k][1] or 0 for k in keys), sum(NO_SALIERON_MES[k][2] for k in keys))
    return sorted(out, key=lambda f: -sum(f[1])), ns


def semaforo(p):
    return 'verde' if p < 7 else ('naranja' if p <= 10 else 'rojo')


def fmt_num(v, dec=0):
    s = f'{v:,.{dec}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def fmt_pct(v):
    return fmt_num(v, 1) + '%'


def fmt_clp(v):
    return '$' + fmt_num(round(v))


if __name__ == '__main__':
    for k in ventana(12):
        print(k, corto(k, True), round(pct(k), 2) if k in MESES else '—', round(costo(k)) if k in MESES else '')
    print('3m', total(ventana(3)))
    print('12m', total(ventana(12)))
    print('causas 12m', causas_total(ventana(12)), sum(causas_total(ventana(12))))
