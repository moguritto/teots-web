#!/usr/bin/env python3
"""Genera la Biblioteca de teots.org.

    python3 scripts/biblioteca/generar.py

Lee libros.json (la selección de libros) y materiales.json (vídeos, audios, aplicaciones
y apoyos) y escribe en docs/:
    biblioteca/index.html            portada y catálogo de libros
    biblioteca/<libro>/index.html    una ficha por libro
    biblioteca/ver-y-escuchar/       catálogo de materiales
    biblioteca/apoyos/               teléfonos y servicios
    las redirecciones de las direcciones antiguas de «Recursos» y el mapa del sitio.

Las páginas que escribe no se editan a mano: se cambia el dato en el JSON y se vuelve a
lanzar. biblioteca.css y biblioteca.js sí se editan a mano; si cambian, hay que subir V.
Solo usa la biblioteca estándar de Python.
"""
import collections, hashlib, json, os, re, shutil, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import maqueta as M

esc = M.esc
V = '20261216b'          # versión de biblioteca.css y biblioteca.js
MARCA = 'data-bib="libro"'  # distingue las fichas que escribe este guion
RESERVADAS = {'ver-y-escuchar', 'apoyos'}

D = json.load(open(os.path.join(AQUI, 'libros.json'), encoding='utf-8'))
MAT = json.load(open(os.path.join(AQUI, 'materiales.json'), encoding='utf-8'))

LEC = {'Sencilla': 1, 'Media': 2, 'Exigente': 3}
TIPOS_LIBRO = ['Para comprender', 'Con ejercicios y prácticas', 'Testimonio', 'Relato', 'Simbólico']
LENGUAJES = ['Espiritual', 'Simbólico', 'Religioso']
NUMEROS = 'cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce'.split()
# Palabras que la gente escribe en el buscador y que llevan a un tema. No se ven en la página.
SINONIMOS = {
    'infancia': 'niño interior niña interior padres', 'linaje': 'familia constelaciones ancestros herencia', 'trauma': 'abuso maltrato',
    'autoestima': 'perfeccionismo inseguridad autoexigencia amor propio', 'limites': 'dependencia emocional apego adicción codependencia',
    'perdon': 'ira enfado rencor resentimiento', 'pareja': 'ruptura separación divorcio celos infidelidad relación',
    'crianza': 'hijos maternidad paternidad adolescentes embarazo', 'ansiedad': 'angustia pánico estrés preocupación',
    'tristeza': 'depresión desánimo vacío', 'muerte': 'morir enfermedad terminal', 'cuerpo': 'somatización dolor cáncer',
    'sombra': 'sueños inconsciente Jung', 'arquetipos': 'mujer hombre feminidad masculinidad', 'sentido': 'propósito vocación trabajo',
    'presencia': 'mindfulness atención plena meditar', 'espiritualidad': 'despertar consciencia',
}


def sin_acentos(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', sin_acentos(s).lower()).strip('-')


def recorta(s, n=155):
    s = re.sub(r'\s+', ' ', s).strip()
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0].rstrip(',;:') + '…'


# ---------------------------------------------------------------- libros
TEMA = {t['id']: t for t in D['temas']}
GRUPO = {g['id']: g for g in D['grupos']}
LIBRO = {b['id']: b for b in D['libros']}


def prepara():
    usados = set(RESERVADAS)
    for b in D['libros']:
        s = slug(b['t'])
        if s in usados:
            s = s + '-' + slug(b['a'].split()[-1])
        assert s not in usados, s
        usados.add(s)
        h = int(hashlib.md5(b['id'].encode()).hexdigest()[:8], 16)
        b['_slug'] = s
        b['_g'] = TEMA[b['tp']]['g']
        b['_x'] = 22 + h % 57
        b['_d'] = 78 + (h >> 8) % 44
        b['_tam'] = 'muy-largo' if len(b['t']) > 42 else ('largo' if len(b['t']) > 24 else '')
        b['_m'] = slug(b['m'].split()[0])
        b['_lec'] = slug(b['lec'])
        b['_tipo'] = slug(b['tipo'].split()[-1]) if b['tipo'] != 'Para comprender' else 'comprender'
        b['_len'] = slug(b['len'])
        b['_aut'] = slug(b['a'])
        b['_ot'] = re.sub(r'^[^a-z0-9]+', '', sin_acentos(b['t']).lower())
        b['_oa'] = sin_acentos(b['a']).lower()
        b['_n'] = LEC[b['lec']] * 10 + b['h']
        b['_temas'] = [t['id'] for t in D['temas'] if b['id'] in t['ids']]
        b['_q'] = ' '.join([b['st'], b['ed'], b['tipo'], b['len'], b['isbn'], b['texto']] + [TEMA[t]['n'] + ' ' + SINONIMOS.get(t, '') for t in b['_temas']])
    # orden «recomendados»: primero las rutas; después, un libro de cada tema por turno
    orden, visto = [], set()
    for r in D['rutas']:
        for i in r['ids']:
            if i not in visto:
                visto.add(i); orden.append(LIBRO[i])
    colas = [[LIBRO[i] for i in t['ids'] if LIBRO[i]['tp'] == t['id']] for t in D['temas']]
    while any(colas):
        for c in colas:
            while c:
                b = c.pop(0)
                if b['id'] not in visto:
                    visto.add(b['id']); orden.append(b); break
    orden += [b for b in D['libros'] if b['id'] not in visto]
    return orden


IMG_PRE = ''   # prefijo hasta docs/biblioteca/ de la página que se escribe ('' en el índice, '../' en una ficha)


