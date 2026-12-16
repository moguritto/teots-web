"""Rellena el campo «amazon» de cada libro de libros.json con su página en Amazon.es.

Para cada libro con ISBN que empieza por 978 abre amazon.es/dp/<ISBN-10> y comprueba que la página
existe y contiene el ISBN-13. Si es así guarda ese enlace; si no, guarda una búsqueda por ISBN-13.
Amazon limita las consultas (error 503): el script espera y reintenta. Tarda unos 10 minutos.

Uso:  python3 scripts/biblioteca/amazon.py            solo los libros sin campo «amazon»
      python3 scripts/biblioteca/amazon.py --todo     los vuelve a comprobar todos
"""
import json, os, re, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RUTA = os.path.join(AQUI, 'libros.json')
D = json.load(open(RUTA))
TODO = '--todo' in sys.argv


def isbn10(i13):
    if not i13.startswith('978'):
        return None
    c = i13[3:12]
    r = (11 - sum((10 - k) * int(x) for k, x in enumerate(c)) % 11) % 11
    return c + ('X' if r == 10 else str(r))


def comprueba(a, i13):
    for k in range(5):
        r = subprocess.run(['curl', '-sL', '--max-time', '25', '-o', '/tmp/amazon_dp.html', '-w', '%{http_code}',
                            'https://www.amazon.es/dp/' + a], capture_output=True, text=True)
        cod = r.stdout.strip()
        if cod == '200':
            s = open('/tmp/amazon_dp.html', errors='ignore').read()
            return i13 in re.sub(r'[-\s]', '', s) and 'id="productTitle"' in s
        if cod == '404':
            return False
        time.sleep(6 + 4 * k)
    return None   # no se pudo comprobar


for b in D['libros']:
    if b.get('amazon') and not TODO:
        continue
    a = isbn10(b['isbn'])
    ok = comprueba(a, b['isbn']) if a else False
    b['amazon'] = ('https://www.amazon.es/dp/' + a) if ok else ('https://www.amazon.es/s?k=' + b['isbn'])
    print(b['isbn'], b['t'][:40], 'ficha' if ok else ('búsqueda' if ok is False else 'búsqueda (sin comprobar)'), flush=True)
    json.dump(D, open(RUTA, 'w'), ensure_ascii=False, indent=1)
    time.sleep(1.2)
