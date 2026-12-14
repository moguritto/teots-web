// Prueba en navegador (Chromium con Playwright) de las páginas principales.
// Uso:  node pruebas/navegador.cjs [carpeta-para-capturas]
// Sirve docs/ en http://127.0.0.1:8098/ y abre cada página a 360 px (móvil), 768 px (tableta) y 1280 px (ordenador).
// Falla si alguna página da error de JavaScript, pide un archivo interno que no existe
// o se sale por los lados (aparece barra de desplazamiento horizontal).
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');

const RAIZ = path.join(__dirname, '..', 'docs');
const PUERTO = 8098;
const PAGINAS = ['', 'sobre-mi/', 'psicologia/', 'proceso-crisalida/', 'eneagrama/', 'eneagrama/eneatipo-4/',
  'recursos/', 'recursos/libros/', 'recursos/peliculas/', 'recursos/documentales/', 'recursos/videos/',
  'meditacion/', 'yoga/', 'contacto/', 'aviso-legal/', 'politica-de-privacidad/', '404.html'];
const TIPOS = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'application/javascript', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2',
  '.woff': 'font/woff', '.ttf': 'font/ttf', '.mp4': 'video/mp4', '.gif': 'image/gif', '.json': 'application/json' };

// Fallos que no son de la web: el complemento de YouTube de /recursos/videos/ busca una imagen de
// repuesto cuando no puede cargar las miniaturas de i.ytimg.com (pasa si el equipo no tiene salida a YouTube).
const IGNORAR = [/recursos\/videos\/.*(undefinedmedia|reading 'replace')/];

const servidor = http.createServer((q, r) => {
  let p = path.join(RAIZ, decodeURIComponent(q.url.split('?')[0]));
  if (!p.startsWith(RAIZ)) { r.writeHead(403); return r.end(); }
  if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html');
  if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': TIPOS[path.extname(p).toLowerCase()] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(r);
}).listen(PUERTO, '127.0.0.1');

(async () => {
  const capturas = process.argv[2];
  if (capturas) fs.mkdirSync(capturas, { recursive: true });
  const navegador = await chromium.launch();
  const fallos = [];
  for (const [ancho, alto, tipo] of [[1280, 800, 'ordenador'], [768, 1024, 'tableta'], [360, 740, 'movil']]) {
    const ctx = await navegador.newContext({ viewport: { width: ancho, height: alto }, isMobile: tipo !== 'ordenador', hasTouch: tipo !== 'ordenador' });
    for (const pg of PAGINAS) {
      const p = await ctx.newPage();
      const base = `http://127.0.0.1:${PUERTO}/`;
      p.on('response', r => { if (r.status() >= 400 && r.url().startsWith(base) && !r.url().endsWith('favicon.ico')) fallos.push(`${tipo} /${pg}: ${r.status()} ${r.url().slice(base.length)}`); });
      p.on('pageerror', e => fallos.push(`${tipo} /${pg}: error JS: ${String(e).slice(0, 150)}`));
      await p.goto(base + pg, { waitUntil: 'load', timeout: 60000 }).catch(e => fallos.push(`${tipo} /${pg}: no carga (${e.message.slice(0, 80)})`));
      await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } window.scrollTo(0, 0); }).catch(() => {});
      await p.waitForTimeout(500);
      const ancho_doc = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth).catch(() => 0);
      if (ancho_doc > 1) fallos.push(`${tipo} /${pg}: la página se sale ${ancho_doc} px por la derecha`);
      if (capturas) await p.screenshot({ path: path.join(capturas, `${tipo}_${(pg || 'portada').replace(/[\/.]/g, '_')}.png`), fullPage: true });
      await p.close();
    }
    await ctx.close();
  }
  await navegador.close(); servidor.close();
  const unicos = [...new Set(fallos)].filter(f => !IGNORAR.some(re => re.test(f)));
  unicos.forEach(f => console.log('ERROR ', f));
  console.log(`\n${PAGINAS.length} páginas × 3 tamaños · ${unicos.length} errores`);
  process.exit(unicos.length ? 1 : 0);
})();
