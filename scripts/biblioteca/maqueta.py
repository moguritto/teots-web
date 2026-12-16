"""Maqueta común de las páginas «alba» (cabecera, menú, pie y contacto) para la Biblioteca.
Si cambia el menú de la web, hay que cambiarlo aquí y en MENU (docs/alba.js)."""
import json, math, html, os

DOCS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs'))
WA = 'https://wa.me/34644632663'
SITIO = 'Teots | The Essence of the Soul'

def esc(s): return html.escape(s, quote=True)

ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Teots", "alternateName": "The Essence of the Soul",
       "url": "https://teots.org/", "logo": "https://teots.org/img/logo-teots.png", "email": "info@teots.org", "telephone": "+34644632663",
       "sameAs": ["https://www.instagram.com/teotsorg/", "https://www.facebook.com/teotsorg", "https://www.youtube.com/@TEOTS/videos", "https://telegram.me/teotsorg"]}

def raiz(ruta):
    """Prefijo relativo hasta la raíz desde una ruta como 'recursos/videos/'."""
    n = len([x for x in ruta.strip('/').split('/') if x])
    return '../' * n if n else './'

def cabeza(ruta, titulo, desc, r, og_img='img/compartir.jpg', og_tipo='website', ld=None, robots=True, og_alt='Teots, The Essence of the Soul', og_dim=(1200, 630)):
    lds = [ORG] + (ld or [])
    ld_html = '\n'.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '</script>' for x in lds)
    rob = 'follow, index, max-snippet:-1, max-video-preview:-1, max-image-preview:large' if robots else 'noindex, follow'
    dim = f'\n<meta property="og:image:width" content="{og_dim[0]}">\n<meta property="og:image:height" content="{og_dim[1]}">' if og_dim else ''
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- Diseño «alba» (alba.css). Página hecha en diciembre de 2026 con Claude Fable 5.2. -->
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{rob}">
<link rel="canonical" href="https://teots.org/{ruta}">
<meta property="og:locale" content="es_ES">
<meta property="og:type" content="{og_tipo}">
<meta property="og:site_name" content="{SITIO}">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="https://teots.org/{ruta}">
<meta property="og:image" content="https://teots.org/{og_img}">{dim}
<meta property="og:image:alt" content="{esc(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#121120">
<link rel="icon" href="{r}wp-content/uploads/2021/03/cropped-imageonline-co-transparentimage-4-150x150.png" sizes="32x32">
<link rel="icon" href="{r}wp-content/uploads/2021/03/cropped-imageonline-co-transparentimage-4-300x300.png" sizes="192x192">
<link rel="apple-touch-icon" href="{r}wp-content/uploads/2021/03/cropped-imageonline-co-transparentimage-4-300x300.png">
<link rel="preload" href="{r}fuentes/spectral-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r}fuentes/spectral-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}alba.css">
<script>document.documentElement.className += ' js';</script>
{ld_html}
</head>'''

NAV = [('psicologia/', 'Psicología'), ('proceso-crisalida/', 'Proceso Crisálida'), ('https://espacioteots.org/', 'Espacio Teots'),
       ('biblioteca/', 'Biblioteca'), ('contacto/', 'Contacto')]
SUBNAV = [('biblioteca/#catalogo', 'Libros'), ('biblioteca/ver-y-escuchar/', 'Ver y escuchar'), ('recursos/documentales/', 'Documentales'),
          ('recursos/peliculas/', 'Películas'), ('eneagrama/', 'Eneagrama')]

def _href(h, r): return h if h.startswith('http') else r + h

def _cur(h, ruta, exacto=False):
    if h.startswith('http') or not ruta: return ''
    if '#' in h: return ''
    if ruta == h: return ' aria-current="page"'
    if not exacto and ruta.startswith(h): return ' aria-current="true"'
    if not exacto and h == 'biblioteca/' and ruta.startswith(('eneagrama/', 'recursos/')): return ' aria-current="true"'
    return ''

def cabecera(ruta, r):
    def items(ind, sub_cls):
        out = []
        for h, t in NAV:
            if h == 'biblioteca/':
                subs = '\n'.join(f'{ind}    <li><a href="{_href(sh, r)}"{_cur(sh, ruta)}>{st}</a></li>' for sh, st in SUBNAV)
                li_cls = ' class="sub"' if sub_cls == 'nav' else ''
                ul_cls = '' if sub_cls == 'nav' else ' class="secundario"'
                out.append(f'{ind}<li{li_cls}><a href="{_href(h, r)}"{_cur(h, ruta)}>{t}</a>\n{ind}  <ul{ul_cls}>\n{subs}\n{ind}  </ul>\n{ind}</li>')
            else:
                out.append(f'{ind}<li><a href="{_href(h, r)}"{_cur(h, ruta)}>{t}</a></li>')
        return '\n'.join(out)
    return f'''<a class="salto" href="#contenido">Saltar al contenido</a>