def tiene_foto(b):
    return os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs', 'biblioteca', 'portadas', b['isbn'] + '.jpg'))


def tomo(b, href=None, cls='', oculto=False):
    foto = tiene_foto(b)
    c = ' '.join(x for x in ['tomo', 'g-' + b['_g'], b['_tam'], 'con-foto' if foto else '', cls] if x)
    st = '--x:%d%%;--d:%d%%' % (b['_x'], b['_d'])
    dentro = '<span class="t-autor">%s</span><span class="t-titulo">%s</span>' % (esc(b['a']), esc(b['t']))
    if foto:   # la tapa dibujada queda debajo y se ve si la imagen no carga
        dentro = '<img class="t-foto" src="%sportadas/%s.jpg" alt="" loading="lazy" decoding="async" onerror="this.remove()">' % (IMG_PRE, b['isbn']) + dentro
    if href and not oculto:
        return '<a class="%s" href="%s" style="%s">%s</a>' % (c, href, st, dentro)
    return '<span class="%s" style="%s" aria-hidden="true">%s</span>' % (c, st, dentro)


def tarjeta(b, pre='', breve=False):
    if breve:
        return '<li class="b-libro">%s</li>' % tomo(b, pre + b['_slug'] + '/')
    meta = '<span>%s</span><span>Lectura %s</span>' % (esc(b['m']), b['lec'].lower())
    if b['desp']:
        meta += '<span class="despacio">Para leer despacio</span>'
    datos = {'tema': '|'.join(b['_temas']), 'mirada': b['_m'], 'lectura': b['_lec'], 'tipo': b['_tipo'], 'lenguaje': b['_len'],
             'autor': b['_aut'], 'despacio': 'si' if b['desp'] else '', 'ot': b['_ot'], 'oa': b['_oa'], 'n': b['_n'], 'q': b['_q']}
    attrs = ''.join(' data-%s="%s"' % (k, esc(str(v))) for k, v in datos.items() if v != '')
    return '<li class="b-libro"%s>%s<p class="b-para">%s</p><p class="b-meta">%s</p></li>' % (
        attrs, tomo(b, pre + b['_slug'] + '/'), esc(b['para']), meta)


def casilla(f, valor, texto, nota=''):
    n = ' data-nota="%s"' % esc(nota) if nota else ''
    return '<li><label><input type="checkbox" data-f="%s" value="%s"%s><span class="f-et">%s</span><span class="f-n"></span></label></li>' % (f, valor, n, esc(texto))


def seccion(sec, titulo, dentro, abierta=False):
    return '<details class="f-sec" data-sec="%s"%s><summary><span>%s</span><span class="f-badge" hidden></span></summary>%s</details>' % (
        sec, ' open' if abierta else '', titulo, dentro)


def grupo_f(cls, titulo, casillas):
    return '<details class="f-grupo %s"><summary><span>%s</span><span class="f-n f-gn"></span></summary><ul>%s</ul></details>' % (cls, esc(titulo), ''.join(casillas))


def marco_catalogo(filtros, ordenes, lista_html, nombre, pag, clase_lista, vacio, apoyos='apoyos/'):
    """El catálogo: árbol de filtros a un lado; barra, recuento y rejilla al otro."""
    ops = ''.join('<option value="%s">%s</option>' % o for o in ordenes)
    return '''<div class="b-cat">
      <button class="boton linea b-abre" id="b-abre" type="button" aria-controls="b-filtros" aria-expanded="false">Mostrar filtros</button>
      <aside class="b-filtros" id="b-filtros" aria-label="Filtros">
        <div class="f-cab"><h2>Filtros</h2><button class="f-quitar" id="b-quitar" type="button" hidden>Quitar todos</button></div>
        %s
      </aside>
      <div class="b-main">
        <div class="b-barra" role="search" aria-label="Buscar en el catálogo">
          <input type="search" id="b-q" placeholder="Título, autor o tema" aria-label="Buscar por título, autor o tema" autocomplete="off">
          <div class="b-orden"><label for="b-orden">Ordenar por</label>
            <select id="b-orden">%s</select></div>
        </div>
        <p class="b-estado"><strong id="b-n" aria-live="polite"></strong><button class="b-copiar" id="b-copiar" type="button">Copiar el enlace a estos resultados</button><span id="b-copiado" role="status"></span></p>
        <div class="b-chips" id="b-chips"></div>
        <p class="b-nota" id="b-nota" hidden></p>
        <div class="b-vacio" id="b-vacio" hidden><p>%s</p><p>Prueba a quitar algún filtro o a buscar con otras palabras. Si lo que necesitas es ayuda ahora, mira <a class="enlace" href="%s">apoyos y servicios</a>.</p></div>
        <ul class="%s" id="b-lista" data-nombre="%s" data-pag="%d">
%s
        </ul>
        <p class="b-mas" id="b-mas" hidden><button class="boton linea" type="button">Ver más</button></p>
      </div>
    </div>''' % (filtros, ops, vacio, apoyos, clase_lista, nombre, pag, lista_html)


