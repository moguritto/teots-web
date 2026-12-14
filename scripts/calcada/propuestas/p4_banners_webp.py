"""Banners PNG servidos también en WebP (calidad 90), con el PNG de respaldo: ~2,1 MB → ~0,6 MB.
Fondos CSS con image-set() y la imagen de Recursos dentro de <picture>. Los PNG se conservan.
preparar() crea los .webp con Pillow si faltan."""
import os
import re

WEBP = ["BannerServicios_1280x504-1.png", "BannerCrisalida_1280x504-1.png", "BannerContacto_1280x504.png",
        "BannerAlterno_1280x504.png", "BannerRecursos_1280x504.png", "BannerRecursos_1280x504-1024x403.png",
        "BannerRecursos_1280x504-768x302.png", "BannerRecursos_1280x504-300x118.png", "Header-Eneagrama_1280x600.png"]
NOMBRES = '|'.join(re.escape(n) for n in WEBP)


def preparar(carpeta):
    try:
        from PIL import Image
    except ImportError:
        print('Aviso: sin Pillow no se crean los WebP (pip install Pillow).')
        return
    for base, _, archivos in os.walk(os.path.join(carpeta, 'wp-content')):
        for a in archivos:
            destino = os.path.join(base, a[:-4] + '.webp')
            if a in WEBP and not os.path.exists(destino):
                im = Image.open(os.path.join(base, a))
                im = im.convert('RGBA' if 'A' in im.mode or 'transparency' in im.info else 'RGB')
                im.save(destino, 'WEBP', quality=90, method=6)


def aplicar(html, dest, rp):
    def fondo(m):
        png = m.group(2)
        # comillas simples: el fondo puede ir dentro de un atributo style="…"
        return (m.group(0) + ";background-image:image-set(url('" + png[:-4] + ".webp') type('image/webp'),url('"
                + png + "') type('image/png'))")
    html = re.sub(r'background-image:\s*url\(("?)([^)"]*?/(?:' + NOMBRES + r'))\1\)(?!;background-image:image-set)', fondo, html)

    def img(m):
        t = m.group(0)
        antes = m.string[:m.start()]
        if antes[antes.rfind('<'):].startswith('<source type="image/webp"'):
            return t  # ya está dentro de <picture>
        srcset = re.search(r'\bsrcset="([^"]*)"', t)
        src = re.search(r'\bsrc="([^"]*)"', t).group(1)
        urls = [p.strip().split(' ')[0] for p in srcset.group(1).split(',')] if srcset else [src]
        if not all(os.path.basename(u) in WEBP for u in urls):
            return t
        sizes = re.search(r'\bsizes="([^"]*)"', t)
        ss = (srcset.group(1) if srcset else src).replace('.png', '.webp')
        return ('<picture><source type="image/webp" srcset="' + ss + '"'
                + (' sizes="' + sizes.group(1) + '"' if sizes else '') + '>' + t + '</picture>')
    return re.sub(r'<img\b[^>]*\bsrc="[^"]*/(?:' + NOMBRES + r')"[^>]*>', img, html)
