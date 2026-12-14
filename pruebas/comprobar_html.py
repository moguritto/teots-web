#!/usr/bin/env python3
"""Pruebas estáticas de la web (carpeta docs/). Solo usa la biblioteca estándar de Python.

Uso:  python3 pruebas/comprobar_html.py        (desde la raíz del repositorio)

Comprueba en cada página HTML:
  - que tiene <!doctype html>, <html lang="es…"> y <title>;
  - que los enlaces, imágenes, scripts y hojas de estilo internos existen en docs/;
  - que las anclas (#algo) apuntan a un id o name de la página;
  - que los enlaces con target="_blank" llevan rel="noopener" (o noreferrer);
  - que las imágenes tienen atributo alt.
  - que no hay scripts ni iframes de dominios ajenos, enlaces ocultos, redirecciones a otros sitios
    ni direcciones mal escritas (restos de spam o de inyecciones);
  - SEO: títulos y descripciones únicos, canonical y og:image con dirección completa, datos
    estructurados (JSON-LD) válidos, y sitemap.xml y robots.txt coherentes con las páginas.
Además valida los JSON del repositorio y busca console.log olvidados en el JS propio.
Devuelve código 1 si hay errores (los avisos no hacen fallar).
"""
import json, os, re, sys
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(RAIZ, 'docs')
# Páginas propias (hechas a mano); el resto es la copia calcada de WordPress.
JS_PROPIO = ['docs/alba.js', 'docs/ala.js']

errores, avisos = [], []
DOMINIO = 'https://teots.org/'
# Dominios de los que se aceptan <script src> e <iframe> (todo lo demás se trata como ajeno)
SCRIPTS_PERMITIDOS = set()
IFRAMES_PERMITIDOS = {'drive.google.com', 'mega.nz', 'www.youtube-nocookie.com', 'www.youtube.com', 'player.vimeo.com', 'www.google.com', 'maps.google.com'}
SEO = {}  # página -> (título, descripción)


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs, self.ids, self.blank_sin_rel, self.img_sin_alt = [], set(), [], []
        self.lang, self.titulo, self.en_titulo = None, '', False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang = a.get('lang')
        if tag == 'title' and not self.titulo:  # solo el <title> del documento, no los de los SVG
            self.en_titulo = True
        for k in ('id', 'name'):
            if a.get(k):
                self.ids.add(a[k])
        for k in ('href', 'src', 'poster', 'data-src'):
            v = a.get(k)
            if v and not (tag == 'link' and (a.get('rel') or '') in ('canonical', 'alternate', 'shortlink', 'dns-prefetch', 'preconnect', 'profile', 'pingback', 'https://api.w.org/', 'EditURI')):
                self.refs.append((tag, k, v, self.getpos()[0]))
        for k in ('srcset', 'data-srcset'):
            if a.get(k):
                for parte in a[k].split(','):
                    url = parte.strip().split(' ')[0]
                    if url:
                        self.refs.append((tag, k, url, self.getpos()[0]))
        if tag == 'a' and (a.get('target') or '').lower() == '_blank':
            rel = (a.get('rel') or '').lower().split()
            if 'noopener' not in rel and 'noreferrer' not in rel:
                self.blank_sin_rel.append(self.getpos()[0])
        if tag == 'img' and 'alt' not in a:
            self.img_sin_alt.append(self.getpos()[0])

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == 'title':
            self.en_titulo = False

    def handle_data(self, data):
        if self.en_titulo:
            self.titulo += data


def ruta_destino(pagina, url):
    """Devuelve la ruta de archivo en docs/ a la que apunta una URL interna, o None si es externa."""
    p = urlsplit(url)
    if p.scheme or url.startswith('//') or url.startswith(('mailto:', 'tel:', 'javascript:', 'data:', 'whatsapp:')):
        return None
    if not p.path:
        return ''  # solo ancla o consulta
    ruta = unquote(p.path)
    if ruta.startswith('/'):
        destino = os.path.join(DOCS, ruta.lstrip('/'))
    else:
        destino = os.path.normpath(os.path.join(os.path.dirname(pagina), ruta))
    if os.path.isdir(destino) or ruta.endswith('/'):
        destino = os.path.join(destino, 'index.html')
    return destino