def pagina(ruta, titulo, desc, cuerpo, ld=None, og_tipo='website', con_js=True):
    r = M.raiz(ruta)
    cab = M.cabeza(ruta, titulo, desc, r, og_tipo=og_tipo, ld=ld)
    hoja = '<link rel="stylesheet" href="%salba.css">' % r
    assert hoja in cab
    cab = cab.replace(hoja, hoja + '\n<link rel="stylesheet" href="%sbiblioteca/biblioteca.css?v=%s">' % (r, V))
    js = '\n<script src="%sbiblioteca/biblioteca.js?v=%s"></script>' % (r, V) if con_js else ''
    doc = '\n'.join([cab, '<body>', M.cabecera(ruta, r), '', cuerpo.strip('\n').replace('@R@', r), '',
                     M.cierre(r) + '\n\n</main>\n', M.pie(r) + js, '</body>', '</html>', ''])
    dest = os.path.join(M.DOCS, ruta, 'index.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8').write(doc)


ENEA = None


def figura_enea():
    """La figura del eneagrama, tomada de la página de Eneagrama para no dibujarla dos veces."""
    global ENEA
    if ENEA is None:
        s = open(os.path.join(M.DOCS, 'eneagrama', 'index.html'), encoding='utf-8').read()
        m = re.search(r'<svg class="enea".*?</svg>', s, re.S)
        ENEA = re.sub(r'<a [^>]*>|</a>', '', m.group(0)) if m else ''
    return ENEA


SOL = ('<svg viewBox="0 0 120 60" role="img" aria-label="Un sol que asoma sobre el horizonte" fill="none" stroke-linecap="round" stroke-width="1.6">'
       '<path d="M6 46h108" stroke="currentColor"/><path d="M38 46a22 22 0 0 1 44 0" stroke="#f2b450"/>'
       '<path d="M60 12v-7M33.5 22.5l-5-5M86.5 22.5l5-5" stroke="#f2b450"/></svg>')


def estante(href, titulo, texto, img=None, alt='', dim=(1100, 433), figura=None):
    if figura:
        vista = '<span class="vista figura">%s</span>' % figura
    else:
        vista = '<span class="vista"><img src="@R@img/%s" width="%d" height="%d" alt="%s" loading="lazy"></span>' % (img, dim[0], dim[1], esc(alt))
    return '''      <li><a class="estante" href="%s">
        %s
        <h3>%s</h3>
        <p>%s</p>
      </a></li>''' % (href, vista, titulo, texto)


