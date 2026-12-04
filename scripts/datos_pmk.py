"""Datos mensuales PMK (fuente: Control de Ploteo + chat PENDIENTES PMK, vía PMK_Maestro_2026.xlsx).
Para un mes nuevo: agregar una entrada en MESES (y sus causas en CAUSAS_MES) y cambiar MES_ACTUAL.
Los informes usan: corto plazo = últimos 3 meses; largo plazo = ventana de 12 meses."""

MES_ACTUAL = '2026-11'
INICIO_REGISTRO = '2026-05'

NOMBRES = {1: 'ENERO', 2: 'FEBRERO', 3: 'MARZO', 4: 'ABRIL', 5: 'MAYO', 6: 'JUNIO', 7: 'JULIO', 8: 'AGOSTO',
           9: 'SEPTIEMBRE', 10: 'OCTUBRE', 11: 'NOVIEMBRE', 12: 'DICIEMBRE'}
CORTOS = {1: 'ENE', 2: 'FEB', 3: 'MAR', 4: 'ABR', 5: 'MAY', 6: 'JUN', 7: 'JUL', 8: 'AGO', 9: 'SEP', 10: 'OCT', 11: 'NOV', 12: 'DIC'}

# prod/rep/antes en metros (Control de Ploteo); ev = pedidos en el chat; pr = prendas; est = mes estimado
MESES = {
    '2026-05': dict(prod=1889.90, rep=133.00, antes=11.95, ev=25, pr=50),
    '2026-06': dict(prod=1863.85, rep=148.95, antes=9.05, ev=55, pr=157),
    '2026-07': dict(prod=1901.00, rep=245.00, antes=13.23, ev=48, pr=286, est=True),
    '2026-08': dict(prod=1722.03, rep=278.87, antes=10.24, ev=57, pr=198),
    '2026-09': dict(prod=2097.76, rep=127.13, antes=5.91, ev=51, pr=354),
    '2026-10': dict(prod=2195.03, rep=94.72, antes=10.13, ev=28, pr=171),
    '2026-11': dict(prod=2182.46, rep=253.61, antes=94.81, ev=28, pr=325),
}

CATEGORIAS = ['Mesa/Papel', 'Sublimación', 'Pendiente', 'Faltó imp.', 'Corte', 'Confección', 'Diseño/Ficha']
# pedidos del chat por causa (orden de CATEGORIAS)
CAUSAS_MES = {
    '2026-08': [15, 12, 12, 5, 4, 4, 5],
    '2026-09': [10, 12, 7, 2, 7, 6, 7],
    '2026-10': [3, 7, 9, 2, 6, 1, 0],
    '2026-11': [3, 5, 10, 4, 1, 1, 4],
}
# meses sin desglose mensual completo, sólo agregado (mayo–julio)
CAUSAS_AGREGADAS = {('2026-05', '2026-07'): [55, 36, 11, 6, 9, 7, 4]}

# hoja de ruta: meta % y metros por mes
METAS = {'2026-09': (11, 235), '2026-10': (8, 165), '2026-11': (6, 121), '2026-12': (5, 100)}
META_FINAL = 5

# uso de la línea ETAPA en el chat (registros con ETAPA / total)
ETAPA_CHAT = {'2026-10': (24, 28), '2026-11': (28, 28)}

COSTO_M_COMPLETO, COSTO_M_ANTES = 6000, 2400   # $6.000/m = tela 40% + mesa/ploteo 40% + sublimación 20%

# ------------------------------------------------------------------ Control de Ploteo (salida de analisis_ploteo.py)
# reimpresiones por causa: ([filas], [metros]) en el orden de CATEGORIAS + 'Sin motivo'
# (la causa sale del motivo registrado; si no hay motivo, del área responsable)
CATEGORIAS_PLOTEO = CATEGORIAS + ['Sin motivo']
REIMPRESIONES_MES = {
    '2026-08': ([20, 16, 3, 11, 4, 6, 13, 3], [130.5, 16.9, 3.8, 10.6, 20.9, 4.6, 81.4, 10.1]),
    '2026-09': ([12, 9, 3, 3, 8, 11, 7, 5], [64.0, 9.2, 2.4, 2.6, 16.4, 20.3, 9.3, 2.8]),
    '2026-10': ([12, 6, 2, 4, 7, 5, 2, 2], [25.3, 30.6, 5.6, 7.4, 11.9, 2.5, 6.4, 5.0]),
    '2026-11': ([14, 6, 0, 7, 6, 9, 7, 18], [48.7, 12.4, 0, 6.2, 4.9, 3.9, 151.3, 26.1]),
}
# eventos de reproceso del mes (un evento = mismo proyecto, mismo día y mismo motivo en el Control de Ploteo)
EVENTOS_N = {'2026-11': 66}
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
# pedidos "Pendiente" del chat con ETAPA antes de sublimar: piezas que no salieron en la mesa (nunca se imprimieron).
# No son reproceso: se suman a "Faltó imp." en el grupo NO_SALIERON. Los "Pendiente" después de sublimar se perdieron
# o dañaron en taller y sí son reproceso.
PEND_ANTES_MES = {'2026-09': 0, '2026-10': 3, '2026-11': 1}
# grupos para leer recurrencia (unen las categorías del chat y del ploteo)
GRUPOS = [('Perdidas o dañadas en taller', ['Pendiente', 'Confección']), ('Sublimación', ['Sublimación']),
          ('Armado de mesa / papel', ['Mesa/Papel']), ('Corte', ['Corte']), ('Diseño, archivo, molde o ficha', ['Diseño/Ficha'])]
NO_SALIERON = ('No salieron: nunca se imprimieron', ['Faltó imp.'])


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


def pedidos_grupo(k, cs):
    v = sum(CAUSAS_MES[k][CATEGORIAS.index(c)] for c in cs)
    if 'Pendiente' in cs:
        v -= PEND_ANTES_MES.get(k, 0)
    if 'Faltó imp.' in cs:
        v += PEND_ANTES_MES.get(k, 0)
    return v


def recurrencia(keys):
    """Grupos de reproceso: (nombre, pedidos del chat por mes, reimpresiones en ploteo, metros en ploteo), de mayor a menor
    en pedidos; y aparte la fila NO_SALIERON (piezas que nunca se imprimieron: no son reproceso)."""
    def fila(nom, cs):
        n = sum(REIMPRESIONES_MES[k][0][CATEGORIAS_PLOTEO.index(c)] for k in keys for c in cs)
        m = sum(REIMPRESIONES_MES[k][1][CATEGORIAS_PLOTEO.index(c)] for k in keys for c in cs)
        return (nom, [pedidos_grupo(k, cs) for k in keys], n, m)
    return sorted((fila(*g) for g in GRUPOS), key=lambda f: -sum(f[1])), fila(*NO_SALIERON)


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
