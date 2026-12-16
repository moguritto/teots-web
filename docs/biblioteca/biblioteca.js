/* Biblioteca de teots.org: buscador, filtros y orden del catálogo.
   Sirve para los libros y para «Ver y escuchar». Lee lo que hay en la página:
   - cada <li> de #b-lista lleva sus valores en data-<filtro> (varios, separados por |),
     data-ot / data-oa (título y autor para ordenar), data-n (número para ordenar) y
     data-q (texto de más para el buscador);
   - cada casilla de #b-filtros dice su filtro en data-f y, si quiere, una nota en data-nota.
   Sin JavaScript se ve la lista entera. */
(function () {
  'use strict';
  var lista = document.getElementById('b-lista');
  if (!lista) return;
  function el(id) { return document.getElementById(id); }
  var arbol = el('b-filtros'), abre = el('b-abre'), q = el('b-q'), orden = el('b-orden'), nres = el('b-n'),
      mas = el('b-mas'), chips = el('b-chips'), vacio = el('b-vacio'), quitar = el('b-quitar'), nota = el('b-nota'),
      copiar = el('b-copiar'), copiado = el('b-copiado'), cat = el('catalogo');
  var NOMBRE = (lista.dataset.nombre || 'libro|libros').split('|');
  var PAG = +lista.dataset.pag || 24, lim = PAG;
  var reduce = window.matchMedia('(prefers-reduced-motion:reduce)').matches;
  var CRUZ = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1 1l8 8M9 1l-8 8" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>';

  function norm(s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }

  var cajas = [].slice.call(arbol.querySelectorAll('input[data-f]'));
  var FAC = [];
  cajas.forEach(function (c) { if (FAC.indexOf(c.dataset.f) < 0) FAC.push(c.dataset.f); });
  var sel = {};
  FAC.forEach(function (f) { sel[f] = []; });

  var fichas = [].slice.call(lista.children).map(function (li, i) {
    var d = li.dataset, o = { li: li, i: i, ot: d.ot || '', oa: d.oa || '', n: +d.n || 0, txt: norm(li.textContent + ' ' + (d.q || '')) };
    FAC.forEach(function (f) { o[f] = (d[f] || '').split('|').filter(Boolean); });
    return o;
  });
  var palabras = [];

  function pasa(b, salvo) {
    for (var f in sel) {
      if (f === salvo || !sel[f].length) continue;
      if (!b[f].some(function (x) { return sel[f].indexOf(x) >= 0; })) return false;
    }
    for (var k = 0; k < palabras.length; k++) if (b.txt.indexOf(palabras[k]) < 0) return false;
    return true;
  }
  function etiqueta(c) { return c.parentNode.querySelector('.f-et').textContent; }
  function cuantos(n) { return n + ' ' + NOMBRE[n === 1 ? 0 : 1]; }

  function direccion() {
    var u = new URL(location.href);
    u.search = ''; u.hash = '';
    if (q.value.trim()) u.searchParams.set('q', q.value.trim());
    FAC.forEach(function (f) { sel[f].forEach(function (v) { u.searchParams.append(f, v); }); });
    if (orden.value !== orden.options[0].value) u.searchParams.set('orden', orden.value);
    return u;
  }

  function pinta() {
    palabras = norm(q.value).split(/\s+/).filter(Boolean);
    var res = fichas.filter(function (b) { return pasa(b, null); });
    var o = orden.value;
    res.sort(function (a, b) {
      if (o === 'az') return a.ot.localeCompare(b.ot, 'es') || a.i - b.i;
      if (o === 'autor') return a.oa.localeCompare(b.oa, 'es') || a.ot.localeCompare(b.ot, 'es');
      if (o === 'menos') return (!a.n) - (!b.n) || a.n - b.n || a.i - b.i;
      if (o === 'mas') return (!a.n) - (!b.n) || b.n - a.n || a.i - b.i;
      return a.i - b.i;
    });
    var dentro = new Set(res);
    res.forEach(function (b, k) { b.li.hidden = k >= lim; lista.appendChild(b.li); });
    fichas.forEach(function (b) { if (!dentro.has(b)) { b.li.hidden = true; lista.appendChild(b.li); } });

    /* recuentos de cada casilla, contando con los demás filtros */
    var base = {};
    FAC.forEach(function (f) { base[f] = fichas.filter(function (b) { return pasa(b, f); }); });
    cajas.forEach(function (c) {
      var f = c.dataset.f, v = c.value, n = 0;
      base[f].forEach(function (b) { if (b[f].indexOf(v) >= 0) n++; });
      c.parentNode.querySelector('.f-n').textContent = n;
      c.closest('li').classList.toggle('cero', n === 0 && !c.checked);
    });
    [].forEach.call(arbol.querySelectorAll('.f-grupo'), function (g) {
      var cs = [].slice.call(g.querySelectorAll('input[data-f]')), f = cs[0].dataset.f;
      var vals = cs.map(function (c) { return c.value; });
      g.querySelector('.f-gn').textContent = base[f].filter(function (b) { return b[f].some(function (x) { return vals.indexOf(x) >= 0; }); }).length;
    });
    [].forEach.call(arbol.querySelectorAll('.f-sec'), function (s) {
      var n = s.querySelectorAll('input:checked').length, bd = s.querySelector('.f-badge');
      bd.hidden = !n; bd.textContent = n;
    });

    var total = res.length;
    nres.textContent = total === fichas.length ? cuantos(total) : total + ' de ' + cuantos(fichas.length);
    vacio.hidden = total > 0;
    mas.hidden = total <= lim;
    if (!mas.hidden) mas.querySelector('button').textContent = 'Ver ' + Math.min(PAG, total - lim) + ' más';

    chips.textContent = '';
    var marcadas = cajas.filter(function (c) { return c.checked; });
    marcadas.forEach(function (c) {
      var bt = document.createElement('button');
      bt.type = 'button'; bt.innerHTML = CRUZ; bt.insertBefore(document.createTextNode(etiqueta(c)), bt.firstChild);
      bt.setAttribute('aria-label', 'Quitar el filtro ' + etiqueta(c));
      bt.addEventListener('click', function () { c.checked = false; cambia(c); });
      chips.appendChild(bt);
    });
    if (palabras.length) {
      var bq = document.createElement('button');
      bq.type = 'button'; bq.innerHTML = CRUZ; bq.insertBefore(document.createTextNode('«' + q.value.trim() + '»'), bq.firstChild);
      bq.setAttribute('aria-label', 'Quitar la búsqueda');
      bq.addEventListener('click', function () { q.value = ''; lim = PAG; pinta(); });
      chips.appendChild(bq);
    }
    quitar.hidden = !chips.childNodes.length;

    /* la nota del tema o de la mirada, cuando solo hay una marcada */
    var conNota = marcadas.filter(function (c) { return c.dataset.nota; });
    nota.hidden = conNota.length !== 1;
    if (conNota.length === 1) {
      nota.textContent = '';
      var st = document.createElement('strong');
      st.textContent = etiqueta(conNota[0]) + '. ';
      nota.appendChild(st);
      nota.appendChild(document.createTextNode(conNota[0].dataset.nota));
    }
    if (copiado) copiado.textContent = '';
    try { history.replaceState(null, '', direccion().pathname + direccion().search + location.hash); } catch (e) {}
  }

  function cambia(c) {
    var a = sel[c.dataset.f], k = a.indexOf(c.value);
    if (c.checked && k < 0) a.push(c.value);
    if (!c.checked && k >= 0) a.splice(k, 1);
    lim = PAG; pinta();
  }
  function limpia() {
    cajas.forEach(function (c) { c.checked = false; });
    for (var f in sel) sel[f] = [];
    q.value = ''; lim = PAG;
  }
  function ir(suave) { cat.scrollIntoView({ behavior: suave && !reduce ? 'smooth' : 'auto', block: 'start' }); }

  cajas.forEach(function (c) { c.checked = false; c.addEventListener('change', function () { cambia(c); }); });
  var t;
  q.addEventListener('input', function () { clearTimeout(t); t = setTimeout(function () { lim = PAG; pinta(); }, 120); });
  orden.addEventListener('change', function () { lim = PAG; pinta(); });
  mas.querySelector('button').addEventListener('click', function () {
    var primero = lim; lim += PAG; pinta();
    var b = lista.children[primero], a = b && b.querySelector('a');
    if (a) a.focus({ preventScroll: true });
  });
  quitar.addEventListener('click', function () { limpia(); pinta(); });
  abre.addEventListener('click', function () {
    var abierto = arbol.classList.toggle('abierto');
    abre.setAttribute('aria-expanded', String(abierto));
    abre.textContent = abierto ? 'Ocultar filtros' : 'Mostrar filtros';
  });
  copiar.addEventListener('click', function () {
    var enlace = direccion().href;
    function listo() { copiado.textContent = 'Enlace copiado.'; }
    function aMano() { copiado.textContent = 'Copia este enlace: ' + enlace; }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(enlace).then(listo, aMano); else aMano();
  });

  /* el buscador de la apertura y las entradas por tema mueven los filtros sin recargar */
  var form = el('bh-form'), hq = el('bh-q');
  if (form && hq) form.addEventListener('submit', function (e) {
    e.preventDefault(); limpia(); q.value = hq.value.trim(); pinta();
    ir(true); setTimeout(function () { q.focus({ preventScroll: true }); }, 400);
  });
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-f],a[data-orden]');
    if (!a) return;
    if (a.dataset.orden) { e.preventDefault(); limpia(); orden.value = a.dataset.orden; pinta(); ir(true); return; }
    var c = cajas.filter(function (x) { return x.dataset.f === a.dataset.f && x.value === a.dataset.v; })[0];
    if (!c) return;
    e.preventDefault(); limpia(); c.checked = true; sel[c.dataset.f].push(c.value);
    var g = c.closest('.f-grupo'); if (g) g.open = true;
    var s = c.closest('.f-sec'); if (s) s.open = true;
    pinta(); ir(true);
  });

  /* lo que venga en la dirección */
  var ps = new URLSearchParams(location.search), hay = false;
  FAC.forEach(function (f) {
    ps.getAll(f).forEach(function (v) {
      cajas.forEach(function (c) { if (c.dataset.f === f && c.value === v && !c.checked) { c.checked = true; sel[f].push(v); hay = true; } });
    });
  });
  if (ps.get('q')) { q.value = ps.get('q'); hay = true; }
  if ([].some.call(orden.options, function (x) { return x.value === ps.get('orden'); })) { orden.value = ps.get('orden'); hay = true; }
  cajas.forEach(function (c) {
    if (!c.checked) return;
    var g = c.closest('.f-grupo'); if (g) g.open = true;
    var s = c.closest('.f-sec'); if (s) s.open = true;
  });
  pinta();
  if (hay && !location.hash) ir(false);
})();