def portada_libros(orden):
    global IMG_PRE
    IMG_PRE = ''
    n = len(D['libros'])
    rutas = []
    for r in D['rutas']:
        lis = ''.join('<li><a href="%s/">%s<span><b>%s</b><small>%s</small></span></a></li>' % (
            LIBRO[i]['_slug'], tomo(LIBRO[i]), esc(LIBRO[i]['t']), esc(LIBRO[i]['a'])) for i in r['ids'])
        rutas.append('      <section class="b-ruta"><h3>%s</h3><p>%s</p><ul>%s</ul></section>' % (esc(r['n']), esc(r['intro']), lis))
    grupos = []
    for g in D['grupos']:
        lis = ''.join('<li><a data-f="tema" data-v="%s" href="?tema=%s#catalogo"><span>%s</span><small>%d</small></a></li>' % (
            t['id'], t['id'], esc(t['n']), len(t['ids'])) for t in D['temas'] if t['g'] == g['id'])
        grupos.append('      <section class="b-grupo g-%s"><h3>%s</h3><ul>%s</ul></section>' % (g['id'], esc(g['n']), lis))
    cm = collections.Counter(b['m'] for b in D['libros'])
    miradas = ''.join('<li><a data-f="mirada" data-v="%s" href="?mirada=%s#catalogo"><span>%s</span><small>%d</small></a></li>' % (
        slug(m['n'].split()[0]), slug(m['n'].split()[0]), esc(m['n']), cm[m['n']]) for m in D['miradas'])
    cl = collections.Counter(b['lec'] for b in D['libros'])
    lecturas = ''.join('<li><a data-f="lectura" data-v="%s" href="?lectura=%s#catalogo"><span>%s</span><small>%d</small></a></li>' % (
        slug(x), slug(x), x, cl[x]) for x in LEC)

    # filtros
    f_tema = ''.join(grupo_f('g-' + g['id'], g['n'], [casilla('tema', t['id'], t['n'], t['intro']) for t in D['temas'] if t['g'] == g['id']]) for g in D['grupos'])
    f_mirada = '<ul>%s</ul>' % ''.join(casilla('mirada', slug(m['n'].split()[0]), m['n'], m['d']) for m in D['miradas'])
    f_lectura = '<ul>%s%s</ul>' % (''.join(casilla('lectura', slug(x), x) for x in LEC), casilla('despacio', 'si', 'Para leer despacio'))
    f_tipo = '<ul>%s</ul>' % ''.join(casilla('tipo', 'comprender' if x == 'Para comprender' else slug(x.split()[-1]), x) for x in TIPOS_LIBRO)
    f_len = '<ul>%s</ul>' % ''.join(casilla('lenguaje', slug(x), x) for x in LENGUAJES)
    ca = collections.Counter(b['a'] for b in D['libros'])
    varios = sorted((a for a, c in ca.items() if c > 1), key=lambda a: sin_acentos(a).lower())
    f_autor = '<ul>%s</ul>' % ''.join(casilla('autor', slug(a), a) for a in varios)
    filtros = '\n        '.join([seccion('tema', 'Tema', f_tema, True), seccion('mirada', 'Mirada', f_mirada), seccion('lectura', 'Lectura', f_lectura, True),
                                 seccion('tipo', 'Tipo de libro', f_tipo), seccion('lenguaje', 'Lenguaje', f_len), seccion('autor', 'Autores con varias obras', f_autor)])
    lista = '\n'.join('          ' + tarjeta(b) for b in orden)
    catalogo = marco_catalogo(filtros, [('rel', 'Recomendados'), ('az', 'Título (A–Z)'), ('autor', 'Autor (A–Z)'), ('menos', 'De lectura sencilla a exigente')],
                              lista, 'libro|libros', 24, 'b-rejilla', 'Ningún libro coincide con estos filtros.')
    abanico = ''.join(tomo(LIBRO[r['ids'][0]], LIBRO[r['ids'][0]]['_slug'] + '/') for r in D['rutas'])
    despacio = sum(1 for b in D['libros'] if b['desp'])
    n_desp = NUMEROS[despacio].capitalize() if despacio < len(NUMEROS) else str(despacio)
    dl = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(m['n']), esc(m['d'])) for m in D['miradas'])
    n_mat = len(MAT['materiales'])

    cuerpo = '''<section class="portadilla bib-portada">
  <div class="ancho rejilla">
    <div class="texto">
      %(miga)s
      <h1>Libros que <em>acompañan</em></h1>
      <p class="entradilla">%(n)d lecturas elegidas para quien está en un proceso, ordenadas por temas. Cada una dice para quién es, cómo se lee y dónde encontrarla.</p>
      <form class="b-busca" id="bh-form" role="search" action="./" aria-label="Buscar en la biblioteca">
        <input type="search" id="bh-q" name="q" placeholder="Título, autor o tema" aria-label="Buscar por título, autor o tema" autocomplete="off">
        <button class="boton luz" type="submit">Buscar</button>
      </form>
      <p class="b-atajos">Entrar por <a href="#empezar">Para empezar</a><a data-f="lectura" data-v="sencilla" href="?lectura=sencilla#catalogo">Lectura sencilla</a><a data-f="tema" data-v="duelo" href="?tema=duelo#catalogo">Duelo y pérdida</a><a data-f="tema" data-v="ansiedad" href="?tema=ansiedad#catalogo">Ansiedad y miedo</a><a data-f="tema" data-v="novelas" href="?tema=novelas#catalogo">Novelas y cuentos</a></p>
    </div>
    <div class="b-abanico">%(abanico)s</div>
  </div>
</section>

<main id="contenido">
<section class="tramo papel" id="empezar">
  <div class="ancho">
    <div class="cabeza">
      <h2 class="titulo">Por dónde empezar</h2>
      <p>%(n_rutas)s rutas cortas, de tres libros cada una, según lo que busques.</p>
    </div>
    <div class="b-rutas">
%(rutas)s
    </div>
  </div>
</section>

<section class="tramo" id="temas">
  <div class="ancho">
    <div class="cabeza">
      <h2 class="titulo">Entrar por tema</h2>
      <p>Cada entrada abre el catálogo ya filtrado. Después puedes combinar filtros.</p>
    </div>
    <div class="b-temas">
%(grupos)s
    </div>
    <div class="b-otras">
      <section><h3>Por mirada</h3><ul class="b-pastillas">%(miradas)s</ul></section>
      <section><h3>Por lectura</h3><ul class="b-pastillas">%(lecturas)s</ul></section>
    </div>
  </div>
</section>

<section class="tramo papel" id="catalogo">
  <div class="ancho">
    <div class="cabeza">
      <h2 class="titulo">El catálogo completo</h2>
      <p>Busca por título, autor o tema y afina con los filtros.</p>
    </div>
    %(catalogo)s
  </div>
</section>

<section class="tramo" id="mas">
  <div class="ancho">
    <h2 class="titulo">Más que libros</h2>
    <ul class="estantes">
%(estantes)s
    </ul>
  </div>
</section>

<section class="tramo noche" id="seleccion">
  <div class="ancho b-sobre">
    <div class="prosa">
      <h2 class="titulo">Sobre esta selección</h2>
      <p>Son %(n)d libros en ediciones en español que se pueden pedir en una librería. Están elegidos pensando en quien atraviesa un proceso personal.</p>
      <p>Cada ficha dice para quién es el libro, cómo de exigente es su lectura y dónde encontrarlo. Las descripciones son nuestras. Que un libro esté aquí no significa que compartamos todo lo que dice.</p>
      <p>%(n_desp)s llevan la marca «para leer despacio»: tocan zonas delicadas y piden tiempo y, si puede ser, compañía.</p>
      <p>Un libro acompaña. No sustituye a un proceso terapéutico.</p>
    </div>
    <dl class="b-miradas">%(dl)s</dl>
  </div>
</section>

<section class="tramo papel recursos" id="redes">
  <div class="ancho">
    <div class="cabeza">
      <h2 class="titulo">En redes</h2>
      <p>A través de la web y redes sociales.</p>
    </div>
    <ul class="redes">
      <li><a class="enlace" href="https://www.instagram.com/teotsorg/">Síguenos en Instagram</a></li>
      <li><a class="enlace" href="https://www.youtube.com/@TEOTS/videos">Canal de YouTube</a></li>
      <li><a class="enlace" href="https://telegram.me/teotsorg">Telegram</a></li>
      <li><a class="enlace" href="https://www.facebook.com/teotsorg">Facebook</a></li>
    </ul>
  </div>
</section>
''' % {
        'miga': M.miga([(None, 'Biblioteca')], '../'), 'n': n, 'abanico': abanico,
        'n_rutas': NUMEROS[len(D['rutas'])].capitalize(), 'rutas': '\n'.join(rutas), 'grupos': '\n'.join(grupos),
        'miradas': miradas, 'lecturas': lecturas, 'catalogo': catalogo, 'n_desp': n_desp, 'dl': dl,
        'estantes': '\n'.join([
            estante('ver-y-escuchar/', 'Ver y escuchar', '%d vídeos, charlas, meditaciones y músicas, con filtros por tema y duración.' % n_mat,
                    'recursos-videos.webp', 'Una cinta de vídeo junto a un reproductor'),
            estante('@R@recursos/peliculas/', 'Películas', 'Soul, El guerrero pacífico, La cabaña, Kiriku y la bruja y otras.',
                    'recursos-peliculas.webp', 'Una sala de cine a oscuras con la pantalla encendida'),
            estante('@R@recursos/documentales/', 'Documentales', 'La sabiduría del trauma, Niño divino, Voces de la tierra, Crazywise y El guión de tu vida.',
                    'recursos-documentales.webp', 'Un equipo de rodaje filmando en una aldea'),
            estante('@R@eneagrama/', 'Eneagrama', 'Una herramienta de autodescubrimiento: los nueve eneatipos, con test, libros y vídeos.', figura=figura_enea()),
            estante('@R@meditacion/', 'Meditación', 'La respiración es la puerta para meditar y relajarse.',
                    'recursos-meditacion.webp', 'Manuel Lameiro meditando sentado junto a una ventana', (1024, 410)),
            estante('apoyos/', 'Apoyos y servicios', 'Teléfonos y entidades a los que acudir cuando hace falta algo más que un libro.', figura=SOL),
        ])}
    pagina('biblioteca/', 'Biblioteca: libros que acompañan | Teots',
           '%d libros elegidos para quien está en un proceso personal, ordenados por temas, con buscador y filtros. Y vídeos, meditaciones y música.' % n, cuerpo)


