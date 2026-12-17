#!/usr/bin/env python3
"""Arma los catálogos PDF de Playmaker desde los datos de ventas/catalogos/datos/.

Uso:
    python3 ventas/catalogos/construir.py futbol      # un catálogo
    python3 ventas/catalogos/construir.py todos       # todos los que estén en DISCIPLINAS

Fuente única: datos/comun.yaml (módulos C1–C8) y datos/presentacion_salida.yaml (módulo PS) son los mismos para
todos los catálogos; datos/<disciplina>.yaml trae portada, prendas y packs. Al corregir un dato, se vuelve a correr
este script y se reemplazan los PDF en OneDrive con el mismo nombre (así el link no cambia).

Salida: salida/<archivo>.pdf y salida/Pendientes_<Disciplina>.md (todo lo que falta: datos y fotos).
Fotos: si existe assets/fotos/<CÓDIGO>.jpg (o .png/.webp) se usa sola; si no, queda el espacio marcado.
Logos: assets/marca/imagotipo_blanco.svg, imagotipo_negro.svg, isotipo_blanco.svg, isotipo_negro.svg.
Fuente de títulos: si se copia Gothic CG Nº1 a assets/fuentes/ (archivo que empiece con "gothic"), se usa en vez de Oswald.
"""
import json
import math
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

import segno
import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup, escape
from PIL import Image
from pypdf import PdfReader, PdfWriter

RAIZ = Path(__file__).resolve().parent
DATOS, PLANT, ASSETS = RAIZ / 'datos', RAIZ / 'plantillas', RAIZ / 'assets'
SALIDA, BUILD = RAIZ / 'salida', RAIZ / '.build'

# catálogos por disciplina disponibles (se agregan a medida que se crean sus datos/<id>.yaml)
DISCIPLINAS = ['futbol']

ALTO_PAG, ALTO_HDR, ALTO_FTR = 1920, 150, 190


def cargar(nombre):
    return yaml.safe_load((DATOS / f'{nombre}.yaml').read_text(encoding='utf-8'))


class Registro:
    """Junta lo que queda POR CONFIRMAR y las fotos que faltan, con la página donde aparece."""

    def __init__(self):
        self.contexto = ''
        self.datos = []          # (página, texto)
        self.fotos = {}          # código -> {desc, paginas}

    def dato(self, texto):
        par = (self.contexto, texto)
        if par not in self.datos:
            self.datos.append(par)

    def foto(self, codigo, desc):
        f = self.fotos.setdefault(codigo, {'desc': desc, 'paginas': []})
        if self.contexto not in f['paginas']:
            f['paginas'].append(self.contexto)


