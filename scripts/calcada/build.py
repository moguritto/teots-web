#!/usr/bin/env python3
"""Copia calcada de espacioteots.org a partir del ZIP de Simply Static.
Uso: python3 build.py ZIPDIR OUTDIR [extra_files.txt] [config.py]
config.py (opcional) redefine DOMAIN, PAGES, REDIRECTS, EXTERNAL, INSTAGRAM, INSTAGRAM_TXT,
EVENTON_STATIC, SUBS (lista de (regex, sustitución)) y OLD_REDIRECTS_DIR.
"""
import os, re, sys, shutil, json
from urllib.parse import unquote

# Propuestas opcionales (una por archivo en propuestas/; ver propuestas/__init__.py)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propuestas import cargar as cargar_propuestas  # noqa: E402
PROPUESTAS = cargar_propuestas()

SRC, OUT = sys.argv[1], sys.argv[2]
EXTRA = set(open(sys.argv[3]).read().split()) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else set()

# página destino -> carpeta en el ZIP
PAGES = {
    "": "", "terapias/": "terapias/", "salas/": "salas/", "coworking/": "coworking/",
    "coworking/tarifas/": "coworking/tarifas/", "coworking/coruna/": "coworking/coruna/",
    "manuel-lameiro/": "manuel-lameiro/", "tarifas-2026-manuel/": "tarifas-2026-manuel/",
    "ana-andrade/": "ana-andrade/", "lucia-martinez/": "lucia-martinez/",
    "yoga-barbara-carbajal/": "yoga-barbara-carbajal/", "hayat-lanouar/": "hayat-lanouar/",
    "maria-sonoterapia/": "maria-sonoterapia/", "roberto-linares/": "roberto-linares/",
    "aviso-legal/": "aviso-legal/", "politica-de-privacidad/": "politica-de-privacidad/",
}
# direcciones antiguas o no migradas -> página migrada más cercana
REDIRECTS = {
    "alquiler/coruna/": "coworking/coruna/",
    "coworking/coruna-old/": "coworking/coruna/",
    "coworking/tarifas-2/": "coworking/tarifas/",
    "tarifas-2/": "coworking/tarifas/",
    "salas-copy/": "salas/",
    "espacio-teots-salas-en-lugo/": "salas/",
    "espacio-teots-one-page/": "coworking/",
    "info/": "coworking/",
    "eventos/": "terapias/",
    "events/": "terapias/",
    "masaje-jhon-fernando-hidalgo-zapata/": "terapias/",
    "videos/": "",
    "alquiler/": "coworking/",
    "tarifas/": "coworking/tarifas/",
    "patricia-albarran/": "terapias/",
    "events/relaciones-de-pareja-taller-grupal/": "ana-andrade/",
}
EXTERNAL = {"recursos/": "https://teots.org/recursos/"}
DOMAIN = "espacioteots.org"
INSTAGRAM = "https://www.instagram.com/espacioteots/"
INSTAGRAM_TXT = "Ver Espacio Teots en Instagram"
SUBS = []
OLD_REDIRECTS_DIR = None
LIVE_JSON = None  # HTML descargado tal cual de la web (sin sesión); si está, manda sobre el del ZIP
EXTRA_PAGES = []  # páginas que se añaden aparte (p. ej. textos legales de la copia anterior)
PHONE = re.compile(r"^/[\w-]+/(?:34)?(\d{9})/?$")
UNWANTED_SCRIPT = re.compile(r"pixelyoursite|pys[-_]|fbq\(|googletagmanager|gtag\(|google-analytics|xmlrpc", re.I)

def norm_page(p):
    p = unquote(p.split("#")[0].split("?")[0]).lstrip("/")
    if p and not p.endswith("/") and "." not in p.rsplit("/", 1)[-1]:
        p += "/"
    return p

def page_target(p):
    p = norm_page(p)
    if p in PAGES or p in EXTRA_PAGES: return p
    if p in REDIRECTS: return REDIRECTS[p]
    return None

unknown_links = {}
deps = set()

def rel_prefix(dest):
    d = dest.count("/")
    return "../" * d if d else "./"