def ficha_libro(b):
    global IMG_PRE
    IMG_PRE = '../'
    tema = TEMA[b['tp']]
    etqs = ''.join('<li><a class="g-%s" href="../?tema=%s#catalogo">%s</a></li>' % (TEMA[t]['g'], t, esc(TEMA[t]['n'])) for t in b['_temas'])
    etqs += '<li><a href="../?mirada=%s#catalogo">Mirada %s</a></li>' % (b['_m'], esc(b['m'][0].lower() + b['m'][1:]))
    if b['desp']:
        etqs += '<li><span class="despacio">Para leer despacio</span></li>'
    sub = '\n        <p class="l-sub">%s</p>' % esc(b['st']) if b['st'] else ''
    hondura = '<span class="hondura" role="img" aria-label="%d de 5">%s</span>' % (b['h'], ''.join('<i%s></i>' % (' class="si"' if i < b['h'] else '') for i in range(5)))
    filas = [('Autor', esc(b['a'])), ('Editorial', esc(b['ed'])), ('ISBN', b['isbn']), ('Mirada', esc(b['m'])), ('Lectura', b['lec']),
             ('Hondura', hondura), ('Tipo', esc(b['tipo']))]
    if b['len']:
        filas.append(('Lenguaje', esc(b['len'])))
    dl = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % f for f in filas)
    avisos = ''
    if b['desp']:
        avisos += '\n      <p class="l-aviso"><strong>Para leer despacio.</strong> Toca zonas delicadas: mejor con tiempo y, si puede ser, con alguien que te acompañe.</p>'
    if b.get('aviso'):
        avisos += '\n      <p class="l-aviso">%s</p>' % esc(b['aviso'])
    vecinos = [LIBRO[i] for i in tema['ids'] if i != b['id']]
    if len(vecinos) < 6:
        vecinos += [x for t in D['temas'] if t['g'] == tema['g'] and t['id'] != tema['id'] for x in (LIBRO[i] for i in t['ids']) if x['id'] != b['id'] and x not in vecinos]
    vecinos = vecinos[:6]
    cuerpo = '''<section class="portadilla libro" %(marca)s>
  <div class="ancho">
    %(miga)s
    <div class="libro-cab">
      %(tomo)s
      <div>
        <h1%(h1cls)s>%(t)s</h1>%(sub)s
        <p class="l-autor">%(a)s</p>
        <ul class="l-etqs">%(etqs)s</ul>
      </div>
    </div>
  </div>
</section>

<main id="contenido">
<section class="tramo papel">
  <div class="ancho libro-cuerpo">
    <div>
      <p class="l-para">%(para)s</p>
      <p class="l-texto">%(texto)s</p>%(avisos)s
    </div>
    <aside class="l-lado" aria-label="Dónde encontrarlo y ficha">
      <h2>Dónde encontrarlo</h2>
      <a class="boton tinta" href="%(url)s" target="_blank" rel="noopener">Ver en %(tienda)s</a>%(amz)s
      <p class="menor">También puedes pedirlo en tu librería o en la biblioteca pública con el ISBN %(isbn)s.</p>
      <dl class="l-ficha">%(dl)s</dl>
    </aside>
  </div>
</section>

<section class="tramo">
  <div class="ancho">
    <div class="cabeza">
      <h2 class="titulo">Del mismo estante</h2>
      <p>%(intro)s</p>
    </div>
    <ul class="b-rejilla suelta">
%(vecinos)s
    </ul>
    <p class="l-pie"><a class="enlace" href="../?tema=%(tid)s#catalogo">Ver todo «%(tn)s»</a><a class="enlace" href="../">Volver a la biblioteca</a></p>
    <p class="l-nota">La descripción es nuestra. Que un libro esté aquí no significa que compartamos todo lo que dice. Un libro acompaña; no sustituye a un proceso terapéutico.</p>
  </div>
</section>
''' % {
        'marca': MARCA, 'miga': M.miga([('biblioteca/', 'Biblioteca'), ('biblioteca/?tema=%s#catalogo' % tema['id'], esc(tema['c'])), (None, esc(b['t']))], '../../'),
        'tomo': tomo(b), 'h1cls': ' class="largo"' if len(b['t']) > 26 else '', 't': esc(b['t']), 'sub': sub, 'a': esc(b['a']), 'etqs': etqs,
        'para': esc(b['para']), 'texto': esc(b['texto']), 'avisos': avisos, 'url': esc(b['url']), 'tienda': esc(b['tienda']), 'isbn': b['isbn'], 'dl': dl,
        'amz': ('\n      <a class="boton linea" href="%s" target="_blank" rel="noopener">Ver en Amazon</a>' % esc(b['amazon'])) if b.get('amazon') else '',
        'intro': esc(tema['intro']), 'vecinos': '\n'.join('      ' + tarjeta(x, '../', breve=True) for x in vecinos), 'tid': tema['id'], 'tn': esc(tema['n'])}
    ld = [{"@context": "https://schema.org", "@type": "Book", "name": b['t'], "author": {"@type": "Person", "name": b['a']}, "isbn": b['isbn'],
           "publisher": {"@type": "Organization", "name": b['ed']}, "inLanguage": "es", "url": "https://teots.org/biblioteca/%s/" % b['_slug']}]
    if tiene_foto(b):
        ld[0]['image'] = 'https://teots.org/biblioteca/portadas/%s.jpg' % b['isbn']
    pagina('biblioteca/%s/' % b['_slug'], '%s · %s | Biblioteca Teots' % (b['t'], b['a']), recorta('%s, de %s. %s' % (b['t'], b['a'], b['para'])),
           cuerpo, ld=ld, og_tipo='book', con_js=False)


