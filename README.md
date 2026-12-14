# Web de teots.org

Web pública de **Teots, The Essence of the Soul** ([teots.org](https://teots.org/)). Es una web estática:
HTML, CSS, JavaScript e imágenes, sin base de datos ni servidor propio.

- La portada (`docs/index.html`) está hecha a mano con el sistema de diseño «alba».
- El resto de páginas es una **copia calcada** de la antigua web de WordPress (26/10/2026), guardada
  con el plugin Simply Static. Se ve igual que la original en ordenador y en móvil.
- Dirección de prueba: https://moguritto.github.io/teots-web/

## Verla en local

No hace falta instalar nada salvo Python 3 (viene con macOS):

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

y abre http://127.0.0.1:8000/ en el navegador. Para pararlo, `Ctrl+C`.

## Pruebas

Desde la raíz del repositorio:

```bash
python3 pruebas/comprobar_html.py      # sin dependencias
node pruebas/navegador.cjs             # necesita Node.js y Playwright
```

- `comprobar_html.py` revisa todas las páginas de `docs/`:
  - **Básico:** `<!doctype>`, `lang="es"`, `<title>`, que existen los enlaces, imágenes, scripts y estilos
    internos, anclas, `rel="noopener"` en enlaces que abren pestaña nueva, `alt` en imágenes, JSON válidos
    y `console.log` olvidados.
  - **SEO:** títulos y descripciones únicos, `canonical` y `og:image` con dirección completa (y que la
    imagen existe), datos estructurados (JSON-LD) válidos, y `sitemap.xml` y `robots.txt` coherentes con
    las páginas.
  - **Restos de spam o inyección:** scripts o iframes de dominios no previstos, enlaces externos en
    bloques ocultos, redirecciones a otros sitios y direcciones mal escritas.
  - Los avisos no hacen fallar.
- `navegador.cjs` abre las páginas principales en Chromium a 360 px (móvil), 768 px (tableta) y 1280 px
  (ordenador), con un servidor local en el puerto 8098. Falla si hay errores de JavaScript, archivos
  internos que no cargan o páginas que se salen por los lados. Con una carpeta como argumento
  (`node pruebas/navegador.cjs capturas`) guarda capturas de página completa.
  Para instalar Playwright la primera vez: `npm install --no-save playwright && npx playwright install chromium`.

Las dos devuelven un código de error si algo falla, así que sirven para comprobar antes de publicar.

## Cambiar un texto

**Lo más fácil: el editor visual.** Abre https://teots.org/editor/ (sirve para las cinco webs: Espacio
Teots, Teots, APDER, Iani Village y Teots AI). Pincha un texto, una foto o un enlace en la página,
cámbialo y pulsa **Publicar**. La primera vez en cada dispositivo pide conectar con GitHub (los pasos
están en el propio editor).

**A mano en GitHub:**

1. Entra en https://github.com/moguritto/teots-web y abre `docs/`.
2. Abre la página (por ejemplo `docs/index.html`) y pulsa el lápiz (**Edit this file**, «editar este archivo»).
3. Busca el texto (Ctrl+F) y cámbialo. Toca solo el texto entre `>` y `<`.
4. Pulsa **Commit changes…** («confirmar cambios») y otra vez **Commit changes**. En uno o dos minutos
   está en la web.

## Despliegue

GitHub Pages publica la carpeta `docs/` de la rama `main` tal cual, sin compilar nada. El dominio
`teots.org` está en `docs/CNAME` y `docs/.nojekyll` evita que GitHub procese los archivos. Cada cambio en
`main` se publica solo en uno o dos minutos.

## Portada «alba» (noviembre de 2026)

`docs/index.html` no sale de WordPress. **No la regeneres con `scripts/calcada/build.py`**, porque la pisaría.

- `docs/alba.css`: el diseño (colores, letras y piezas). Su cabecera explica cómo montar otra página con
  el mismo estilo; la página de error `docs/404.html` ya lo usa.
- `docs/alba.js`: cabecera y menú. `docs/ala.js`: el ala de libélula de la portada.
- `docs/fuentes/`: letras alojadas en la web (Spectral y Jost, licencia OFL).
- `docs/fuentes/google/`: Nunito Sans y Poppins para las páginas calcadas, también alojadas aquí (licencia OFL,
  de Fontsource) para no pedir nada a Google.
- `docs/img/`: fotos optimizadas e imagen para compartir.

## Regenerar la copia calcada (solo para quien mantenga la web)

```bash
python3 scripts/calcada/build.py <carpeta-del-zip> docs scripts/calcada/extra.txt scripts/calcada/cfg_teots.py
python3 scripts/calcada/accesibilidad.py docs
```

- `build.py` + `cfg_teots.py`: generan `docs/` desde el ZIP de Simply Static (direcciones relativas, sin
  rastreadores, formularios y widgets que necesitan servidor cambiados por WhatsApp/correo,
  redirecciones desde direcciones antiguas, `lang="es"`, `rel="noopener"` y textos sueltos en inglés
  traducidos).
- `accesibilidad.py`: da nombre a los enlaces de imagen, tarjetas y vídeos incrustados.
- En `cfg_teots.py` están también:
  - `META`: títulos y descripciones propios.
  - `CARGA_DIFERIDA`: imágenes que van con `loading="lazy"`.
  - `CSS_EXTRA`: ajustes de CSS por página.
  - Las correcciones de erratas en `SUBS`.
- `extra.txt`: archivos que Elementor carga a demanda. `test.cjs`: comprobación antigua con Playwright.

## Propuestas opcionales

`scripts/calcada/propuestas/` guarda cambios que se pueden quedar o no, uno por archivo (`p1_…`, `p2_…`).
Para descartar uno, se mueve su archivo a `_OLD/`; para aplicarlos a `docs/` sin regenerar:

```bash
python3 scripts/calcada/aplicar_propuestas.py docs
```

`build.py` también los aplica al regenerar. Las capturas de antes y después están en `_propuestas/`.

## Estructura

```
docs/                 la web publicada
  index.html          portada (a mano)
  404.html            página de error (a mano, estilo alba)
  alba.css, alba.js, ala.js, fuentes/, img/
  <página>/index.html páginas de la copia calcada (y redirecciones de direcciones antiguas)
  wp-content/, wp-includes/   estilos, scripts, fotos y vídeos de WordPress
  editor/index.html   editor visual (una sola página, no indexada)
pruebas/              pruebas automáticas (ver arriba)
scripts/calcada/      generador de la copia calcada
servidor-editor/      servidor del editor (Cloudflare Worker): propuestas de personas sin GitHub
_OLD/                 archivos retirados, guardados sin borrar (ver _OLD/LEEME.md)
```

El editor publica con la API de GitHub usando el código de acceso que se guarda en el navegador de quien
edita. `servidor-editor/` se instala con `instalar.command` (en macOS) y no forma parte de la web publicada.
