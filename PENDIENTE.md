# PENDIENTE · rama mejoras/archivos-nuevos (PR 3)

Hilo «archivos nuevos» de teots-web, 14/12/2026. Se cortó por un error a las 20:41 (hora de Madrid) y se cerró después sin más trabajo.

## Hecho
- Iconos: `docs/favicon.ico`, `docs/apple-touch-icon.png`, `docs/img/icono-192.png`, `docs/img/icono-512.png` y `docs/site.webmanifest`. El de 512 sale de un original de 300 px (algo blando).
- Redirecciones 301 para Cloudflare Pages: `docs/_redirects`, generado por `scripts/despliegue/redirecciones.py` (lee las páginas de redirección de `docs/` y comprueba que cada destino existe). `docs/sitemap_index.xml` para Search Console.
- Borrador de política de cookies en `docs/inicio-3/politica-de-cookies/` (y redirección desde `/politica-de-cookies/`), con huecos [REVISAR].

## Falta (por este orden)
1. Que Mannu revise la política de cookies; luego el hilo de páginas la enlaza en el pie y la añade a `sitemap.xml`.
2. Ya existían en `main`: aviso legal, privacidad, 404, `sitemap.xml`, `robots.txt`, `CNAME` y `.nojekyll`. Las páginas siguen enlazando el favicon antiguo de `wp-content`: cambiarlo es tarea del hilo de páginas.
3. `docs/_headers` para Cloudflare Pages (seguridad y caché) y `DESPLIEGUE.md` (GitHub Pages hoy; pasos para Cloudflare Pages y el DNS de IONOS, sin tocarlo).
4. Una guía corta de editar y publicar (el LEEME ya lo explica; la PR 1 lo pasa a README.md, así que conviene esperar a que se fusione).
5. Para decidir: la privacidad habla de «mapas de Google», que ya no están en Contacto; 24 páginas de WordPress cargan Google Fonts (la PR 2 propone tipografías propias).