EVENTON_STATIC = """<div class="elementor-widget-container"><div class="evo-estatico" style="max-width:800px;margin:0 auto;font-family:Poppins,sans-serif">
<p style="font-family:Poppins,sans-serif;font-weight:800;font-size:30px;color:#202124;margin:0 0 12px">CADA JUEVES</p>
<div style="background:#ECECEC;border-radius:10px;padding:16px 20px;color:#fff">
<div style="display:flex;gap:16px;align-items:baseline;flex-wrap:wrap"><span style="font-weight:800;font-size:22px">19:00 – 20:00</span><span style="font-weight:800;font-size:20px;text-transform:uppercase">Meditación</span></div>
<p style="color:#6b6b6b;margin:10px 0 0;font-size:14px;line-height:1.6">Un espacio de pausa, conexión y escucha interior. A través de la respiración consciente y el silencio compartido, abrimos la puerta a un estado de presencia profunda. No se requiere experiencia previa. Solo traer ropa cómoda y disposición a estar.<br><strong>Espacio Teots</strong> · Rúa Anduriñas, 17, entresuelo. 27004 Lugo</p>
</div></div></div>"""

WIDGETS = {}  # clase del widget de Elementor -> HTML fijo que sustituye su contenido

def replace_widget(html, cls, new):
    out, pos = [], 0
    for m in re.finditer(r'<div class="elementor-element[^"]*\b' + re.escape(cls) + r'\b[^"]*"[^>]*>', html):
        if m.start() < pos: continue
        i, depth = m.end(), 1
        for t in re.finditer(r"<(/?)div\b[^>]*>", html[i:]):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                end = i + t.start()
                out.append(html[pos:m.end()]); out.append(new); pos = end
                break
    out.append(html[pos:])
    return "".join(out)

REMOVE_IF_CONTAINS = []  # quita el widget entero si contiene alguno de estos textos

def remove_widgets(html):
    if not REMOVE_IF_CONTAINS:
        return html
    out, pos = [], 0
    for m in re.finditer(r'<div class="elementor-element[^"]*\belementor-widget\b[^"]*"[^>]*>', html):
        if m.start() < pos: continue
        i, depth = m.end(), 1
        for t in re.finditer(r"<(/?)div\b[^>]*>", html[i:]):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                end = i + t.end()
                block = html[m.start():end]
                if any(k in block for k in REMOVE_IF_CONTAINS):
                    out.append(html[pos:m.start()]); pos = end
                break
    out.append(html[pos:])
    return "".join(out)

def replace_eventon(html):
    w = dict(WIDGETS)
    if EVENTON_STATIC:
        w.setdefault("elementor-widget-EventON", EVENTON_STATIC)
    for cls, new in w.items():
        html = replace_widget(html, cls, new)
    return html

def fix_lang_and_blank(html):
    """Idioma del documento en español y rel="noopener" en los enlaces que abren pestaña nueva."""
    html = re.sub(r'<html lang="en-US"', '<html lang="es"', html, count=1)
    def rel(m):
        tag = m.group(0)
        if not re.search(r'\btarget=["\']_blank["\']', tag, re.I):
            return tag
        r = re.search(r'\brel=(["\'])(.*?)\1', tag, re.I | re.S)
        if r:
            if re.search(r'\bnoopener\b|\bnoreferrer\b', r.group(2), re.I):
                return tag
            return tag[:r.start(2)] + (r.group(2) + ' noopener').strip() + tag[r.end(2):]
        return tag[:2] + ' rel="noopener"' + tag[2:]
    return re.sub(r'<a\b[^>]*>', rel, html, flags=re.I | re.S)

def fix_skip_link(html):
    """Enlace para saltar al contenido: en español y con destino (id="content") aunque la página no tenga <main>."""
    html = html.replace('href="#content">Skip to content</a>', 'href="#content">Saltar al contenido</a>')
    if 'href="#content"' in html and not re.search(r'\bid="content"', html):
        html = html.replace('<div data-elementor-type="wp-page"', '<div id="content" data-elementor-type="wp-page"', 1)
    return html

