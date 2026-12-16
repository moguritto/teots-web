# Web de teots.org

Copia **calcada** de teots.org (26/10/2026): la web original de WordPress guardada tal cual con el plugin Simply Static, solo con las páginas elegidas. Se ve igual que la original en ordenador y en móvil.

- Dirección de prueba: https://moguritto.github.io/teots-web/
- La web está en **`docs/`**. Cada página es un `index.html` dentro de una carpeta con el nombre de su dirección (`docs/index.html` es la portada).
- Estilos, letras, fotos y vídeos están en `docs/wp-content/` y `docs/wp-includes/`, como en WordPress. No hace falta tocarlos.

## Portada nueva (noviembre de 2026)

`docs/index.html` ya no sale de WordPress: está hecha a mano. **No la regeneres con `scripts/calcada/build.py`**, porque la pisaría.

- `docs/alba.css`: el diseño (colores, letras y piezas). Su cabecera explica cómo montar otra página con el mismo estilo.
- `docs/alba.js`: cabecera y menú. `docs/ala.js`: el ala de libélula de la portada.
- `docs/fuentes/`: letras alojadas en la web (Spectral y Jost, licencia OFL). `docs/img/`: fotos optimizadas e imagen para compartir.
- La portada anterior sigue en el historial de Git.

## Páginas interiores nuevas (diciembre de 2026)

Las páginas principales ya no son la copia de WordPress: están hechas a mano con el mismo diseño de la portada («alba»). **No las regeneres con `scripts/calcada/build.py`**, porque las pisaría. Cada una lleva en su cabecera el comentario «Página rehecha en diciembre de 2026 con Claude Fable 5.2», para saber cuáles son.

- **Rehechas (22):** Psicología, Proceso Crisálida, Contacto, Recursos, Vídeos, Libros (estas tres son redirecciones a la Biblioteca desde el 16/12/2026), Documentales, Películas, Eneagrama, los nueve eneatipos, Sobre mí, Aviso legal, Política de privacidad y la página 404. La portada (noviembre) no se ha tocado.
- **Siguen como copia de WordPress (24):** las 16 fichas de películas y documentales, Meditación y siete páginas a las que no enlaza nadie (Crisálida rabia y patrones, Descarga psico-corporal, Expresión corporal, La importancia de los hábitos, Retiro de verano 2023 y Yoga).
- **Para hacer otra página interior:** copia `docs/psicologia/index.html`, cambia título, descripción, dirección canónica y contenido, y ajusta los `../` según la profundidad de la carpeta. Las piezas (portadilla, pliego, prosa, lista, tabla, fichas, vídeos, lugares, eneagrama) están explicadas en `docs/alba.css`, en el bloque «Páginas interiores».
- **Fotos nuevas** en `docs/img/`: `libros/` (cubiertas), `carteles/` (películas y documentales) y `videos/` (carátulas, con el identificador de YouTube como nombre). Los vídeos se abren al pulsar, con el reproductor sin cookies; hasta entonces la página no pide nada a YouTube.
- **Lo que no se trasladó:** las descargas en PDF de libros de las páginas de Eneagrama (obras con derechos; quedan los enlaces de compra) y los mapas incrustados de Google en Contacto (quedan los enlaces de ubicación). Las versiones anteriores siguen en el historial de Git.
- **Comprobado el 14/12/2026:** enlaces e imágenes internos de las 23 páginas con este diseño, una sola `h1` por página, textos alternativos, y vista en ordenador y en móvil. Los 83 vídeos se comprobaron en YouTube: cuatro ya no existían y se quitaron; uno no permite incrustarse y solo enlaza.
- **Pendiente de decidir:** pasar las fichas de películas y documentales al diseño nuevo (hoy incrustan la película completa desde Drive o Mega), el enlace del GPT del eneatipo 1 y el resto de páginas sueltas.

## Megamenú (diciembre de 2026)

En ordenador, cada entrada de la cabecera abre una hoja a todo el ancho (de noche sobre la portada, clara cuando la cabecera es sólida). En móvil, el menú a pantalla completa enseña las secciones de cada página.

- **Una sola fuente:** la lista `MENU` de `docs/alba.js`. Para cambiar un texto, un enlace o una foto de las hojas se cambia allí y vale para todas las páginas. El editor visual no llega a esos textos; los nombres de la cabecera (Psicología, Biblioteca…) sí se siguen cambiando en cada página.
- **No toca el HTML de las páginas:** `alba.js` monta el menú sobre la cabecera que ya lleva cada una. Sin JavaScript queda el menú sencillo de siempre. Una página nueva que copie la cabecera lo tiene sin hacer nada.
- **Estilos:** bloque «Megamenú» al final de `docs/alba.css`. **Fotos:** `docs/img/menu/`.
- **Añadir una entrada con hoja:** poner su enlace en la cabecera de las páginas y su ficha en `MENU` (misma dirección).
- **Comprobado el 15/12/2026 en Chrome:** ratón (abrir, pasar a la hoja, cruzar rápido la barra, salir), teclado (el botón de la flecha abre, Tab entra en la hoja, Escape cierra), táctil, anchos desde 992 px y el menú sencillo sin JavaScript. Sin probar en Safari ni en Firefox.
- Las páginas que siguen como copia de WordPress no lo llevan (tienen su cabecera antigua).

