#!/usr/bin/env python3
"""Retoques de accesibilidad sobre docs/ que necesitan conocer otras páginas (por eso no están en build.py).

Uso (después de build.py):  python3 scripts/calcada/accesibilidad.py docs

- Enlaces hechos solo con una imagen sin texto (alt=""): la imagen toma como alt el título
  de la página a la que lleva.
- Enlaces vacíos que cubren una tarjeta (wpr-promo-box-link): reciben aria-label con ese título.
- Vídeos incrustados (<iframe>) sin title: reciben «Vídeo: <título de la página>».
Es idempotente: se puede pasar varias veces.
"""
import os, re, sys
from html import unescape

DOCS = sys.argv[1] if len(sys.argv) > 1 else 'docs'


def titulo(ruta):
    if not os.path.exists(ruta):
        return None
    t = re.search(r'<title>(.*?)</title>', open(ruta, encoding='utf-8').read(), re.S)
    if not t:
        return None
    t = unescape(t.group(1)).split('|')[0].strip()
    return t.replace('"', '«', 1).replace('"', '»', 1) or None


def destino(pagina, href):
    if re.match(r'^[a-z]+:|^//|^#', href):
        return None
    r = os.path.normpath(os.path.join(os.path.dirname(pagina), href.split('#')[0]))
    return os.path.join(r, 'index.html') if not r.endswith('.html') else r


def arreglar(pagina, html):
    def img_en_enlace(m):
        t = titulo(destino(pagina, m.group(2)) or '')
        return m.group(0) if not t else m.group(1) + m.group(3).replace('alt=""', f'alt="{t}"', 1)
    html = re.sub(r'(<a\b[^>]*\bhref="([^"]+)"[^>]*>\s*)(<img\b[^>]*\balt=""[^>]*>)(?=\s*</a>)', img_en_enlace, html)

    def tarjeta(m):
        t = titulo(destino(pagina, m.group(1)) or '')
        return m.group(0) if not t else m.group(0)[:-1] + f' aria-label="{t}">'
    html = re.sub(r'<a class="wpr-promo-box-link" href="([^"]+)">', tarjeta, html)

    t = titulo(pagina)
    if t:
        html = re.sub(r'<iframe\b(?![^>]*\btitle=)', f'<iframe title="Vídeo: {t}"', html)
    return html


n = 0
for base, dirs, archivos in os.walk(DOCS):
    dirs[:] = [d for d in dirs if d not in ('wp-content', 'wp-includes', 'editor')]
    for a in archivos:
        if a.endswith('.html'):
            p = os.path.join(base, a)
            h = open(p, encoding='utf-8').read()
            nuevo = arreglar(p, h)
            if nuevo != h:
                open(p, 'w', encoding='utf-8').write(nuevo)
                n += 1
print(f'{n} páginas retocadas')