TRADUCCIONES = [
    ('>Videos<', '>Vídeos<'), ('>VIDEOS</span>', '>VÍDEOS</span>'),
    ('<title>Videos |', '<title>Vídeos |'), ('ALL RIGHTS RESERVED', 'TODOS LOS DERECHOS RESERVADOS'), ('The Essence Of The Soul', 'The Essence of the Soul'), ('content="Videos', 'content="Vídeos'),
    ('output-onlinepngtools-5.png" class="attachment-medium_large size-medium_large wp-image-4508" alt=""', 'output-onlinepngtools-5.png" class="attachment-medium_large size-medium_large wp-image-4508" alt="Teots, The Essence of the Soul"'),
    ('output-onlinepngtools-5.png" class="attachment-large size-large wp-image-4508" alt=""', 'output-onlinepngtools-5.png" class="attachment-large size-large wp-image-4508" alt="Teots, The Essence of the Soul"'),
    ('google-reviews-300x188.png" class="attachment-medium size-medium wp-image-9487" alt=""', 'google-reviews-300x188.png" class="attachment-medium size-medium wp-image-9487" alt="Opiniones en Google"'),
    ('<a href="https://elarbolsuizo.com/politica-de-cookies/" target="_blank" rel="noopener"><br /></a>', '<br />'),
    ('aria-label="Menu Toggle"', 'aria-label="Abrir o cerrar el menú"'),
    ('elementor-screen-only">Menu<', 'elementor-screen-only">Menú<'),
    ('elementor-screen-only">Phone<', 'elementor-screen-only">Teléfono<'),
    ('elementor-screen-only">Whatsapp<', 'elementor-screen-only">WhatsApp<'),
    ('elementor-screen-only">Youtube<', 'elementor-screen-only">YouTube<'),
    ('elementor-screen-only">Facebook-f<', 'elementor-screen-only">Facebook<'),
    ('elementor-screen-only">Telegram-plane<', 'elementor-screen-only">Telegram<'),
    ('"shareOnFacebook":"Share on Facebook","shareOnTwitter":"Share on Twitter","pinIt":"Pin it","download":"Download","downloadImage":"Download image","fullscreen":"Fullscreen","zoom":"Zoom","share":"Share","playVideo":"Play Video","previous":"Previous","next":"Next","close":"Close","a11yCarouselWrapperAriaLabel":"Carousel | Horizontal scrolling: Arrow Left & Right","a11yCarouselPrevSlideMessage":"Previous slide","a11yCarouselNextSlideMessage":"Next slide","a11yCarouselFirstSlideMessage":"This is the first slide","a11yCarouselLastSlideMessage":"This is the last slide","a11yCarouselPaginationBulletMessage":"Go to slide"',
     '"shareOnFacebook":"Compartir en Facebook","shareOnTwitter":"Compartir en Twitter","pinIt":"Guardar en Pinterest","download":"Descargar","downloadImage":"Descargar imagen","fullscreen":"Pantalla completa","zoom":"Ampliar","share":"Compartir","playVideo":"Reproducir vídeo","previous":"Anterior","next":"Siguiente","close":"Cerrar","a11yCarouselWrapperAriaLabel":"Carrusel | Desplazamiento horizontal: flechas izquierda y derecha","a11yCarouselPrevSlideMessage":"Diapositiva anterior","a11yCarouselNextSlideMessage":"Diapositiva siguiente","a11yCarouselFirstSlideMessage":"Esta es la primera diapositiva","a11yCarouselLastSlideMessage":"Esta es la última diapositiva","a11yCarouselPaginationBulletMessage":"Ir a la diapositiva"'),
]

def traducir_restos(html):
    """Textos de WordPress/Elementor que quedaron en inglés (menú, lectores de pantalla, carrusel)."""
    for a, b in TRADUCCIONES:
        html = html.replace(a, b)
    return html

def quitar_css_sobrante(html):
    """La hoja del feed de Instagram iba dos veces en todas las páginas; se deja una y solo donde hay feed."""
    links = re.findall(r"<link rel='stylesheet' id='sbi_?styles-css'[^>]*>\n?", html)
    if not links:
        return html
    usa = 'id="sb_instagram' in html or 'id="sbi_' in html
    for i, l in enumerate(links):
        if not usa or i > 0:
            html = html.replace(l, '', 1)
    return html

CSS_EXTRA = []  # (texto que debe tener la página, CSS); se redefine en cfg_*.py