## Biblioteca (diciembre de 2026)

`/biblioteca/` sustituye a «Recursos» desde el 16/12/2026: catálogo de 170 libros con buscador, filtros y una ficha por libro; «Ver y escuchar» (156 vídeos, charlas, meditaciones y músicas) y «Apoyos y servicios». La estructura sigue la de la biblioteca de APDER, con el diseño «alba».

- **Se genera, no se edita a mano:** `python3 scripts/biblioteca/generar.py` escribe `docs/biblioteca/index.html`, las 170 fichas (`docs/biblioteca/<libro>/`), `ver-y-escuchar/`, `apoyos/`, las redirecciones de las direcciones antiguas y el mapa del sitio. Para cambiar un libro o un material se cambia el dato en `scripts/biblioteca/libros.json` o `materiales.json` y se vuelve a lanzar. Un cambio hecho con el editor visual en esas páginas se pierde al regenerar.
- **A mano:** `docs/biblioteca/biblioteca.css` y `biblioteca.js` (si cambian, subir `V` en `generar.py`). La cabecera y el pie de estas páginas salen de `scripts/biblioteca/maqueta.py`: si cambia el menú de la web hay que cambiarlo allí, en las páginas hechas a mano y en `MENU`.
- **Portadas:** foto de cada libro en `docs/biblioteca/portadas/<ISBN>.jpg` (360 px de ancho; 170 de 170 el 16/12/2026), bajadas de Casa del Libro con `python3 scripts/biblioteca/portadas.py` (si un libro nuevo no la tiene, la ficha usa la tapa dibujada con CSS, que también queda debajo de la foto si no carga). Las cubiertas son de las editoriales y están para reconocer el libro. Si añades libros: `portadas.py`, `amazon.py` y `generar.py`, en ese orden.
- **Amazon:** campo `amazon` de cada libro en `libros.json`, lo rellena `python3 scripts/biblioteca/amazon.py`. 158 enlaces van a la página del libro (comprobada: existe y lleva su ISBN) y 12 a una búsqueda por ISBN (Amazon limita las consultas o el ISBN no tiene versión de 10 cifras).
- **Datos:** `libros.json` es la selección de libros para pacientes (28/11/2026) más seis libros de la página antigua que Mannu pidió conservar (16/12/2026): La vía del no apego, El silencio habla, Exploraciones psicodélicas, Budismo zen y psicoanálisis, Ami y A la sombra del manzano rosal. `materiales.json` lleva solo campos públicos. En «Ver y escuchar» entra lo que tiene enlace público comprobado; quedan fuera audiolibros y películas completas, Instagram, textos, carpetas y lo que pide ir acompañado. Cada ficha enlaza a su página original: no se incrusta nada ni se guardan miniaturas (`docs/img/videos/` ya no se usa).
- **Direcciones antiguas:** `/recursos/`, `/recursos/libros/` y `/libros/` llevan a `/biblioteca/`; `/recursos/videos/` y `/videos/`, a `/biblioteca/ver-y-escuchar/`. Películas y Documentales siguen en `/recursos/peliculas/` y `/recursos/documentales/`, ahora dentro de Biblioteca.
- **Comprobado el 16/12/2026:** enlaces internos de las 187 páginas con este diseño; las 170 portadas (cargan todas) y los enlaces a librerías (cada página lleva el ISBN y el título del libro); filtros, buscador, orden, enlace copiable, teclado, móvil y sin JavaScript, en Chrome. Sin probar en Safari ni en Firefox.

## Cambiar un texto (lo más fácil)

Abre el **editor visual**: https://teots.org/editor/ — sirve para las cinco webs (Espacio TEOTS, TEOTS, APDER, Iani Village y TEOTS AI). Pincha un texto, una foto o un enlace en la página, cámbialo y pulsa **Publicar**. La primera vez en cada dispositivo pide conectar con GitHub (los pasos están en el propio editor).

## Cambiar un texto a mano en GitHub

1. Entra en https://github.com/moguritto/teots-web y abre `docs/`.
2. Abre la página (por ejemplo `docs/index.html`) y pulsa el lápiz (**Edit this file**).
3. Busca el texto (Ctrl+F) y cámbialo. Toca solo el texto entre `>` y `<`.
4. Pulsa **Commit changes…** y otra vez **Commit changes**. En uno o dos minutos está en la web.

## Para quien mantenga la web

- `scripts/calcada/build.py` + `cfg_*.py`: generan `docs/` desde el ZIP de Simply Static (direcciones relativas, sin rastreadores, formularios y widgets que necesitan servidor cambiados por WhatsApp/correo, redirecciones desde direcciones antiguas).
- `scripts/calcada/test.cjs` y `extra.txt`: comprobación con Playwright y archivos que Elementor carga a demanda.
- El resto de `scripts/` y `contenido/` es de la primera copia (reconstruida), ya sustituida.
- `docs/editor/index.html`: el editor visual (una sola página, no indexada). Publica con la API de GitHub usando el código de acceso que se guarda en el navegador de quien edita.
