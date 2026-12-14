#!/usr/bin/env python3
"""Genera docs/_redirects (Cloudflare Pages / Netlify) a partir de las páginas
de redirección que ya hay en docs/ y comprueba que cada destino existe.

Uso:  python3 scripts/despliegue/redirecciones.py           (genera y comprueba)
      python3 scripts/despliegue/redirecciones.py --comprobar (solo comprueba)

En GitHub Pages las redirecciones funcionan con las páginas HTML de docs/
(meta refresh). En Cloudflare Pages, además, docs/_redirects da un 301 real,
que es lo que prefieren Google y los enlaces antiguos.
"""
import os, re, sys, posixpath

RAIZ = os.path.join(os.path.dirname(__file__), '..', '..', 'docs')
RAIZ = os.path.normpath(RAIZ)

# Direcciones típicas de WordPress que ya no existen en la web estática.
# [REVISAR] Añade aquí cualquier otra dirección antigua que conozcas
# (por ejemplo, la que salga en Search Console como «No encontrada (404)»).
EXTRA = [
    ('/feed/', '/'),
    ('/comments/feed/', '/'),
    ('/es/', '/'),
    ('/sitemap_index.xml', '/sitemap.xml'),
    ('/page-sitemap.xml', '/sitemap.xml'),
    ('/post-sitemap.xml', '/sitemap.xml'),
    ('/wp-sitemap.xml', '/sitemap.xml'),
]

def stubs():
    out = []
    for base, dirs, files in os.walk(RAIZ):
        if 'wp-content' in base or 'wp-includes' in base:
            continue
        if 'index.html' not in files:
            continue
        p = os.path.join(base, 'index.html')
        t = open(p, encoding='utf-8').read(2000)
        m = re.search(r'http-equiv="refresh" content="0; url=([^"]+)"', t)
        if not m:
            continue
        rel = '/' + os.path.relpath(base, RAIZ).replace(os.sep, '/') + '/'
        dest = posixpath.normpath(posixpath.join(rel, m.group(1)))
        dest = '/' if dest in ('/', '.') else dest.rstrip('/') + '/'
        out.append((rel, dest))
    return sorted(out)

def existe(dest):
    ruta = dest.split('#')[0].lstrip('/')
    p = os.path.join(RAIZ, ruta)
    return os.path.isfile(p) or os.path.isfile(os.path.join(p, 'index.html'))

def es_redireccion(dest):
    p = os.path.join(RAIZ, dest.lstrip('/'), 'index.html')
    return os.path.isfile(p) and 'http-equiv="refresh"' in open(p, encoding='utf-8').read(2000)

def main():
    reglas = stubs()
    vistos = {o for o, _ in reglas}
    for o, d in EXTRA:
        if o not in vistos and not existe(o):
            reglas.append((o, d))
    errores = 0
    for o, d in reglas:
        if not existe(d):
            print('ERROR destino inexistente:', o, '->', d); errores += 1
        elif d != '/' and es_redireccion(d):
            print('ERROR cadena de redirecciones:', o, '->', d); errores += 1
    if '--comprobar' in sys.argv:
        print(len(reglas), 'redirecciones,', errores, 'errores'); sys.exit(1 if errores else 0)
    lineas = ['# Redirecciones 301 de las direcciones antiguas de WordPress.',
              '# Las lee Cloudflare Pages (y Netlify). GitHub Pages las ignora y usa',
              '# las páginas de redirección de docs/. Generado por',
              '# scripts/despliegue/redirecciones.py: no lo edites a mano.', '']
    for o, d in reglas:
        lineas.append(f'{o} {d} 301')
        if o.endswith('/') and o != '/':
            lineas.append(f'{o[:-1]} {d} 301')
    open(os.path.join(RAIZ, '_redirects'), 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
    print(len(reglas), 'redirecciones escritas en docs/_redirects,', errores, 'errores')
    sys.exit(1 if errores else 0)

if __name__ == '__main__':
    main()