<header class="cabecera">
  <div class="ancho barra">
    <a class="marca" href="{r}" aria-label="Teots, inicio"><img src="{r}img/logo-teots.png" width="488" height="150" alt="Teots, The Essence of the Soul"></a>
    <nav class="nav" aria-label="Principal">
      <ul>
{items('        ', 'nav')}
      </ul>
    </nav>
    <a class="boton luz" href="{WA}">WhatsApp</a>
    <a class="abre-menu" href="#mapa" data-abre-menu>Menú</a>
  </div>
</header>

<dialog class="menu" id="menu" aria-label="Menú">
  <div class="ancho">
    <div class="barra">
      <a class="marca" href="{r}" aria-label="Teots, inicio"><img src="{r}img/logo-teots.png" width="488" height="150" alt="Teots, The Essence of the Soul"></a>
      <button class="abre-menu" type="button" data-cierra-menu>Cerrar</button>
    </div>
    <ul class="principal">
{items('      ', 'menu')}
    </ul>
    <p class="acciones"><a class="boton luz" href="{WA}">Escríbenos por WhatsApp</a></p>
  </div>
</dialog>'''

def miga(pasos, r):
    """pasos: [(ruta|None, texto)]; el último es la página actual."""
    lis = [f'<li><a href="{r}">Inicio</a></li>']
    for h, t in pasos[:-1]:
        lis.append(f'<li><a href="{_href(h, r)}">{t}</a></li>')
    lis.append(f'<li aria-current="page">{pasos[-1][1]}</li>')
    return '<nav aria-label="Estás en"><ol class="miga">' + ''.join(lis) + '</ol></nav>'

def portadilla(pasos, r, h1, entradilla='', acciones='', extra='', h1_cls=''):
    cls = f' class="{h1_cls}"' if h1_cls else ''
    ent = f'\n    <p class="entradilla">{entradilla}</p>' if entradilla else ''
    acc = f'\n    <p class="acciones">\n      {acciones}\n    </p>' if acciones else ''
    if extra:
        return f'''<section class="portadilla">
  <div class="ancho rejilla">
    <div class="texto">
      {miga(pasos, r)}
      <h1{cls}>{h1}</h1>{ent}{acc}
    </div>
{extra}
  </div>
</section>'''
    return f'''<section class="portadilla">
  <div class="ancho">
    {miga(pasos, r)}
    <h1{cls}>{h1}</h1>{ent}{acc}
  </div>
</section>'''

def cierre(r):
    return f'''<section class="tramo noche contacto" id="contacto">
  <div class="ancho rejilla">
    <div class="texto">
      <h2 class="titulo">Contacto</h2>
      <p class="entrada">En A Coruña, en Lugo y online.</p>
      <p class="acciones">
        <a class="boton luz" href="{WA}">Escríbenos por WhatsApp</a>
        <a class="boton linea" href="mailto:info@teots.org">Escríbenos por correo</a>
      </p>
      <p class="nota"><a class="enlace" href="{r}contacto/">Direcciones, horarios y precios</a></p>
    </div>
    <ul class="datos">
      <li><span>WhatsApp y teléfono</span><a href="tel:+34644632663">644 63 26 63</a></li>
      <li><span>Correo</span><a href="mailto:info@teots.org">info@teots.org</a></li>
    </ul>
  </div>
</section>'''

def pie(r):
    return f'''<footer class="pie">
  <div class="ancho">
    <a href="{r}" aria-label="Teots, inicio"><img src="{r}img/logo-teots.png" width="488" height="150" alt="Teots, The Essence of the Soul" loading="lazy"></a>
    <nav id="mapa" aria-label="Mapa de la web">
      <ul>
        <li><a href="{r}psicologia/">Psicología</a></li>
        <li><a href="{r}proceso-crisalida/">Proceso Crisálida</a></li>
        <li><a href="https://espacioteots.org/">Espacio Teots</a></li>
        <li><a href="{r}biblioteca/">Biblioteca</a></li>
        <li><a href="{r}eneagrama/">Eneagrama</a></li>
        <li><a href="{r}contacto/">Contacto</a></li>
      </ul>
    </nav>
    <div class="legal">
      <ul>
        <li><a href="{r}inicio-3/aviso-legal/">Aviso legal</a></li>
        <li><a href="{r}inicio-3/politica-de-privacidad/">Política de privacidad</a></li>
      </ul>
      <p>The Essence of the Soul © 2026. Todos los derechos reservados.</p>
    </div>
  </div>
</footer>

<a class="boton luz flota" href="{WA}"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" d="M4 20l1.4-4.3A8 8 0 1 1 8.6 19z"/></svg>WhatsApp</a>

<script src="{r}alba.js"></script>'''

def pagina(ruta, titulo, desc, cuerpo, con_cierre=True, archivo=None, **kw):
    """Monta y escribe una página. cuerpo usa @R@ como prefijo hasta la raíz."""
    r = kw.pop('r', None) or raiz(ruta)
    doc = '\n'.join([cabeza(ruta, titulo, desc, r, **kw), '<body>', cabecera(ruta, r), '', cuerpo.strip('\n').replace('@R@', r).replace('@WA@', WA), '',
                     (cierre(r) + '\n\n</main>\n') if con_cierre else '</main>\n', pie(r), '</body>', '</html>', ''])
    dest = archivo or os.path.join(DOCS, ruta, 'index.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8').write(doc)
    return dest