def css_extra(html):
    """Añade en <head> los ajustes de CSS de CSS_EXTRA que tocan a esta página."""
    reglas = [css for marca, css in CSS_EXTRA if marca in html and css not in html]
    if not reglas:
        return html
    return html.replace('</head>', '<style id="teots-ajustes">' + ''.join(reglas) + '</style>\n</head>', 1)

def clean_html(html):
    # quitar scripts de seguimiento (PixelYourSite, Google)
    def drop_script(m):
        return "" if UNWANTED_SCRIPT.search(m.group(0)) else m.group(0)
    html = re.sub(r"<script\b[^>]*>.*?</script>", drop_script, html, flags=re.S | re.I)
    html = re.sub(r"<link\b[^>]*(?:xmlrpc|wp-json|EditURI|shortlink|alternate\" type=\"application/(?:rss|json)|oembed)[^>]*>", "", html, flags=re.I)
    html = re.sub(r"<link\b[^>]*pixelyoursite[^>]*>", "", html, flags=re.I)
    # enlaces sobrantes a royal-elementor-addons
    html = re.sub(r'<a\b[^>]*href="https?://royal-elementor-addons\.com[^"]*"[^>]*>(.*?)</a>', r"\1", html, flags=re.S | re.I)
    # feed de Instagram (necesita servidor) -> enlace al perfil
    html = re.sub(r'<div id="instagram-gallery-feed-\d+" class="instagram-gallery-feed"[^>]*>\s*<!-- <FeedContainer/> -->',
                  lambda m: '<div class="instagram-gallery-feed" style="text-align:center;padding:24px 0">'
                  '<a href="' + INSTAGRAM + '" target="_blank" rel="noopener" '
                  'style="display:inline-block;padding:12px 26px;border-radius:6px;background:#F5F5F5;color:#A29171;'
                  'font-family:Poppins,sans-serif;font-weight:600;font-size:15px;text-decoration:none">'
                  + INSTAGRAM_TXT + '</a>', html)
    html = replace_eventon(html)
    html = remove_widgets(html)
    html = re.sub(r"<script\b[^>]*insta-gallery[^>]*></script>", "", html, flags=re.I)
    html = re.sub(r"<link\b[^>]*(?:insta-gallery|youtube-feed-pro/css/(?:https|/|\.\./))[^>]*>", "", html, flags=re.I)
    for a, b in SUBS:
        html = re.sub(a, b, html, flags=re.S)
    html = fix_lang_and_blank(html)
    html = fix_skip_link(html)
    html = traducir_restos(html)
    html = quitar_css_sobrante(html)
    html = css_extra(html)
    return html

def absolutizar_seo(html):
    """Open Graph, Twitter y datos estructurados necesitan direcciones completas (https://dominio/...)."""
    base = f"https://{DOMAIN}/"
    html = re.sub(r'(<meta (?:property|name)="(?:og:image(?::secure_url)?|twitter:image|msapplication-TileImage)" content=")(?:\.\./|\./)*(wp-content/[^"]*")',
                  lambda m: m.group(1) + base + m.group(2), html)
    def ld(m):
        j = m.group(2)
        j = re.sub(r'":"(?:\.\./|\./)+(wp-content/)', lambda x: '":"' + base + x.group(1), j)
        j = re.sub(r'"(url|@id)":"/(?!/)', lambda x: '"' + x.group(1) + '":"' + base, j)
        j = j.replace('"inLanguage":"en-US"', '"inLanguage":"es"').replace('"url":"' + base + 'es/"', '"url":"' + base + '"')
        return m.group(1) + j + m.group(3)
    return re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', ld, html, flags=re.S)

META = {}  # ruta -> (título, descripción); se redefine en cfg_*.py

def aplicar_meta(html, dest):
    """Título y descripción propios para la página (y sus copias en Open Graph y Twitter)."""
    html = re.sub(r'<meta [^>]*content="[^"]*\u200b[^>]*>', lambda m: m.group(0).replace('\u200b', ''), html)  # espacio invisible
    titulo, desc = META.get(dest, (None, None))
    if titulo:
        html = re.sub(r'<title>[^<]*</title>', '<title>' + titulo + '</title>', html, count=1)
        html = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*', lambda m: m.group(1) + titulo, html)
    if desc:
        html = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*', lambda m: m.group(1) + desc, html)
    return html