class Catalogo:
    def __init__(self, disc_id):
        self.disc_id = disc_id
        self.comun = cargar('comun')
        self.ps = cargar('presentacion_salida')
        self.disc = cargar(disc_id)
        self.reg = Registro()
        self.build = BUILD / disc_id
        (self.build / 'img').mkdir(parents=True, exist_ok=True)
        self._iconos = {}

    # ------------------------------------------------------------------ ayudas para las plantillas
    def icono(self, nombre, clase=''):
        if nombre not in self._iconos:
            svg = (ASSETS / 'iconos' / f'{nombre}.svg').read_text(encoding='utf-8')
            svg = re.sub(r'<!--.*?-->', '', svg, flags=re.S).strip()
            self._iconos[nombre] = re.sub(r'\s+', ' ', svg)
        svg = self._iconos[nombre]
        if clase:
            svg = svg.replace('class="lucide', f'class="{clase} lucide', 1)
        return Markup(svg)

    def pc(self, nota=None, sello=False, registrar=True):
        if registrar and nota:
            self.reg.dato(nota)
        if sello:
            return Markup(f'<span class="pc sello">{escape(nota)}</span>')
        extra = f'<em>· {escape(nota)}</em>' if nota else ''
        return Markup(f'<span class="pc"><b>Por confirmar</b>{extra}</span>')

    def pc_registro(self, nota):
        self.reg.dato(nota)
        return ''

    def _archivo(self, carpeta, base, exts):
        for e in exts:
            p = ASSETS / carpeta / f'{base}.{e}'
            if p.exists():
                return p
        return None

    def foto(self, f, clase='', alto=None):
        codigo, desc = f['codigo'], f.get('descripcion', '')
        estilo = f' style="height:{alto}"' if alto else ''
        src = self._archivo('fotos', codigo, ['jpg', 'jpeg', 'png', 'webp'])
        if src:
            destino = self.build / 'img' / f'{codigo}.jpg'
            if not destino.exists() or destino.stat().st_mtime < src.stat().st_mtime:
                im = Image.open(src).convert('RGB')
                im.thumbnail((1200, 2100))
                im.save(destino, 'JPEG', quality=80, optimize=True, progressive=True)
            return Markup(f'<div class="foto {clase}"{estilo}><img class="real" src="img/{codigo}.jpg" alt=""></div>')
        self.reg.foto(codigo, desc)
        return Markup(f'<div class="foto {clase}"{estilo}><div class="ph">'
                      f'<div class="cod">FOTO · {escape(codigo)}</div><div class="desc">{escape(desc)}</div></div></div>')

    def logo(self, fondo):
        src = self._archivo('marca', f'imagotipo_{fondo}', ['svg', 'png'])
        if src:
            return Markup(f'<img class="logo-img" src="{src.as_uri()}" alt="Playmaker">')
        return Markup(f'<span class="logo-txt">{escape(self.comun["marca"]["nombre"])}</span>')

    def isotipo(self, fondo):
        src = self._archivo('marca', f'isotipo_{fondo}', ['svg', 'png'])
        if src:
            return Markup(f'<img src="{src.as_uri()}" alt="">')
        color = '#fff' if fondo == 'blanco' else '#000'
        return Markup(f'<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" fill="none" stroke="{color}" stroke-width="12"/></svg>')

    def wa(self, mensaje):
        num = self.comun['contacto'].get('whatsapp') or ''
        return f'https://wa.me/{num}?text={urllib.parse.quote(mensaje)}'

    def qr(self):
        if self.comun['contacto'].get('whatsapp'):
            url = self.wa(f'Hola, vi el catálogo de {self.disc["disciplina"]} y quiero cotizar')
            svg = segno.make(url, error='m').svg_inline(dark='#000', light=None, border=0, omitsize=True)
            return Markup(f'<div class="qr">{svg}</div>')
        return Markup('<div class="qr vacio"><b>QR de WhatsApp</b><span>Se genera solo al ingresar el número</span></div>')

    # ------------------------------------------------------------------ armado de páginas
    @staticmethod
    def _visibles(prendas):
        return [x for x in prendas if x.get('incluir', True)]

    def _pendientes_ficha(self, x):
        faltan = []
        if not x.get('descripcion'):
            faltan.append('descripción')
        if x.get('variantes') and not x['variantes'].get('confirmado'):
            faltan.append('variantes')
        if not (x.get('lineas') and x.get('telas') and x.get('personaliza')):
            faltan.append('líneas, telas y personalización')
        if not faltan:
            return None
        return ' · '.join(faltan)

    def paginas(self):
        D, disc = self.disc, self.disc['disciplina']
        prendas = self._visibles(D['prendas'])
        por_id = {x['id']: x for x in prendas}
        packs = [k for k in D['packs'] if k.get('incluir', True)]
        for k in packs:
            k['incluye_prendas'] = [por_id[i] for i in (k.get('incluye') or []) if i in por_id]
        ps_prendas = self._visibles(self.ps['prendas'])
        for i, x in enumerate(prendas + ps_prendas, 1):
            x['pendientes_ficha'] = self._pendientes_ficha(x)
            x['num'] = f'{i:02d}'

        P = []

        def add(tipo, seccion, ancla, titulo, **kw):
            P.append(dict(tipo=tipo, seccion=seccion, ancla=ancla, titulo=titulo, **kw))

        add('portada', None, 'portada', 'Portada')
        add('quienes', 'Quiénes somos', 'quienes-somos', 'Quiénes somos')
        add('indice', disc, 'indice', 'Índice')
        # vitrina: altura de miniaturas según cuántas prendas haya
        grupos = [dict(nombre=g, prendas=[x for x in prendas if x['grupo'] == g]) for g in D['grupos']]
        grupos = [g for g in grupos if g['prendas']]
        filas = sum(math.ceil(len(g['prendas']) / 2) for g in grupos)
        alto_mini = int(min(420, (ALTO_PAG - ALTO_HDR - ALTO_FTR - 170 - len(grupos) * 120 - filas * 100
                                  - (filas - len(grupos)) * 40) / filas))
        add('vitrina', disc, 'prendas', f'Prendas de {disc.lower()}', grupos=grupos, alto_mini=alto_mini)
        for x in prendas:
            pack_de = next((k['id'] for k in packs if x['id'] in (k.get('incluye') or [])), None)
            add('ficha', disc, f'prenda-{x["id"]}', x['nombre'], prenda=x, pack_de=pack_de, padre='prendas', grupo=x['grupo'])
        for k in packs:
            add('pack', f'{disc} · Packs', f'pack-{k["id"]}', k.get('nombre') or 'Pack por confirmar', pack=k, padre='packs')
        add('ps_apertura', self.ps['titulo'], 'presentacion-salida', self.ps['titulo'])
        for x in ps_prendas:
            add('ficha', self.ps['titulo'], f'ps-{x["id"]}', x['nombre'], prenda=x, pack_de=None, padre='ps', grupo='Presentación')
        add('lineas', 'Líneas', 'lineas', 'Líneas plata, oro y diamante')
        add('telas', 'Telas', 'telas', 'Telas')
        add('personalizacion', 'Personalización', 'personalizacion', 'Personalización')
        add('proceso', 'Cómo trabajamos', 'como-trabajamos', 'Cómo trabajamos')
        add('royalty', 'Royalty', 'royalty', 'Royalty para el club')
        add('minimo', 'Pedido mínimo', 'pedido-minimo', 'Pedido mínimo')
        add('contacto', 'Contacto', 'contacto', 'Contacto')
        for i, p in enumerate(P, 1):
            p['n'], p['total'] = i, len(P)

        self.anclas = {p['ancla']: p['n'] for p in P}
        primer_pack = f'pack-{packs[0]["id"]}' if packs else 'prendas'
        indice = [
            dict(titulo=f'Prendas de {disc.lower()}', icono='shirt', ancla='prendas'),
            dict(titulo='Packs', icono='package', ancla=primer_pack),
            dict(titulo='Presentación y salida', icono='users', ancla='presentacion-salida'),
            dict(titulo='Líneas plata, oro y diamante', icono='layers', ancla='lineas'),
            dict(titulo='Telas', icono='waves', ancla='telas'),
            dict(titulo='Personalización', icono='palette', ancla='personalizacion'),
            dict(titulo='Cómo trabajamos', icono='list-ordered', ancla='como-trabajamos'),
            dict(titulo='Royalty para el club', icono='wallet', ancla='royalty'),
            dict(titulo='Pedido mínimo', icono='hash', ancla='pedido-minimo'),
            dict(titulo='Cotiza', icono='message-circle', ancla='contacto'),
        ]
        C = self.comun['contacto']
        canales = [
            dict(nombre='Instagram', icono='at-sign', valor=f'@{C["instagram"]}' if C.get('instagram') else None,
                 url=f'https://instagram.com/{C["instagram"]}' if C.get('instagram') else None),
            dict(nombre='Correo', icono='mail', valor=C.get('correo'), url=f'mailto:{C["correo"]}' if C.get('correo') else None),
            dict(nombre='Web', icono='globe', valor=C.get('web'), url=f'https://{C["web"]}' if C.get('web') else None),
        ]
        t = self.ps['titulo'].split(' ', 1)
        ps = dict(self.ps, prendas_vis=ps_prendas, titulo_l1=t[0], titulo_l2=t[1] if len(t) > 1 else '')
        self.d = dict(comun=self.comun, disc=D, ps=ps, indice=indice, canales=canales,
                      canales_pendientes=[c['nombre'].lower() for c in canales if not c['valor']],
                      opciones=dict(lineas=[l['nombre'] for l in self.comun['lineas']['items']],
                                    telas=[t['nombre'] for t in self.comun['telas']['items']],
                                    personaliza=[i['nombre'] for i in self.comun['personalizacion']['items']]))
        self.P = P
        return P

    def html(self):
        env = Environment(loader=FileSystemLoader(PLANT), autoescape=True, trim_blocks=True, lstrip_blocks=True)
        env.globals.update(icono=self.icono, foto=self.foto, pc=self.pc, pc_registro=self.pc_registro, logo=self.logo,
                           isotipo=self.isotipo, wa=self.wa, qr=self.qr, pag=lambda a: self.anclas[a])
        mod = env.get_template('paginas.html').module
        partes = []
        for p in self.paginas():
            self.reg.contexto = f'P{p["n"]:02d} · {p["titulo"]}'
            if p['tipo'] in ('ficha', 'pack'):
                obj = p.get('prenda') or p.get('pack')
                if not obj.get('confirmada', obj.get('confirmado', True)):
                    self.reg.dato('¿Se incluye en el catálogo? (si no, poner "incluir: false")')
            partes.append(str(getattr(mod, p['tipo'])(p, self.d)))
        global_ = []
        if not self._archivo('marca', 'imagotipo_blanco', ['svg', 'png']):
            global_.append('Imagotipo horizontal e isotipo en vectorial (por ahora el encabezado usa el nombre en texto)')
        if not list((ASSETS / 'fuentes').glob('[Gg]othic*')):
            global_.append('Archivos de Gothic CG Nº1 (por ahora los títulos usan Oswald como reemplazo)')
        self.reg.globales = global_
        css = (PLANT / 'catalogo.css').resolve().as_uri()
        return (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Catálogo {escape(self.disc["disciplina"])} — Playmaker</title>'
                f'<style>{self._fuentes()}</style><link rel="stylesheet" href="{css}"></head><body>'
                + '\n'.join(partes) + '</body></html>')

    def _fuentes(self):
        F = ASSETS / 'fuentes'
        reglas = [f"@font-face{{font-family:'Poppins';font-weight:{w};src:url('{(F / f'poppins-latin-{w}-normal.woff2').as_uri()}')}}"
                  for w in (300, 400, 500, 600, 700)]
        gothic = sorted(F.glob('[Gg]othic*'))
        if gothic:
            reglas.append(f"@font-face{{font-family:'Titular';font-weight:100 900;src:url('{gothic[0].as_uri()}')}}")
        else:
            reglas += [f"@font-face{{font-family:'Titular';font-weight:{w};src:url('{(F / f'oswald-latin-{w}-normal.woff2').as_uri()}')}}"
                       for w in (200, 300, 400, 500, 600, 700)]
        return ''.join(reglas)

    # ------------------------------------------------------------------ PDF
    def pdf(self):
        html_path = self.build / 'catalogo.html'
        html_path.write_text(self.html(), encoding='utf-8')
        crudo = self.build / 'crudo.pdf'
        r = subprocess.run(['node', str(RAIZ / 'render_pdf.js'), str(html_path), str(crudo)], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(r.stderr)
        problemas = json.loads(r.stdout.strip().splitlines()[-1])
        final = SALIDA / self.disc['archivo']
        self._post(crudo, final)
        self._informe(final, problemas)
        return final, problemas

    def _post(self, crudo, final):
        w = PdfWriter(clone_from=PdfReader(crudo))
        padres = {}
        grupos = {'prendas': None, 'packs': 'Packs', 'ps': None}
        for p in self.P:
            idx = p['n'] - 1
            padre = p.get('padre')
            if padre is None:
                item = w.add_outline_item(p['titulo'], idx)
                if p['ancla'] == 'prendas':
                    padres['prendas'] = item
                elif p['ancla'] == 'presentacion-salida':
                    padres['ps'] = item
            else:
                if padre not in padres:
                    padres[padre] = w.add_outline_item(grupos[padre] or padre, idx)
                w.add_outline_item(p['titulo'], idx, parent=padres[padre])
        disc = self.disc['disciplina']
        w.add_metadata({'/Title': f'Catálogo {disc} — Playmaker', '/Author': 'Playmaker',
                        '/Subject': f'Indumentaria deportiva personalizada · {disc} · Versión {self.comun["version"]}',
                        '/Keywords': f'Playmaker, catálogo, {disc}, indumentaria deportiva'})
        w.page_layout = '/OneColumn'
        w.compress_identical_objects()
        SALIDA.mkdir(exist_ok=True)
        with open(final, 'wb') as fh:
            w.write(fh)

    def _informe(self, final, problemas):
        disc = self.disc['disciplina']
        mb = final.stat().st_size / 1e6
        L = [f'# Catálogo {disc} — pendientes', '',
             f'Generado por `construir.py` · versión {self.comun["version"]} · {len(self.P)} páginas · {mb:.1f} MB · archivo `{final.name}`', '',
             'Al completar un dato en `datos/*.yaml` o agregar una foto en `assets/fotos/`, vuelve a generar y esta lista se actualiza sola.', '']
        if problemas:
            L += ['## Problemas de diagramación', ''] + [f'- {x}' for x in problemas] + ['']
        L += ['## Marca', ''] + [f'- [ ] {x}' for x in self.reg.globales] + ['']
        L += [f'## Datos por confirmar ({len(self.reg.datos)})', '', '| Página | Qué falta |', '|---|---|']
        L += [f'| {pg} | {txt} |' for pg, txt in self.reg.datos]
        L += ['', f'## Fotos pendientes ({len(self.reg.fotos)})', '',
              'Guardar cada foto en `assets/fotos/` con el código como nombre (ej. `FUT-CAMISETA-1.jpg`), vertical, de al menos 1080 px de ancho.', '',
              '| Código | Qué debe mostrar | Dónde aparece |', '|---|---|---|']
        L += [f'| `{c}` | {f["desc"]} | {", ".join(x.split(" · ")[0] for x in f["paginas"])} |' for c, f in self.reg.fotos.items()]
        (SALIDA / f'Pendientes_{final.stem.replace("Playmaker_Catalogo_", "")}.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


def main():
    pedido = sys.argv[1:] or ['futbol']
    ids = DISCIPLINAS if pedido == ['todos'] else pedido
    for d in ids:
        final, problemas = Catalogo(d).pdf()
        print(f'{final.relative_to(RAIZ.parent.parent)}  ({final.stat().st_size / 1e6:.2f} MB)')
        for x in problemas:
            print('  ⚠', x)


if __name__ == '__main__':
    main()