# ---------------------------------------------------------------- ver y escuchar
M_GRUPOS = [('dentro', 'Hacia dentro', [('meditar', 'Meditación y presencia'), ('sentido', 'Sentido de la vida y vocación'),
                                         ('simbolos', 'Símbolos, sombra y sincronicidad'), ('eneagrama', 'Eneagrama')]),
            ('duele', 'Lo que duele', [('calma', 'Ansiedad, calma y sueño'), ('heridas', 'Heridas, infancia y autoestima'),
                                       ('rabia', 'Rabia y perdón'), ('muerte', 'Muerte y duelo')]),
            ('cuerpo', 'Cuerpo y música', [('cuerpo', 'Cuerpo y movimiento'), ('musica-sentir', 'Música para sentir'),
                                           ('musica-medicina', 'Música medicina'), ('musica-meditar', 'Música para meditar y mantras')]),
            ('dia', 'Día a día', [('orden', 'Orden, hábitos y móvil')])]
M_TEMA = {t: (g, gn, tn) for g, gn, ts in M_GRUPOS for t, tn in ts}
M_TIPOS = [('video', 'Vídeos'), ('charla', 'Charlas y entrevistas'), ('practica', 'Meditaciones y prácticas'), ('musica', 'Música'),
           ('lectura', 'Lecturas breves'), ('app', 'Aplicaciones')]
M_DURA = [('corta', 'Hasta 5 minutos'), ('media', 'De 5 a 20 minutos'), ('larga', 'De 20 a 60 minutos'), ('muy-larga', 'Más de una hora')]
M_IDIOMA = [('es', 'En español'), ('en', 'En inglés'), ('sin', 'Sin palabras')]
ICONOS = {
    'video': '<rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="M10.2 9.4v5.2l4.4-2.6z"/>',
    'charla': '<path d="M4.5 6.5a2 2 0 0 1 2-2h11a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-6.3L7 19v-3.5h-.5a2 2 0 0 1-2-2z"/>',
    'practica': '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/>',
    'musica': '<path d="M9.5 17.5V6l9-1.8v11.3"/><circle cx="7" cy="17.5" r="2.5"/><circle cx="16" cy="15.5" r="2.5"/>',
    'lectura': '<path d="M6.5 3.5h8l3.5 3.5v13.5h-11.5z"/><path d="M9.5 11h5M9.5 14.5h5"/>',
    'app': '<rect x="7" y="3" width="10" height="18" rx="2.2"/><path d="M11 17.8h2"/>',
}