def comprobar_pagina(ruta):
    rel = os.path.relpath(ruta, RAIZ)
    texto = open(ruta, encoding='utf-8', errors='replace').read()
    es_redireccion = 'http-equiv="refresh"' in texto.lower() and len(texto) < 3000
    p = Pagina()
    try:
        p.feed(texto)
        p.close()
    except Exception as e:  # html.parser es tolerante, pero por si acaso
        errores.append(f'{rel}: no se puede leer el HTML ({e})')
        return
    if not re.match(r'\s*<!doctype html', texto, re.I):
        errores.append(f'{rel}: falta <!doctype html>')
    if not (p.lang or '').lower().startswith('es'):
        errores.append(f'{rel}: <html> sin lang="es" (tiene {p.lang!r})')
    if not p.titulo.strip() and not es_redireccion:
        errores.append(f'{rel}: falta <title>')
    vistos = set()
    for tag, attr, url, linea in p.refs:
        destino = ruta_destino(ruta, url)
        if destino is None:
            continue
        frag = urlsplit(url).fragment
        if destino == '':
            if frag and frag not in p.ids and not frag.startswith(('!', '/')) and frag != 'top':
                avisos.append(f'{rel}:{linea}: ancla #{frag} sin destino en la página')
            continue
        if destino.endswith('.php') or '/wp-json/' in destino or '/xmlrpc' in destino:
            continue
        clave = (destino, url)
        if clave in vistos:
            continue
        vistos.add(clave)
        if not os.path.exists(destino):
            if not destino.startswith(DOCS):
                errores.append(f'{rel}:{linea}: <{tag} {attr}> sale de docs/: {url}')
            else:
                errores.append(f'{rel}:{linea}: <{tag} {attr}> apunta a un archivo que no existe: {url}')
        elif url.startswith('/') and not url.startswith('//'):
            avisos.append(f'{rel}:{linea}: dirección absoluta {url} (no funciona en la dirección de prueba de GitHub Pages)')
    for linea in p.blank_sin_rel:
        errores.append(f'{rel}:{linea}: enlace target="_blank" sin rel="noopener"')
    for linea in p.img_sin_alt:
        errores.append(f'{rel}:{linea}: <img> sin atributo alt')
    comprobar_ajenos(rel, texto, p)
    if not es_redireccion and not rel.endswith(('404.html', 'editor/index.html')):
        comprobar_seo(rel, texto, p)


def comprobar_ajenos(rel, texto, p):
    """Restos de spam o inyección: scripts e iframes ajenos, enlaces ocultos, redirecciones fuera, dominios mal escritos."""
    for tag, attr, url, linea in p.refs:
        host = urlsplit(url).hostname if url.startswith(('http://', 'https://', '//')) else None
        if not host:
            continue
        raw = urlsplit(url).netloc.split('@')[-1].split(':')[0]
        if not re.fullmatch(r'[a-z0-9.-]+\.[a-z]{2,}', raw):
            errores.append(f'{rel}:{linea}: dirección mal escrita: {url[:80]}')
        if tag == 'script' and attr == 'src' and host not in SCRIPTS_PERMITIDOS:
            errores.append(f'{rel}:{linea}: script de un dominio ajeno: {host}')
        if tag == 'iframe' and attr == 'src' and host not in IFRAMES_PERMITIDOS:
            errores.append(f'{rel}:{linea}: iframe de un dominio no previsto: {host}')
    for m in re.finditer(r'<(?:div|span|p|a)\b[^>]*style="[^"]*(?:display:\s*none|visibility:\s*hidden|left:\s*-\d{3,}px|font-size:\s*0)[^"]*"[^>]*>(?:(?!</(?:div|span|p)>).){0,300}?<a\b[^>]*href="https?://(?!(?:[a-z0-9-]+\.)?(?:teots\.org|espacioteots\.org))', texto, re.S | re.I):
        errores.append(f'{rel}: enlace externo dentro de un bloque oculto (posible spam)')
    for m in re.finditer(r'http-equiv="refresh"[^>]*content="[^"]*url=(https?://[^"]+)"', texto, re.I):
        if not m.group(1).startswith(DOMINIO):
            errores.append(f'{rel}: redirección a otro sitio: {m.group(1)[:80]}')


