/* Teots · alba.js · cabecera y menú (para todas las páginas con alba.css) */
(function () {
  'use strict';
  var d = document, cab = d.querySelector('.cabecera');

  // La cabecera es transparente sobre la portada de noche y se vuelve sólida al bajar.
  if (cab && !cab.classList.contains('solida') && 'IntersectionObserver' in window) {
    var marca = d.createElement('div');
    marca.style.cssText = 'position:absolute;top:0;left:0;width:1px;height:120px;pointer-events:none';
    d.body.insertBefore(marca, d.body.firstChild);
    new IntersectionObserver(function (e) {
      cab.classList.toggle('solida', !e[0].isIntersecting);
    }).observe(marca);
  }

  // Menú a pantalla completa en móvil. Sin JavaScript, el botón lleva al mapa del pie.
  var menu = d.getElementById('menu'), abre = d.querySelector('[data-abre-menu]');
  if (menu && abre && typeof menu.showModal === 'function') {
    abre.addEventListener('click', function (e) { e.preventDefault(); menu.showModal(); });
    menu.addEventListener('click', function (e) {
      if (e.target.closest('a,[data-cierra-menu]')) menu.close();
    });
  }
})();

/* Vídeos: al pulsar una carátula (a[data-video]) se cambia por el reproductor
   de YouTube sin cookies. Sin JavaScript, el enlace abre el vídeo en YouTube. */
(function () {
  'use strict';
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-video]');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
    var caja = a.querySelector('.cuadro');
    if (!caja) return;
    e.preventDefault();
    var nombre = a.querySelector('.nombre');
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(a.getAttribute('data-video')) + '?autoplay=1&rel=0';
    f.title = nombre ? nombre.textContent.trim() : 'Vídeo';
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
    caja.textContent = '';
    caja.appendChild(f);
    caja.classList.add('suena');
    a.removeAttribute('href');
    a.removeAttribute('data-video');
  });
})();

/* Megamenú. Todo el menú sale de UNA lista, MENU: para cambiar un texto o un
   enlace se cambia aquí y vale para todas las páginas. En ordenador, cada
   entrada de la cabecera abre su hoja; en móvil, el menú a pantalla completa
   enseña las mismas secciones. Sin JavaScript queda el menú sencillo. */
