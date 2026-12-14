#!/usr/bin/env python3
"""Aplica a docs/ las propuestas de scripts/calcada/propuestas/ (solo a las páginas calcadas).

Uso:  python3 scripts/calcada/aplicar_propuestas.py docs
Es idempotente: se puede pasar varias veces. La portada (docs/index.html), la 404 y el editor no se tocan.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propuestas import cargar  # noqa: E402

DOCS = sys.argv[1] if len(sys.argv) > 1 else 'docs'
propuestas = cargar()
for m in propuestas:
    if hasattr(m, 'preparar'):
        m.preparar(DOCS)
n = 0
for base, dirs, archivos in os.walk(DOCS):
    dirs[:] = [d for d in dirs if d not in ('wp-content', 'wp-includes', 'editor', 'fuentes', 'img')]
    rel = os.path.relpath(base, DOCS)
    if rel == '.' or 'index.html' not in archivos:
        continue  # la portada está hecha a mano
    ruta = os.path.join(base, 'index.html')
    html = open(ruta, encoding='utf-8').read()
    if 'http-equiv="refresh"' in html.lower() and len(html) < 3000:
        continue  # redirecciones
    dest = rel.replace(os.sep, '/') + '/'
    rp = '../' * dest.count('/')
    nuevo = html
    for m in propuestas:
        nuevo = m.aplicar(nuevo, dest, rp)
    if nuevo != html:
        open(ruta, 'w', encoding='utf-8').write(nuevo)
        n += 1
print(f'{len(propuestas)} propuestas · {n} páginas cambiadas')
