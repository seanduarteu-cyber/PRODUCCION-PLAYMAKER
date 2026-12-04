"""Análisis mensual del Control de Ploteo (.xlsb, hoja Registro) para datos_pmk.py.
Imprime: totales por tipo, reimpresiones por causa de los últimos meses (REIMPRESIONES_MES) y los eventos de reproceso
más grandes del mes (candidatos para EVENTOS_TOP: revisar texto y etapa contra el chat antes de copiarlos).
Uso: python3 -I analisis_ploteo.py <Control_Ploteo.xlsb> <AAAA-MM> [n_meses=4] [top=10]"""
import collections, datetime, re, sys, unicodedata
from pyxlsb import open_workbook, convert_date

CATS = ['Mesa/Papel', 'Sublimación', 'Pendiente', 'Faltó imp.', 'Corte', 'Confección', 'Diseño/Ficha', 'Sin motivo']
POR_MOTIVO = {'Error en mesa': 'Mesa/Papel', 'Falla de impresión / banding': 'Mesa/Papel', 'Error en sublimación': 'Sublimación',
              'Pendientes de taller': 'Pendiente', 'Falta de paño': 'Faltó imp.', 'Error de corte': 'Corte',
              'Error de confección': 'Confección', 'Archivo / diseño incorrecto': 'Diseño/Ficha', 'Error de ficha': 'Diseño/Ficha',
              'Error de molde': 'Diseño/Ficha'}
POR_AREA = {'Sublimación': 'Sublimación', 'Mesa': 'Mesa/Papel', 'Ploteo': 'Mesa/Papel', 'Confección': 'Confección', 'Corte': 'Corte',
            'Ventas': 'Diseño/Ficha', 'Diseño': 'Diseño/Ficha', 'Molde': 'Diseño/Ficha'}


def fecha(v):
    if isinstance(v, (int, float)):
        return convert_date(v)
    if isinstance(v, str):
        for f in ('%Y-%m-%d', '%d-%m-%Y'):
            try:
                return datetime.datetime.strptime(v.strip()[:10], f)
            except ValueError:
                pass
    return None


def leer(path):
    rows = []
    with open_workbook(path) as wb, wb.get_sheet('Registro') as sh:
        for i, row in enumerate(sh.rows(), start=1):
            if i < 5:
                continue
            v = [c.v for c in row] + [None] * 20
            d, m = fecha(v[0]), v[14]
            if d is None or not isinstance(m, (int, float)):
                continue
            rows.append(dict(fila=i, fecha=d, mes=f'{d.year:04d}-{d.month:02d}', ot=v[1], cliente=str(v[2] or '').strip(), tipo=v[4],
                             motivo=v[5], area=v[6], obs=str(v[13] or '').replace('Detalle:', '').replace('Detalles:', '').strip(), metros=m))
    return rows


def causa(r):
    return POR_MOTIVO.get(r['motivo']) or POR_AREA.get(r['area']) or 'Sin motivo'


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'\s+', ' ', s).strip()


def main():
    path, mes = sys.argv[1], sys.argv[2]
    n_meses = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    top = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    rows = leer(path)
    y, m = map(int, mes.split('-'))
    meses = [f'{(y * 12 + m - 1 - i) // 12:04d}-{(y * 12 + m - 1 - i) % 12 + 1:02d}' for i in range(n_meses - 1, -1, -1)]

    tot = collections.defaultdict(float)
    for r in rows:
        if r['mes'] == mes:
            tot[str(r['tipo'])] += r['metros']
    print(f'== {mes}: metros por tipo', {k: round(v, 2) for k, v in sorted(tot.items())})

    print('\nREIMPRESIONES_MES = {   # (filas, metros) por causa, orden:', CATS)
    for k in meses:
        rep = [r for r in rows if r['mes'] == k and r['tipo'] == 'Reproceso']
        n = [sum(1 for r in rep if causa(r) == c) for c in CATS]
        mt = [round(sum(r['metros'] for r in rep if causa(r) == c), 1) for c in CATS]
        print(f"    '{k}': ({n}, {mt}),   # {len(rep)} filas, {sum(r['metros'] for r in rep):.2f} m")
    print('}')

    rep = [r for r in rows if r['mes'] == mes and r['tipo'] == 'Reproceso']
    ev = collections.defaultdict(lambda: dict(m=0.0, filas=[], r=None))
    for r in rep:   # un evento = mismo proyecto, mismo día y mismo motivo
        e = ev[(norm(r['cliente']), r['fecha'].date(), r['motivo'])]
        e['m'] += r['metros']; e['filas'].append(r['fila']); e['r'] = r
    total_rep = sum(r['metros'] for r in rep)
    print(f'\n== {len(ev)} eventos de reproceso en {mes} ({len(rep)} filas, {total_rep:.2f} m). Mayores:')
    acc = 0.0
    for i, e in enumerate(sorted(ev.values(), key=lambda e: -e['m'])[:top], 1):
        r = e['r']; acc += e['m']
        print(f"{i:2d}. {r['cliente'][:28]:28s} {r['fecha']:%d-%m}  {e['m']:7.2f} m  {100 * e['m'] / total_rep:4.1f}%  "
              f"acum {100 * acc / total_rep:4.1f}%  | {r['motivo']} | {r['area']} | {r['obs'][:70]} | filas {e['filas']}")


if __name__ == '__main__':
    main()
