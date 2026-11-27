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