def comprobar_seo(rel, texto, p):
    desc = re.search(r'<meta name="description" content="([^"]*)"', texto)
    SEO[rel] = (p.titulo.strip(), desc.group(1).strip() if desc else '')
    if not desc or not desc.group(1).strip():
        errores.append(f'{rel}: falta <meta name="description">')
    can = re.search(r'<link rel="canonical" href="([^"]*)"', texto)
    if not can:
        errores.append(f'{rel}: falta <link rel="canonical">')
    elif not can.group(1).startswith(DOMINIO):
        errores.append(f'{rel}: canonical sin dirección completa: {can.group(1)}')
    for prop in ('og:title', 'og:url', 'og:image'):
        m = re.search(r'<meta property="' + prop + r'" content="([^"]*)"', texto)
        if not m:
            errores.append(f'{rel}: falta {prop}')
        elif prop != 'og:title' and not m.group(1).startswith('https://'):
            errores.append(f'{rel}: {prop} sin dirección completa: {m.group(1)[:60]}')
        elif prop == 'og:image' and m.group(1).startswith(DOMINIO):
            local = os.path.join(DOCS, unquote(m.group(1)[len(DOMINIO):]).split('?')[0])
            if not os.path.exists(local):
                errores.append(f'{rel}: og:image no existe: {m.group(1)[:80]}')
    for j in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', texto, re.S):
        try:
            datos = json.loads(j)
        except Exception as e:
            errores.append(f'{rel}: JSON-LD no válido ({e})')
            continue
        for url in re.findall(r'"(?:url|@id|contentUrl|logo)":\s*"([^"]*)"', json.dumps(datos)):
            if not url.startswith('http'):
                errores.append(f'{rel}: JSON-LD con dirección incompleta: {url[:60]}')


def comprobar_sitio():
    """Títulos y descripciones únicos; sitemap.xml y robots.txt coherentes con las páginas."""
    for i, nombre in ((0, 'título'), (1, 'descripción')):
        vistos = {}
        for rel, valores in SEO.items():
            vistos.setdefault(valores[i], []).append(rel)
        for valor, rels in vistos.items():
            if valor and len(rels) > 1:
                errores.append(f'{nombre} repetido en {len(rels)} páginas: «{valor[:60]}» ({", ".join(r[5:] for r in rels[:3])}…)')
    mapa = os.path.join(DOCS, 'sitemap.xml')
    if not os.path.exists(mapa):
        errores.append('falta docs/sitemap.xml')
        return
    urls = set(re.findall(r'<loc>' + re.escape(DOMINIO) + r'([^<]*)</loc>', open(mapa, encoding='utf-8').read()))
    paginas = {os.path.dirname(r[5:]) + '/' if os.path.dirname(r[5:]) else '' for r in SEO}
    for u in sorted(urls - paginas):
        errores.append(f'sitemap.xml: {u or "/"} no es una página de la web')
    for u in sorted(paginas - urls):
        errores.append(f'sitemap.xml: falta {u or "/"}')
    robots = open(os.path.join(DOCS, 'robots.txt'), encoding='utf-8').read() if os.path.exists(os.path.join(DOCS, 'robots.txt')) else ''
    if 'Sitemap: ' + DOMINIO + 'sitemap.xml' not in robots:
        errores.append('robots.txt no anuncia el sitemap')
    if re.search(r'^Disallow:\s*/\s*$', robots, re.M):
        errores.append('robots.txt bloquea toda la web')


def main():
    paginas = []
    for base, dirs, archivos in os.walk(DOCS):
        dirs[:] = [d for d in dirs if d not in ('wp-content', 'wp-includes')]
        for a in archivos:
            if a.endswith('.html'):
                paginas.append(os.path.join(base, a))
    for ruta in sorted(paginas):
        comprobar_pagina(ruta)
    comprobar_sitio()

    for base, dirs, archivos in os.walk(RAIZ):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'wp-content', 'wp-includes', '_OLD')]
        for a in archivos:
            if a.endswith('.json'):
                r = os.path.join(base, a)
                try:
                    json.load(open(r, encoding='utf-8'))
                except Exception as e:
                    errores.append(f'{os.path.relpath(r, RAIZ)}: JSON no válido ({e})')

    for r in JS_PROPIO:
        for n, linea in enumerate(open(os.path.join(RAIZ, r), encoding='utf-8'), 1):
            if re.search(r'\bconsole\.(log|debug)\(', linea):
                errores.append(f'{r}:{n}: console.log olvidado')

    for a in avisos:
        print('AVISO ', a)
    for e in errores:
        print('ERROR ', e)
    print(f'\n{len(paginas)} páginas revisadas · {len(errores)} errores · {len(avisos)} avisos')
    return 1 if errores else 0


if __name__ == '__main__':
    sys.exit(main())
