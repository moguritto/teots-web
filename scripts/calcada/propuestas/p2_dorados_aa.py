"""Dorados con contraste AA: títulos de libros sobre blanco #AC995E (2,8:1) → #857545 (4,5:1)
y títulos grandes del eneagrama sobre #F9F9F9 #CBB776 (1,9:1) → #A78F3F (3:1, suficiente para texto grande)."""
import re


def aplicar(html, dest, rp):
    html = re.sub('#AC995E', '#857545', html, flags=re.I)
    return re.sub('#CBB776', '#A78F3F', html, flags=re.I)
