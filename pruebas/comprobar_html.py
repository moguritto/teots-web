#!/usr/bin/env python3
"""Pruebas estáticas de la web (carpeta docs/). Solo usa la biblioteca estándar de Python.

Uso:  python3 pruebas/comprobar_html.py        (desde la raíz del repositorio)

Comprueba en cada página HTML:
  - que tiene <!doctype html>, <html lang="es…"> y <title>;
  - que los enlaces, imágenes, scripts y hojas de estilo internos existen en docs/;
  - que las anclas (#algo) apuntan a un id o name de la página;
  - que los enlaces con target="_blank" llevan rel="noopener" (o noreferrer);
  - que las imágenes tienen atributo alt.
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


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs, self.ids, self.blank_sin_rel, self.img_sin_alt = [], set(), [], []
        self.lang, self.titulo, self.en_titulo = None, '', False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang = a.get('lang')
        if tag == 'title':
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


def main():
    paginas = []
    for base, dirs, archivos in os.walk(DOCS):
        dirs[:] = [d for d in dirs if d not in ('wp-content', 'wp-includes')]
        for a in archivos:
            if a.endswith('.html'):
                paginas.append(os.path.join(base, a))
    for ruta in sorted(paginas):
        comprobar_pagina(ruta)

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