(function () {
  'use strict';
  var d = document, cab = d.querySelector('.cabecera'), nav = cab && cab.querySelector('.nav');
  var guion = d.currentScript, RAIZ;
  try { RAIZ = new URL('.', guion && guion.src ? guion.src : location.href).href; } catch (e) { return; }
  /* Solo si la hoja de estilos ya trae el megamenú (si el navegador guarda una alba.css anterior, queda el menú sencillo). */
  if (!getComputedStyle(d.documentElement).getPropertyValue('--sale').trim()) return;
  var WA = 'https://wa.me/34644632663';

  /* filas: [nombre, dirección, descripción]. Las direcciones internas van sin barra inicial. */
  var MENU = [
    { id: 'psicologia', nombre: 'Psicología', href: 'psicologia/',
      frase: 'Acompañar a las personas en su camino hacia el autoconocimiento y desarrollo personal y espiritual.',
      ir: 'Ver Psicología',
      filas: [
        ['El acompañamiento', 'psicologia/#psicologia', 'Consultas en castellano, gallego e inglés.'],
        ['Proceso en dos partes', 'psicologia/#proceso', 'Sesiones individuales y Proceso Crisálida.'],
        ['En qué puedo ayudarte', 'psicologia/#en-que-puedo-ayudarte', 'Crisis vital, duelo, decisiones, seguir creciendo.'],
        ['Opiniones', 'psicologia/#opiniones', 'En Mundo Psicólogos, Doctoralia y Google.']
      ],
      lado: { foto: 'img/menu/manuel-lameiro.webp', w: 480, h: 600, forma: 'retrato', titulo: 'Manuel Lameiro', pie: 'Sobre mí', href: 'sobre-mi/' },
      movil: [['Sobre mí', 'sobre-mi/']] },
    { id: 'crisalida', nombre: 'Proceso Crisálida', href: 'proceso-crisalida/',
      frase: 'Limpieza de la herida familiar. Es clave en el proceso personal.',
      ir: 'Ver Proceso Crisálida',
      filas: [
        ['Limpieza de la herida familiar', 'proceso-crisalida/#herida-familiar', 'Un camino para comprender y transformar tu herida familiar.'],
        ['Información', 'proceso-crisalida/#informacion', 'En mayo y en octubre, cada año.'],
        ['Escríbenos por WhatsApp', WA, '644 63 26 63', 'solo-hoja']
      ],
      lado: { foto: 'img/menu/casa-da-terra.webp', w: 489, h: 367, forma: 'apaisada', titulo: 'Casa da Terra', pie: 'Antas de Ulla (Lugo)', href: 'proceso-crisalida/#informacion' } },
    { id: 'espacio', nombre: 'Espacio Teots', href: 'https://espacioteots.org/',
      frase: 'Espacios disponibles en alquiler, para terapia, talleres y sesiones.',
      apunte: 'En Lugo, cinco salas disponibles para alquiler. En A Coruña, por el momento, una.',
      ir: 'Ir a espacioteots.org', fuera: true,
      fotos: [
        ['img/menu/sala-amanecer.webp', 'Sala Amanecer', 'Sofá de lino bajo tres lienzos con un sol naciente'],
        ['img/menu/sala-nido.webp', 'Sala Nido', 'Suelo de madera, alfombra de yute redonda y luces cálidas'],
        ['img/menu/sala-eter.webp', 'Sala Éter', 'Butaca de madera clara, estantería y un mapamundi'],
        ['img/menu/sala-esencia.webp', 'Sala Esencia', 'Sofá blanco con cojines mostaza y un cuadro de Buda']
      ] },
    { id: 'biblioteca', nombre: 'Biblioteca', href: 'biblioteca/',
      frase: 'Libros, vídeos, meditaciones y música para acompañar un proceso.',
      ir: 'Entrar en la biblioteca',
      filas: [
        ['Libros', 'biblioteca/#catalogo', '170 lecturas elegidas, ordenadas por temas.'],
        ['Ver y escuchar', 'biblioteca/ver-y-escuchar/', 'Vídeos, charlas, meditaciones y música.'],
        ['Películas', 'recursos/peliculas/', 'Soul, El guerrero pacífico, La cabaña y otras.'],
        ['Documentales', 'recursos/documentales/', 'La sabiduría del trauma, Niño divino, Crazywise y otros.']
      ],
      lado: { figura: true, titulo: 'Eneagrama', pie: 'Los nueve eneatipos, con test, libros y vídeos.', href: 'eneagrama/' },
      movil: [['Eneagrama', 'eneagrama/'], ['Apoyos y servicios', 'biblioteca/apoyos/']] },
    { id: 'contacto', nombre: 'Contacto', href: 'contacto/',
      frase: 'En A Coruña, en Lugo y online.',
      botones: true,
      filas: [
        ['Horarios y precios', 'contacto/#horarios-y-precios', 'De lunes a viernes, de 8.00 a 21.00.'],
        ['Lugo', 'contacto/#lugo', 'Rúa Anduriñas, 17, entresuelo.'],
        ['A Coruña', 'contacto/#a-coruna', 'C/ Pozo 7.'],
        ['Online', 'contacto/#online', 'Donde sea que estemos.']
      ],
      lado: { datos: [['WhatsApp y teléfono', '644 63 26 63', 'tel:+34644632663'], ['Correo', 'info@teots.org', 'mailto:info@teots.org']] } }
  ];

  var FLECHA = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 10h12.5M11 5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var FUERA = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 14 14.5 5.5M7.5 5.5h7v7" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var PICO = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.2 4.3 6 8.1l3.8-3.8" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';

  function url(p) { return /^(https?:|mailto:|tel:)/.test(p) ? p : new URL(p, RAIZ).href; }
  function h(tag, attrs, hijos) {
    var e = d.createElement(tag), k;
    for (k in attrs) {
      if (attrs[k] == null) continue;
      if (k === 'text') e.textContent = attrs[k];
      else if (k === 'html') e.insertAdjacentHTML('beforeend', attrs[k]);
      else e.setAttribute(k, attrs[k]);
    }
    (hijos || []).forEach(function (c) { if (c) e.appendChild(c); });
    return e;
  }
  /* 'page' si es justo esta página; 'true' si es su sección. */
  function actual(dir) {
    if (/^(mailto:|tel:)/.test(dir)) return null;
    var u = new URL(url(dir)), aqui = location.pathname.replace(/index\.html$/, '');
    if (u.origin !== location.origin || u.hash) return null;
    if (u.pathname === aqui) return 'page';
    if (u.pathname !== new URL(RAIZ).pathname && aqui.indexOf(u.pathname) === 0) return 'true';
    return null;
  }
  function foto(src, w, alto, alt, clase) {
    return h('span', { 'class': 'p-foto' + (clase ? ' ' + clase : '') }, [h('img', { 'data-src': url(src), width: w, height: alto, alt: alt || '' })]);
  }
  function pie(titulo, texto, tag, attrs) {
    var p = h(tag || 'span', attrs || {}, [h('strong', { text: titulo })]);
    p.className = 'p-pie';
    if (texto) p.appendChild(d.createTextNode(texto));
    return p;
  }
  /* La figura del eneagrama: cada número lleva a su eneatipo. */
  function eneagrama() {
    var P = [], n, a, s, pts = function (l) { return l.map(function (i) { return P[i][0] + ',' + P[i][1]; }).join(' '); };
    for (n = 1; n <= 9; n++) {
      a = (n * 40 - 90) * Math.PI / 180;
      P[n] = [Math.round(Math.cos(a) * 1e4) / 100, Math.round(Math.sin(a) * 1e4) / 100, Math.round(Math.cos(a) * 12400) / 100, Math.round(Math.sin(a) * 12400) / 100];
    }
    s = '<svg class="enea" viewBox="-142 -142 284 284" role="group" aria-label="Los nueve eneatipos"><circle class="aro" r="100"/>' +
      '<polygon class="tri" points="' + pts([9, 3, 6]) + '"/><polygon class="hex" points="' + pts([1, 4, 2, 8, 5, 7]) + '"/>';
    var este = (/\/eneatipo-(\d)\//.exec(location.pathname) || [])[1];
    for (n = 1; n <= 9; n++) {
      s += '<a href="' + url('eneagrama/eneatipo-' + n + '/') + '" aria-label="Eneatipo ' + n + '"' + (String(n) === este ? ' class="activo" aria-current="page"' : '') + '><circle class="zona" cx="' + P[n][2] + '" cy="' + P[n][3] + '" r="16"/>' +
        '<circle class="punto" cx="' + P[n][0] + '" cy="' + P[n][1] + '" r="2.6"/><text x="' + P[n][2] + '" y="' + P[n][3] + '">' + n + '</text></a>';
    }
    return s + '</svg>';
  }

  function hoja(m) {
    var frase = h('div', { 'class': 'p-frase' }, [h('p', { 'class': 'frase', text: m.frase })]), cols = [frase], lado = m.lado, c;
    if (m.apunte) frase.appendChild(h('p', { 'class': 'apunte', text: m.apunte }));
    if (m.botones) {
      frase.appendChild(h('p', { 'class': 'p-acciones' }, [
        h('a', { 'class': 'boton luz', href: WA, text: 'Escríbenos por WhatsApp' }),
        h('a', { 'class': 'ir', href: 'mailto:info@teots.org', text: 'Escríbenos por correo' })]));
    } else {
      c = h('a', { 'class': 'ir', href: url(m.href), text: m.ir });
      if (m.fuera) c.insertAdjacentHTML('beforeend', FUERA);
      frase.appendChild(c);
    }
    if (m.filas) {
      cols.push(h('ul', { 'class': 'p-filas' }, m.filas.map(function (f) {
        return h('li', {}, [h('a', { href: url(f[1]), 'aria-current': actual(f[1]) }, [
          h('span', {}, [h('span', { 'class': 'n', text: f[0] }), h('span', { 'class': 'd', text: f[2] })]),
          h('span', { html: /^https?:/.test(f[1]) ? FUERA : FLECHA })])]);
      })));
    }
    if (m.fotos) {
      cols.push(h('ul', { 'class': 'p-fotos' }, m.fotos.map(function (f) {
        return h('li', {}, [foto(f[0], 440, 550, f[1] + ': ' + f[2].charAt(0).toLowerCase() + f[2].slice(1)), h('span', { 'class': 'p-pie', text: f[1] })]);
      })));
    }
    if (lado && lado.foto) {
      cols.push(h('div', { 'class': 'p-lado' }, [h('a', { href: url(lado.href) }, [foto(lado.foto, lado.w, lado.h, '', lado.forma), pie(lado.titulo, lado.pie)])]));
    } else if (lado && lado.figura) {
      cols.push(h('div', { 'class': 'p-lado', html: eneagrama() }, [pie(lado.titulo, lado.pie, 'a', { href: url(lado.href) })]));
    } else if (lado && lado.datos) {
      cols.push(h('div', { 'class': 'p-lado' }, [h('ul', { 'class': 'p-datos' }, lado.datos.map(function (x) {
        return h('li', {}, [h('span', { text: x[0] }), h('a', { href: x[2], text: x[1] })]);
      }))]));
    }
    /* La flecha de cada fila va en su propia celda: se quita el span que la envuelve. */
    var p = h('div', { 'class': 'panel', id: 'hoja-' + m.id }, [h('div', { 'class': 'ancho' }, cols)]);
    [].forEach.call(p.querySelectorAll('.p-filas a > span:last-child'), function (sp) { sp.parentNode.replaceChild(sp.firstChild, sp); });
    return p;
  }

  /* ---------- ordenador: una hoja por entrada de la cabecera ---------- */
  if (nav && nav.children[0]) {
    var fondo = h('div', { 'class': 'm-hoja', 'aria-hidden': 'true' }), velo = h('div', { 'class': 'm-velo' });
    var abierto = null, tA = 0, tC = 0, cargadas = false, hechas = 0, mudo = null;

    var carga = function () {
      if (cargadas) return;
      cargadas = true;
      [].forEach.call(nav.querySelectorAll('img[data-src]'), function (i) { i.src = i.getAttribute('data-src'); i.removeAttribute('data-src'); });
    };
    var mide = function () { if (abierto) fondo.style.height = abierto.querySelector('.panel').offsetHeight + 'px'; };
    var estado = function (li, si) {
      li.classList.toggle('abre', si);
      li.querySelector('.abre-panel').setAttribute('aria-expanded', si ? 'true' : 'false');
    };
    var abre = function (li) {
      clearTimeout(tA); clearTimeout(tC);
      if (abierto === li) return;
      carga();
      if (abierto) estado(abierto, false);
      abierto = li; estado(li, true); mide();
      cab.classList.add('abierta'); velo.classList.add('ve');
    };
    var cierra = function () {
      clearTimeout(tA); clearTimeout(tC);
      if (!abierto) return;
      estado(abierto, false); abierto = null;
      cab.classList.remove('abierta'); velo.classList.remove('ve');
    };

    [].forEach.call(nav.children[0].children, function (li) {
      var a = li.querySelector('a'), m = null, viejo = li.querySelector('ul'), b, tipo = '';
      if (!a) return;
      MENU.forEach(function (x) { if (url(x.href) === a.href) m = x; });
      if (!m) return;
      if (viejo) li.removeChild(viejo);
      li.classList.remove('sub'); li.classList.add('con-panel');
      b = h('button', { 'class': 'abre-panel', type: 'button', 'aria-expanded': 'false', 'aria-controls': 'hoja-' + m.id,
        'aria-label': 'Secciones de ' + (a.textContent.replace(/\s+/g, ' ').trim() || m.nombre), html: PICO });
      li.appendChild(b); li.appendChild(hoja(m)); hechas++;
      /* Con ratón se abre al pasar (con una pausa corta, para no saltar de hoja al cruzar la barra). */
      li.addEventListener('pointerenter', function (e) {
        if (e.pointerType !== 'mouse' || li === mudo) return;
        carga(); clearTimeout(tC); clearTimeout(tA);
        tA = setTimeout(function () { abre(li); }, abierto ? 120 : 60);
      });
      li.addEventListener('pointerleave', function (e) {
        if (e.pointerType !== 'mouse') return;
        if (li === mudo) mudo = null;
        clearTimeout(tA); tC = setTimeout(cierra, 260);
      });
      /* El botón sirve al teclado y al dedo: abre y cierra. Con ratón solo abre (ya está encima). */
      b.addEventListener('pointerdown', function (e) { tipo = e.pointerType; });
      b.addEventListener('keydown', function () { tipo = 'tecla'; });
      b.addEventListener('click', function () { if (abierto === li && tipo !== 'mouse') cierra(); else abre(li); });
    });

    if (hechas) {
      nav.classList.add('mega');
      cab.appendChild(fondo); d.body.appendChild(velo);
      nav.addEventListener('pointerover', carga, { once: true });
      /* Si la página se abre con el puntero ya sobre una entrada (se acaba de pulsar), esa no salta sola. */
      d.addEventListener('pointerover', function (e) { mudo = e.target.closest ? e.target.closest('.con-panel') : null; }, { once: true });
      nav.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('.panel a')) cierra(); });
      velo.addEventListener('click', cierra);
      d.addEventListener('pointerdown', function (e) { if (abierto && !cab.contains(e.target)) cierra(); });
      d.addEventListener('focusin', function (e) { if (abierto && !abierto.contains(e.target)) cierra(); });
      d.addEventListener('keydown', function (e) {
        if (e.key !== 'Escape' || !abierto) return;
        var b = abierto.querySelector('.abre-panel'), dentro = abierto.contains(d.activeElement);
        cierra(); if (dentro) b.focus();
      });
      window.addEventListener('resize', function () { if (abierto && getComputedStyle(nav).display === 'none') cierra(); else mide(); });
      window.addEventListener('pageshow', function (e) { if (e.persisted) cierra(); });
    }
  }

  /* ---------- móvil: el menú a pantalla completa, con las mismas secciones ---------- */
  var lista = d.querySelector('#menu .principal');
  if (lista) {
    [].forEach.call(lista.children, function (li) {
      var a = li.querySelector('a'), m = null, viejo = li.querySelector('ul'), sub, c;
      if (!a) return;
      MENU.forEach(function (x) { if (url(x.href) === a.href) m = x; });
      if (!m) return;
      if (!a.hasAttribute('aria-current')) {
        c = actual(m.href) || (m.id === 'biblioteca' && /\/(eneagrama|recursos)\//.test(location.pathname) ? 'true' : null);
        if (c) a.setAttribute('aria-current', c);
      }
      sub = (m.filas || []).filter(function (f) { return f[3] !== 'solo-hoja'; }).concat(m.movil || []);
      if (viejo) li.removeChild(viejo);
      if (sub.length) li.appendChild(h('ul', { 'class': 'secundario' }, sub.map(function (f) { return h('li', {}, [h('a', { href: url(f[1]), text: f[0] })]); })));
      else if (m.frase) li.appendChild(h('p', { 'class': 'apunte', text: m.frase }));
    });
  }
})();