CARGA_DIFERIDA = {}  # ruta o "*" -> patrones de src; se redefine en cfg_*.py

def carga_diferida(html, dest):
    """loading="lazy" en las imágenes de CARGA_DIFERIDA que no lo llevan (todas quedan fuera de la primera pantalla)."""
    pats = CARGA_DIFERIDA.get("*", []) + CARGA_DIFERIDA.get(dest, [])
    if not pats:
        return html
    def img(m):
        t = m.group(0)
        src = re.search(r'\bsrc="([^"]*)"', t)
        if 'loading=' in t or not src or not any(re.search(p, src.group(1)) for p in pats):
            return t
        return '<img loading="lazy"' + t[4:]
    return re.sub(r'<img\b[^>]*>', img, html)

def rewrite_html(html, dest, src_page):
    rp = rel_prefix(dest)
    rpe = rp.replace("/", "\\/")
    # recursos: /wp-content, /wp-includes (normales y escapados en JSON)
    for m in re.finditer(r"(?<![\w/.])/(wp-content|wp-includes)/[^\s\"'()<>\\,&]+", html):
        deps.add(unquote(m.group(0)[1:].split("?")[0].split("#")[0]))
    for m in re.finditer(r"\\/(wp-content|wp-includes)\\/[^\s\"'()<>,&]+", html):
        deps.add(unquote(m.group(0).replace("\\/", "/")[1:].split("?")[0]))
    html = re.sub(r"(?<![\w/.])/(wp-content|wp-includes)/", lambda m: rp + m.group(1) + "/", html)
    html = re.sub(r"(?<![\w.\\])\\/(wp-content|wp-includes)\\/", lambda m: rpe + m.group(1) + "\\/", html)

    # enlaces a páginas
    def fix_link(m):
        attr, q, url = m.group(1), m.group(2), m.group(3)
        if url.startswith("//"):
            return m.group(0)
        frag = "#" + url.split("#", 1)[1] if "#" in url else ""
        if url.split("#")[0] == "" :
            return m.group(0)
        if attr == "action":
            return f'{attr}={q}#{q}'
        ph = PHONE.match(url.split("#")[0])
        if ph:
            return f'{attr}={q}tel:+34{ph.group(1)}{q}'
        if norm_page(url) in EXTERNAL:
            return f'{attr}={q}{EXTERNAL[norm_page(url)]}{q}'
        t = page_target(url)
        if t is None:
            unknown_links.setdefault(norm_page(url), set()).add(src_page)
            t = ""  # a la portada
        return f'{attr}={q}{rp}{t}{frag}{q}'
    html = re.sub(r'(href|action)=(["\'])(/(?!/)[^"\']*)\2', fix_link, html)
    # canonical/og a dominio final
    html = re.sub(r'(<link rel="canonical" href=")([^"]*)(")', lambda m: m.group(1) + f"https://{DOMAIN}/" + dest + m.group(3), html)
    html = re.sub(r'(<meta property="og:url" content=")([^"]*)(")', lambda m: m.group(1) + f"https://{DOMAIN}/" + dest + m.group(3), html)
    html = absolutizar_seo(html)
    html = aplicar_meta(html, dest)
    html = carga_diferida(html, dest)
    for propuesta in PROPUESTAS:
        html = propuesta.aplicar(html, dest, rp)
    return html

def css_deps_and_rewrite(path_rel):
    p = os.path.join(SRC, path_rel)
    try:
        css = open(p, encoding="utf-8", errors="replace").read()
    except FileNotFoundError:
        return None, []
    base = os.path.dirname(path_rel)
    found = []
    def fix(m):
        u = m.group(2).strip()
        if u.startswith(("data:", "http:", "https:", "#")) or u.startswith("//"):
            return m.group(0)
        clean = unquote(u.split("?")[0].split("#")[0])
        if clean.startswith("/"):
            target = clean[1:]
            newu = os.path.relpath(target, base or ".") + (u[len(u.split("?")[0].split("#")[0]):])
            found.append(target)
            return f"url({m.group(1)}{newu}{m.group(1)})"
        target = os.path.normpath(os.path.join(base, clean))
        found.append(target)
        return m.group(0)
    css2 = re.sub(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)", fix, css)
    for m in re.finditer(r"@import\s+['\"]([^'\"]+)['\"]", css2):
        u = m.group(1)
        if not u.startswith("http"):
            found.append(os.path.normpath(os.path.join(base, u.lstrip("/") if u.startswith("/") else u)))
    return css2, found

