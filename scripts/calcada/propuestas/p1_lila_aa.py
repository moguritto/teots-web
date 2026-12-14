"""Lila de la marca con contraste AA: #8680CD (3,5:1 sobre blanco) → #6E66C4 (4,8:1).
Menú activo, enlaces al pasar el ratón y botones. #6E66C4 es el acento del editor."""
import re


def aplicar(html, dest, rp):
    return re.sub('#8680CD', '#6E66C4', html, flags=re.I)
