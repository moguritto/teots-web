"""Baja la portada de cada libro de libros.json a docs/biblioteca/portadas/<ISBN>.jpg (360 px de ancho).

Uso:  python3 scripts/biblioteca/portadas.py            solo los libros que aún no tienen portada
      python3 scripts/biblioteca/portadas.py --todo     vuelve a bajarlas todas

Fuentes, por orden: Casa del Libro (imagen grande), Amazon, Open Library, Google Libros.
Necesita Pillow y curl. Después hay que lanzar generar.py: la ficha usa la foto si existe y,
si no, la tapa dibujada. Las portadas son de las editoriales; se usan para identificar cada libro.
"""
import hashlib, io, json, os, subprocess, sys
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, '..', '..', 'docs', 'biblioteca', 'portadas')
D = json.load(open(os.path.join(AQUI, 'libros.json')))
TODO = '--todo' in sys.argv
os.makedirs(OUT, exist_ok=True)


def isbn10(i13):
    if not i13.startswith('978'):
        return None
    c = i13[3:12]
    r = (11 - sum((10 - k) * int(x) for k, x in enumerate(c)) % 11) % 11
    return c + ('X' if r == 10 else str(r))


def bajar(u):
    r = subprocess.run(['curl', '-sL', '--max-time', '25', '-w', '\n%{http_code}', u], capture_output=True)
    cuerpo, _, cod = r.stdout.rpartition(b'\n')
    return int(cod or 0), cuerpo


def imagen(cuerpo):
    try:
        im = Image.open(io.BytesIO(cuerpo)); im.load(); return im.convert('RGB')
    except Exception:
        return None


_, vacia = bajar('https://imagessl3.casadellibro.com/a/l/t7/00/9788400000000.jpg')   # la imagen «sin portada»
VACIA = hashlib.md5(vacia).hexdigest()
PREF = {'casadellibro': 0, 'amazon': 1, 'openlibrary': 2, 'google': 3}
sin = []
for b in D['libros']:
    i = b['isbn']; dest = os.path.join(OUT, i + '.jpg')
    if os.path.exists(dest) and not TODO:
        continue
    a = isbn10(i)
    fuentes = [('casadellibro', 'https://imagessl3.casadellibro.com/a/l/t7/%s/%s.jpg' % (i[-2:], i))]
    if a:
        fuentes.append(('amazon', 'https://m.media-amazon.com/images/P/%s.01.LZZZZZZZ.jpg' % a))
    fuentes += [('openlibrary', 'https://covers.openlibrary.org/b/isbn/%s-L.jpg?default=false' % i),
                ('google', 'https://books.google.com/books/content?vid=ISBN:%s&printsec=frontcover&img=1&zoom=2' % i)]
    cand = []
    for n, u in fuentes:
        cod, cuerpo = bajar(u)
        if cod != 200 or len(cuerpo) < 1500 or hashlib.md5(cuerpo).hexdigest() == VACIA:
            continue
        im = imagen(cuerpo)
        if im and im.size[0] >= 110 and 0.45 < im.size[0] / im.size[1] < 0.95:
            cand.append((n, im))
    buenas = [c for c in cand if c[1].size[0] >= 280] or cand
    if not buenas:
        sin.append(b['t']); print('SIN PORTADA', i, b['t']); continue
    buenas.sort(key=lambda c: PREF[c[0]])
    n, im = buenas[0]
    if im.size[0] > 360:
        im = im.resize((360, round(im.size[1] * 360 / im.size[0])), Image.LANCZOS)
    im.save(dest, 'JPEG', quality=84, optimize=True, progressive=True)
    print(i, b['t'][:40], n, im.size)
print('Sin portada:', len(sin))