def redirect_page(target, dest):
    rp = rel_prefix(dest)
    url = rp + target
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Redirigiendo…</title>
<meta name="robots" content="noindex"><link rel="canonical" href="https://{DOMAIN}/{target}">
<meta http-equiv="refresh" content="0; url={url}"><script>location.replace({json.dumps(url)}+location.hash)</script></head>
<body><a href="{url}">Continuar</a></body></html>"""

if len(sys.argv) > 4:
    exec(open(sys.argv[4], encoding="utf-8").read(), globals())

if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)

LIVE = json.load(open(LIVE_JSON, encoding="utf-8")) if LIVE_JSON else {}
def live_norm(h):
    for pre in ("https://", "http://", "//"):
        h = h.replace(pre + DOMAIN + "/", "/").replace(pre.replace("/", "\\/") + DOMAIN + "\\/", "\\/")
    return h.replace('href="https://' + DOMAIN + '"', 'href="/"')

for dest, src in PAGES.items():
    f = os.path.join(SRC, src, "index.html")
    if src in LIVE and LIVE[src].get("status") == 200:
        html = live_norm(LIVE[src]["html"])
    else:
        html = open(f, encoding="utf-8").read()
    html = clean_html(html)
    html = rewrite_html(html, dest, "/" + dest)
    os.makedirs(os.path.join(OUT, dest), exist_ok=True)
    open(os.path.join(OUT, dest, "index.html"), "w", encoding="utf-8").write(html)

for dest, target in REDIRECTS.items():
    os.makedirs(os.path.join(OUT, dest), exist_ok=True)
    open(os.path.join(OUT, dest, "index.html"), "w", encoding="utf-8").write(redirect_page(target, dest))

# redirecciones de la copia anterior (direcciones antiguas)
if OLD_REDIRECTS_DIR:
    for dp, _, fs in os.walk(OLD_REDIRECTS_DIR):
        for fn in fs:
            if fn != "index.html": continue
            src = os.path.join(dp, fn)
            if "data-redireccion" not in open(src, encoding="utf-8").read(): continue
            rel = os.path.relpath(src, OLD_REDIRECTS_DIR)
            dst = os.path.join(OUT, rel)
            if not os.path.exists(dst):
                os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst)

# dependencias (con CSS recursivo)
todo = list(deps | EXTRA)
done = set()
missing = []
while todo:
    d = os.path.normpath(todo.pop())
    if d in done: continue
    done.add(d)
    sp = os.path.join(SRC, d)
    if not os.path.isfile(sp):
        missing.append(d); continue
    op = os.path.join(OUT, d)
    os.makedirs(os.path.dirname(op), exist_ok=True)
    if d.endswith(".css"):
        css, found = css_deps_and_rewrite(d)
        open(op, "w", encoding="utf-8").write(css)
        todo.extend(found)
    else:
        shutil.copy2(sp, op)

for propuesta in PROPUESTAS:
    if hasattr(propuesta, "preparar"):
        propuesta.preparar(OUT)
open(os.path.join(OUT, ".nojekyll"), "w").write("")
open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n".format(DOMAIN=DOMAIN))
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f"  <url><loc>https://{DOMAIN}/{p}</loc></url>" for p in PAGES]
sm.append("</urlset>")
open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")

json.dump({"missing": sorted(set(missing)), "unknown_links": {k: sorted(v) for k, v in unknown_links.items()}},
          open(os.path.join(os.path.dirname(OUT.rstrip("/")) or ".", "informe_build.json"), "w"), ensure_ascii=False, indent=1)
print("archivos:", sum(len(f) for _, _, f in os.walk(OUT)), "faltan:", len(set(missing)), "enlaces desconocidos:", len(unknown_links))
