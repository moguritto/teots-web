# Qué falta para publicar teots.org sin WordPress

Estado a 14/12/2026 (rama `mejoras/paginas`). Este archivo está fuera de `docs/`, así que no se publica.

La idea: cuando todo lo de la lista «Bloquea» esté resuelto, se puede apuntar el dominio a GitHub Pages y apagar WordPress. Los pasos del DNS los prepara otro hilo en `DESPLIEGUE.md`; aquí no se toca el DNS, IONOS ni GitHub.

## Ya está listo

- Portada y 22 páginas interiores con el diseño «alba» (ver `LEEME.md`): sin WordPress, sin rastreadores, con título, descripción, dirección canónica, Open Graph, datos estructurados (schema.org) y fotos WebP con carga diferida.
- Contacto clicable en todas las páginas: WhatsApp (`wa.me/34644632663`), teléfono (`tel:+34644632663`) y correo (`mailto:info@teots.org`).
- Enlaces internos e imágenes: comprobados con `python3 scripts/comprobar_enlaces.py docs/`: 0 rotos en las páginas publicadas.
- `CNAME` (teots.org), `robots.txt`, `sitemap.xml` y `404.html` existen en `docs/`.

## Bloquea (decides tú)

- [ ] **Teléfono incoherente.** Las fichas de películas y documentales que siguen copiadas de WordPress llevan en sus datos ocultos (JSON-LD) el teléfono **+34 666 60 62 60**, la dirección **Antonio Ríos 68, 15009 A Coruña** y un horario de lunes a viernes de 9 a 20 h. El resto de la web dice **644 63 26 63**, Rúa Anduriñas 17 (Lugo), C/ Pozo 7 (A Coruña) y de 8.00 a 21.00. No lo he cambiado: dime cuál es el bueno. Si pasas las fichas al diseño nuevo, el problema desaparece solo.
- [ ] **Fichas de películas y documentales (16).** Siguen siendo copia de WordPress e incrustan la película completa desde Drive o Mega. Decide si se quedan así, si pasan al diseño nuevo con el mismo enlace, o si se quedan solo con tráiler y dónde verla.
- [ ] **PR #1 y #2 de hoy.** Se hicieron sobre la versión de WordPress de páginas que ya se rehicieron (main va 4 commits por delante). Al fusionarlos chocarán con las páginas nuevas: conviene quedarse solo con lo que aún aplique (fichas, pruebas, `_OLD/`) o cerrarlos.

## Conviene antes de publicar

- [ ] Meditación: en esta rama pasa al diseño nuevo (ver abajo). **[REVISAR]** El texto anuncia sesiones de meditación y relajación con Casandra Couso, que no aparece en Sobre mí; también habla de sesiones grupales. ¿Sigue vigente?
- [ ] Siete páginas a las que no enlaza nadie (Crisálida rabia y patrones, Descarga psico-corporal, Expresión corporal, La importancia de los hábitos, Retiro de verano 2023 y Yoga): decidir si se rehacen, se redirigen o pasan a `_OLD/`.
- [ ] Eneagrama: el enlace del GPT del eneatipo 1 (pendiente desde el LEEME).

## Lo hace otro hilo (archivos nuevos)

Redirecciones de las direcciones antiguas de WordPress, revisión de sitemap/robots/404/favicon, aviso legal, privacidad y cookies, configuración de Pages y `DESPLIEGUE.md`.
