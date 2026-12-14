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