def minutos(seg):
    if not seg:
        return ''
    m = max(1, round(seg / 60))
    return '%d min' % m if m < 60 else ('%d h' % (m // 60) + (' %d min' % (m % 60) if m % 60 else ''))


def donde(url):
    d = re.sub(r'^www\.', '', re.match(r'https?://([^/]+)', url).group(1))
    casas = {'youtu.be': 'Abrir en YouTube', 'youtube.com': 'Abrir en YouTube', 'open.spotify.com': 'Abrir en Spotify', 'soundcloud.com': 'Abrir en SoundCloud',
             'play.google.com': 'Ver en Google Play', 'apps.apple.com': 'Ver en la App Store'}
    return casas.get(d, 'Ir a ' + d)


def ficha_material(m):
    g, gn, tn = M_TEMA[m['tema']]
    dur = minutos(m['seg'])
    datos = {'tipo': m['tipo'], 'tema': m['tema'], 'dura': m['dura'], 'idioma': m['idioma'], 'n': m['seg'] or '',
             'ot': re.sub(r'^[^a-z0-9]+', '', sin_acentos(m['titulo']).lower()), 'q': '%s %s %s' % (m['clase'], tn, gn)}
    attrs = ''.join(' data-%s="%s"' % (k, esc(str(v))) for k, v in datos.items() if v != '')
    partes = ['<span class="m-tipo"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-%s"/></svg>%s%s</span>' % (
        m['tipo'], m['clase'], ' <i>%s</i>' % dur if dur else ''), '<strong class="m-tit">%s</strong>' % esc(m['titulo'])]
    if m['autor']:
        partes.append('<span class="m-aut">%s</span>' % esc(m['autor']))
    if m['para']:
        partes.append('<span class="m-para">%s</span>' % esc(m['para']))
    partes.append('<span class="m-ir">%s</span>' % donde(m['url']))
    return '<li class="m-ficha g-%s"%s><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (g, attrs, esc(m['url']), ''.join(partes))


def ver_y_escuchar():
    mats = MAT['materiales']
    f_tipo = '<ul>%s</ul>' % ''.join(casilla('tipo', v, t) for v, t in M_TIPOS)
    f_tema = ''.join(grupo_f('g-' + g, gn, [casilla('tema', t, tn) for t, tn in ts]) for g, gn, ts in M_GRUPOS)
    f_dura = '<ul>%s</ul>' % ''.join(casilla('dura', v, t) for v, t in M_DURA)
    f_idi = '<ul>%s</ul>' % ''.join(casilla('idioma', v, t) for v, t in M_IDIOMA)
    filtros = '\n        '.join([seccion('tipo', 'Tipo', f_tipo, True), seccion('tema', 'Tema', f_tema, True), seccion('dura', 'Duración', f_dura), seccion('idioma', 'Idioma', f_idi)])
    lista = '\n'.join('          ' + ficha_material(m) for m in mats)
    catalogo = marco_catalogo(filtros, [('rel', 'Recomendados'), ('az', 'Título (A–Z)'), ('menos', 'Más breves primero'), ('mas', 'Más largos primero')],
                              lista, 'material|materiales', 30, 'm-rejilla', 'Ningún material coincide con estos filtros.', '../apoyos/')
    simbolos = ''.join('<symbol id="i-%s" viewBox="0 0 24 24">%s</symbol>' % kv for kv in ICONOS.items())
    cuerpo = '''<section class="portadilla bib-portada">
  <div class="ancho">
    %(miga)s
    <h1>Para ver y <em>escuchar</em></h1>
    <p class="entradilla">%(n)d vídeos, charlas, meditaciones y músicas para acompañar un proceso. Cada ficha lleva a su página original.</p>
    <form class="b-busca" id="bh-form" role="search" action="./" aria-label="Buscar en ver y escuchar">
      <input type="search" id="bh-q" name="q" placeholder="Título, autor o tema" aria-label="Buscar por título, autor o tema" autocomplete="off">
      <button class="boton luz" type="submit">Buscar</button>
    </form>
    <p class="b-atajos">Entrar por <a data-f="tipo" data-v="practica" href="?tipo=practica#catalogo">Meditaciones y prácticas</a><a data-f="tema" data-v="calma" href="?tema=calma#catalogo">Ansiedad, calma y sueño</a><a data-f="tema" data-v="musica-sentir" href="?tema=musica-sentir#catalogo">Música para sentir</a><a data-f="dura" data-v="corta" href="?dura=corta#catalogo">Hasta 5 minutos</a></p>
  </div>
</section>

<main id="contenido">
<svg width="0" height="0" style="position:absolute" aria-hidden="true">%(simbolos)s</svg>
<section class="tramo" id="catalogo">
  <div class="ancho">
    %(catalogo)s
    <p class="b-apoyo">Ver o escuchar acompaña; no sustituye a un proceso terapéutico. Si algo te remueve más de la cuenta, déjalo para otro momento y coméntalo con quien te acompaña.</p>
  </div>
</section>

<section class="tramo papel" id="mas">
  <div class="ancho">
    <h2 class="titulo">Sigue por aquí</h2>
    <ul class="estantes">
%(estantes)s
    </ul>
  </div>
</section>
''' % {'miga': M.miga([('biblioteca/', 'Biblioteca'), (None, 'Ver y escuchar')], '../../'), 'n': len(mats), 'simbolos': simbolos, 'catalogo': catalogo,
       'estantes': '\n'.join([
           estante('../', 'Libros', '%d lecturas elegidas, ordenadas por temas.' % len(D['libros']), 'recursos-libros.webp', 'Lomos de libros antiguos apoyados unos en otros'),
           estante('@R@recursos/peliculas/', 'Películas', 'Soul, El guerrero pacífico, La cabaña, Kiriku y la bruja y otras.',
                   'recursos-peliculas.webp', 'Una sala de cine a oscuras con la pantalla encendida'),
           estante('@R@recursos/documentales/', 'Documentales', 'La sabiduría del trauma, Niño divino, Voces de la tierra, Crazywise y El guión de tu vida.',
                   'recursos-documentales.webp', 'Un equipo de rodaje filmando en una aldea'),
           estante('../apoyos/', 'Apoyos y servicios', 'Teléfonos y entidades a los que acudir cuando hace falta algo más.', figura=SOL)])}
    pagina('biblioteca/ver-y-escuchar/', 'Para ver y escuchar: vídeos, meditaciones y música | Teots',
           '%d vídeos, charlas, meditaciones y músicas para acompañar un proceso personal, con filtros por tipo, tema y duración.' % len(mats), cuerpo)


# ---------------------------------------------------------------- apoyos
A_GRUPOS = [('adicciones', 'Adicciones'), ('salud-mental', 'Salud mental y familias'), ('crianza', 'Crianza y ayudas')]


def apoyos():
    bloques = []
    for g, nombre in A_GRUPOS:
        lis = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a><p>%s</p></li>' % (esc(a['url']), esc(a['nombre']), esc(a['que'])) for a in MAT['apoyos'] if a['grupo'] == g)
        if lis:
            bloques.append('      <section class="a-grupo"><h3>%s</h3><ul class="a-lista">%s</ul></section>' % (nombre, lis))
    cuerpo = '''<section class="portadilla bib-portada">
  <div class="ancho">
    %(miga)s
    <h1>Apoyos y <em>servicios</em></h1>
    <p class="entradilla">Teléfonos y entidades a los que acudir cuando hace falta algo más que un libro. Son servicios ajenos a Teots: enlazamos a su página oficial.</p>
  </div>
</section>

<main id="contenido">
<section class="tramo papel" id="ahora">
  <div class="ancho">
    <h2 class="titulo">Si necesitas ayuda ahora</h2>
    <ul class="a-ahora">
      <li><b><a href="tel:112">112</a></b><p>Emergencias. Si tú u otra persona estáis en peligro.</p></li>
      <li><b><a href="tel:024">024</a></b><p>Línea de atención a la conducta suicida, del Ministerio de Sanidad. Gratuita y abierta las 24 horas. <a class="enlace" href="https://www.sanidad.gob.es/linea024/home.htm" target="_blank" rel="noopener">Más información</a></p></li>
    </ul>
  </div>
</section>

<section class="tramo" id="entidades">
  <div class="ancho">
    <div class="cabeza">
      <h2 class="titulo">Entidades y servicios en Galicia</h2>
      <p>Una lista orientativa. Antes de ir, confirma en su página horarios y condiciones.</p>
    </div>
    <div class="a-grupos">
%(bloques)s
    </div>
    <p class="l-pie"><a class="enlace" href="../">Volver a la biblioteca</a><a class="enlace" href="@R@contacto/">Contactar con Teots</a></p>
  </div>
</section>
''' % {'miga': M.miga([('biblioteca/', 'Biblioteca'), (None, 'Apoyos y servicios')], '../../'), 'bloques': '\n'.join(bloques)}
    pagina('biblioteca/apoyos/', 'Apoyos y servicios | Biblioteca Teots',
           'Teléfonos de ayuda y entidades de Galicia para adicciones, salud mental y crianza. Enlaces a sus páginas oficiales.', cuerpo, con_js=False)


# ---------------------------------------------------------------- lo demás
def redirige(ruta, destino):
    """Deja en docs/<ruta> una página que lleva a docs/<destino> (misma forma que las que ya había)."""
    rel = M.raiz(ruta) + destino
    doc = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Redirigiendo…</title>\n<meta name="robots" content="noindex">'
           '<link rel="canonical" href="https://teots.org/%s">\n<meta http-equiv="refresh" content="0; url=%s">'
           '<script>location.replace("%s"+location.hash)</script></head>\n<body><a href="%s">Continuar</a></body></html>\n') % (destino, rel, rel, rel)
    dest = os.path.join(M.DOCS, ruta, 'index.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8').write(doc)


def mapa(slugs):
    p = os.path.join(M.DOCS, 'sitemap.xml')
    s = open(p, encoding='utf-8').read()
    fuera = re.compile(r'^\s*<url><loc>https://teots\.org/(recursos/|recursos/libros/|recursos/videos/|biblioteca/[^<]*)</loc></url>\n', re.M)
    s = fuera.sub('', s)
    nuevas = ['biblioteca/', 'biblioteca/ver-y-escuchar/', 'biblioteca/apoyos/'] + ['biblioteca/%s/' % x for x in slugs]
    s = s.replace('</urlset>', ''.join('  <url><loc>https://teots.org/%s</loc></url>\n' % u for u in nuevas) + '</urlset>')
    open(p, 'w', encoding='utf-8').write(s)


def limpia_viejas(slugs):
    """Quita las fichas de libros que ya no están en libros.json (solo carpetas que escribió este guion)."""
    base = os.path.join(M.DOCS, 'biblioteca')
    for d in sorted(os.listdir(base)):
        f = os.path.join(base, d, 'index.html')
        if d in slugs or d in RESERVADAS or not os.path.isfile(f) or os.listdir(os.path.join(base, d)) != ['index.html']:
            continue
        if MARCA in open(f, encoding='utf-8').read():
            shutil.rmtree(os.path.join(base, d)); print('  quitada la ficha', d)


def main():
    orden = prepara()
    portada_libros(orden)
    for b in D['libros']:
        ficha_libro(b)
    ver_y_escuchar()
    apoyos()
    slugs = [b['_slug'] for b in orden]
    limpia_viejas(set(slugs))
    for ruta, destino in [('recursos/', 'biblioteca/'), ('recursos/libros/', 'biblioteca/'), ('libros/', 'biblioteca/'),
                          ('recursos/videos/', 'biblioteca/ver-y-escuchar/'), ('videos/', 'biblioteca/ver-y-escuchar/')]:
        redirige(ruta, destino)
    mapa(sorted(slugs))
    print('Biblioteca: %d libros, %d materiales, %d apoyos.' % (len(D['libros']), len(MAT['materiales']), len(MAT['apoyos'])))


if __name__ == '__main__':
    main()
