"""Tipografías de las páginas calcadas (Nunito Sans y Poppins) servidas desde la propia web, sin pedir nada a Google.
Mismas familias y pesos (Fontsource 5.3.1, licencia SIL OFL 1.1), en docs/fuentes/google/.
Ya no se envía la IP de cada visita a Google para cargar letras (RGPD)."""
import os
import re
import shutil
from urllib.parse import unquote

FUENTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'docs', 'fuentes', 'google')


def preparar(carpeta):
    destino = os.path.join(carpeta, 'fuentes', 'google')
    if os.path.abspath(destino) != os.path.abspath(FUENTES) and os.path.isdir(FUENTES):
        shutil.copytree(FUENTES, destino, dirs_exist_ok=True)


def aplicar(html, dest, rp):
    def link(m):
        familias = unquote(m.group(1))
        hojas = [n for f, n in (('Nunito Sans', 'nunito-sans'), ('Poppins', 'poppins'))
                 if f.replace(' ', '+') in familias or f in familias]
        if not hojas:
            return m.group(0)
        return ''.join(f"<link rel='stylesheet' id='fuentes-{n}-css' href='{rp or './'}fuentes/google/{n}.css' media='all' />" for n in hojas)
    html = re.sub(r"<link rel='stylesheet' id='google-fonts-1-css' href='https://fonts\.googleapis\.com/css\?family=([^'&]*)[^']*' media='all' />", link, html)
    return re.sub(r'<link rel="(?:preconnect|dns-prefetch)" href="https://fonts\.(?:gstatic|googleapis)\.com/?"(?: crossorigin)?>\n?', '', html)
