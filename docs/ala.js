/* Teots · ala.js · el ala de libélula a contraluz de la portada.
   Dibuja dos alas (anterior y posterior) con su nervadura real: celdas en escalera
   junto al borde de ataque, polígonos hacia el borde de fuga, nodus y pterostigma.
   La luz entra por las celdas y sigue al cursor. Sin movimiento si el sistema lo pide. */
(function () {
  'use strict';
  var host = document.querySelector('.portada');
  var cv = host && host.querySelector('canvas');
  if (!cv || !cv.getContext) return;

  var ctx = cv.getContext('2d');
  var base = document.createElement('canvas'), bctx = base.getContext('2d');
  var calm = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var W = 0, H = 0, dpr = 1, wings = [], L = null, aim = null, raf = 0, onScreen = true, born = 0;
  var PAL = [[242, 180, 80], [238, 146, 128], [178, 150, 232], [140, 208, 202]];
  // En móviles y tabletas la luz deriva despacio: basta con ~30 fotogramas por segundo y se ahorra batería.
  var tactil = !!(window.matchMedia && window.matchMedia('(pointer: coarse)').matches), ultimo = 0;

  function rng(s) {
    return function () {
      s |= 0; s = s + 0x6D2B79F5 | 0;
      var t = Math.imul(s ^ s >>> 15, 1 | s);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  // superelipse: 0 en los extremos, 1 en la zona ancha; p desplaza la zona ancha hacia la base
  function se(u, n, p) {
    var s = Math.pow(u, p);
    return Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * s - 1), n)), 1 / n);
  }
  function path(g, poly) {
    g.beginPath();
    g.moveTo(poly[0][0], poly[0][1]);
    for (var i = 1; i < poly.length; i++) g.lineTo(poly[i][0], poly[i][1]);
    g.closePath();
  }

  function Wing(o) {
    var a = o.deg * Math.PI / 180;
    this.o = o; this.len = o.len; this.c = Math.cos(a); this.s = Math.sin(a); this.wpx = o.wid * o.len;
  }
  Wing.prototype.top = function (u) { return -0.10 * this.wpx * se(u, 5, 1); };
  Wing.prototype.bot = function (u) { return 0.90 * this.wpx * se(u, 2.3, this.o.skew); };
  Wing.prototype.at = function (u, v) {
    var x = u * this.len, t = this.top(u), y = t + v * (this.bot(u) - t);
    return [this.o.ox + x * this.c + y * this.s, this.o.oy + x * this.s - y * this.c];
  };
  Wing.prototype.outline = function (g) {
    var i, p, N = 80;
    g.beginPath();
    for (i = 0; i <= N; i++) { p = this.at(i / N, 0); if (i) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); }
    for (i = N; i >= 0; i--) { p = this.at(i / N, 1); g.lineTo(p[0], p[1]); }
    g.closePath();
  };
  Wing.prototype.vein = function (g, v, u0, u1) {
    var i, p, N = 60;
    g.beginPath();
    for (i = 0; i <= N; i++) { p = this.at(u0 + (u1 - u0) * i / N, v); if (i) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); }
    g.stroke();
  };
  Wing.prototype.seed = function () {
    var r = rng(this.o.seed), rows = [0, 0.05, 0.10], pts = [], j, k, u, v0, v1, lead, span, du, uu, vv, p;
    for (k = 1; k <= 13; k++) rows.push(0.10 + 0.90 * Math.pow(k / 13, 0.92));
    for (j = 0; j < rows.length - 1; j++) {
      v0 = rows[j]; v1 = rows[j + 1]; lead = j < 2; u = 0.012;
      while (u < 0.996) {
        span = (this.bot(u) - this.top(u)) * (v1 - v0);
        du = Math.max(0.0085, (lead ? 2.3 : 1.3) * span / this.len);
        uu = Math.min(0.999, u + du * (0.5 + (lead ? 0.1 : 0.6) * (r() - 0.5)));
        vv = (v0 + v1) / 2 + (v1 - v0) * (lead ? 0.08 : 0.62) * (r() - 0.5);
        p = this.at(uu, vv);
        pts.push({ x: p[0], y: p[1], q: uu * 1.6 + vv * 0.9 + (r() - 0.5) * 0.24, w: 0.5 + r(), f: r() * 6.283, poly: null });
        u += du;
      }
    }
    this.pts = pts;
  };
  // Voronoi por recorte de semiplanos, con rejilla espacial para mirar solo a los vecinos cercanos
  Wing.prototype.cells = function () {
    var pts = this.pts, G = Math.max(18, this.wpx * 0.2), B = G * 2.2, grid = {}, i, j, k, key, p, q, cand, poly, gx, gy, a, b;
    for (i = 0; i < pts.length; i++) {
      key = Math.floor(pts[i].x / G) + ':' + Math.floor(pts[i].y / G);
      (grid[key] || (grid[key] = [])).push(i);
    }
    for (i = 0; i < pts.length; i++) {
      p = pts[i]; cand = [];
      gx = Math.floor(p.x / G); gy = Math.floor(p.y / G);
      for (a = -2; a <= 2; a++) for (b = -2; b <= 2; b++) {
        var cell = grid[(gx + a) + ':' + (gy + b)];
        if (!cell) continue;
        for (k = 0; k < cell.length; k++) {
          j = cell[k]; if (j === i) continue;
          var dx = pts[j].x - p.x, dy = pts[j].y - p.y;
          cand.push([dx * dx + dy * dy, j]);
        }
      }
      cand.sort(function (m, n) { return m[0] - n[0]; });
      poly = [[p.x - B, p.y - B], [p.x + B, p.y - B], [p.x + B, p.y + B], [p.x - B, p.y + B]];
      for (k = 0; k < cand.length && poly.length > 2; k++) {
        var far = 0, m;
        for (m = 0; m < poly.length; m++) {
          var ex = poly[m][0] - p.x, ey = poly[m][1] - p.y, e2 = ex * ex + ey * ey;
          if (e2 > far) far = e2;
        }
        if (cand[k][0] > 4 * far) break;
        q = pts[cand[k][1]];
        poly = clip(poly, p, q);
      }
      p.poly = poly.length > 2 ? poly : null;
    }
  };
  function clip(poly, p, q) {
    var mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2, nx = q.x - p.x, ny = q.y - p.y, out = [], i, a, b, da, db, t;
    for (i = 0; i < poly.length; i++) {
      a = poly[i]; b = poly[(i + 1) % poly.length];
      da = (a[0] - mx) * nx + (a[1] - my) * ny;
      db = (b[0] - mx) * nx + (b[1] - my) * ny;
      if (da <= 0) out.push(a);
      if ((da < 0 && db > 0) || (da > 0 && db < 0)) { t = da / (da - db); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
    }
    return out;
  }
  function tint(q, I) {
    q = ((q % 1) + 1) % 1 * 4;
    var i = Math.floor(q), f = q - i, a = PAL[i % 4], b = PAL[(i + 1) % 4], k = Math.min(1, I * I * 0.9);
    return [
      Math.round((a[0] + (b[0] - a[0]) * f) * (1 - k) + 255 * k),
      Math.round((a[1] + (b[1] - a[1]) * f) * (1 - k) + 240 * k),
      Math.round((a[2] + (b[2] - a[2]) * f) * (1 - k) + 212 * k)
    ];
  }

  function plan() {
    var len, ox, oy;
    if (W >= 992) {
      len = Math.min(W * 0.58, 1000); ox = W + len * 0.06; oy = H * 0.5;
      return [
        { ox: ox, oy: oy, deg: 199, len: len, wid: 0.25, skew: 0.88, seed: 7, nodus: 0.53 },
        { ox: ox + len * 0.012, oy: oy + len * 0.1, deg: 176.5, len: len * 0.985, wid: 0.33, skew: 0.66, seed: 19, nodus: 0.46 }
      ];
    }
    len = Math.max(W * 1.28, 480); ox = W + len * 0.12; oy = Math.min(H * 0.27, 210);
    return [
      { ox: ox, oy: oy, deg: 197, len: len, wid: 0.25, skew: 0.88, seed: 7, nodus: 0.53 },
      { ox: ox + len * 0.012, oy: oy + len * 0.1, deg: 174.5, len: len * 0.985, wid: 0.33, skew: 0.66, seed: 19, nodus: 0.46 }
    ];
  }

  function build() {
    var r = host.getBoundingClientRect(), k, i, w, c, p, col;
    W = Math.max(1, Math.round(r.width)); H = Math.max(1, Math.round(r.height));
    dpr = Math.min(2, window.devicePixelRatio || 1);
    cv.width = base.width = Math.round(W * dpr); cv.height = base.height = Math.round(H * dpr);
    wings = plan().map(function (o) { var g = new Wing(o); g.seed(); g.cells(); return g; });

    // capa fija: membrana apenas visible, nervaduras, bordes, nodus y pterostigma
    bctx.setTransform(dpr, 0, 0, dpr, 0, 0); bctx.clearRect(0, 0, W, H);
    for (k = 0; k < wings.length; k++) {
      w = wings[k];
      bctx.save(); w.outline(bctx); bctx.clip();
      bctx.fillStyle = 'rgba(255,255,255,0.018)'; bctx.fillRect(0, 0, W, H);
      bctx.lineWidth = 0.7;
      for (i = 0; i < w.pts.length; i++) {
        c = w.pts[i]; if (!c.poly) continue;
        col = tint(c.q, 0);
        path(bctx, c.poly);
        bctx.fillStyle = 'rgba(' + col[0] + ',' + col[1] + ',' + col[2] + ',0.035)'; bctx.fill();
        bctx.strokeStyle = 'rgba(244,222,184,0.13)'; bctx.stroke();
      }
      bctx.strokeStyle = 'rgba(244,222,184,0.34)'; bctx.lineWidth = 1;
      w.vein(bctx, 0.05, 0.01, w.o.nodus); w.vein(bctx, 0.10, 0.01, 0.975);
      bctx.strokeStyle = 'rgba(244,222,184,0.2)';
      w.vein(bctx, 0.27, 0.02, 0.985); w.vein(bctx, 0.47, 0.03, 0.99); w.vein(bctx, 0.70, 0.05, 0.99);
      bctx.restore();
      // borde de ataque (más firme) y borde de fuga
      bctx.lineWidth = 1.5; bctx.strokeStyle = 'rgba(246,226,190,0.62)'; w.vein(bctx, 0, 0, 1);
      bctx.lineWidth = 0.9; bctx.strokeStyle = 'rgba(246,226,190,0.3)'; w.vein(bctx, 1, 0, 1);
      // nodus
      bctx.lineWidth = 1.6; bctx.strokeStyle = 'rgba(246,226,190,0.6)';
      p = w.at(w.o.nodus, 0); bctx.beginPath(); bctx.moveTo(p[0], p[1]); p = w.at(w.o.nodus, 0.10); bctx.lineTo(p[0], p[1]); bctx.stroke();
      // pterostigma: la celda ámbar junto a la punta
      bctx.beginPath();
      p = w.at(0.872, 0); bctx.moveTo(p[0], p[1]);
      p = w.at(0.90, 0); bctx.lineTo(p[0], p[1]); p = w.at(0.932, 0); bctx.lineTo(p[0], p[1]);
      p = w.at(0.928, 0.10); bctx.lineTo(p[0], p[1]); p = w.at(0.90, 0.10); bctx.lineTo(p[0], p[1]); p = w.at(0.876, 0.10); bctx.lineTo(p[0], p[1]);
      bctx.closePath(); bctx.fillStyle = 'rgba(242,180,80,0.92)'; bctx.fill();
    }
    if (!L) { p = wings[0].at(0.44, 0.5); L = { x: p[0], y: p[1] }; }
    host.classList.add('viva');
  }

  function draw(t, g) {
    var R = wings[0].len * (W >= 992 ? 0.3 : 0.24), k, i, w, c, d2, I, sh, a, col, lit, G;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
    G = ctx.createRadialGradient(L.x, L.y, 0, L.x, L.y, R * 2.5);
    G.addColorStop(0, 'rgba(255,222,165,' + (0.4 * g).toFixed(3) + ')');
    G.addColorStop(0.2, 'rgba(244,174,120,' + (0.2 * g).toFixed(3) + ')');
    G.addColorStop(0.55, 'rgba(176,140,220,' + (0.07 * g).toFixed(3) + ')');
    G.addColorStop(1, 'rgba(176,140,220,0)');
    ctx.fillStyle = G; ctx.fillRect(0, 0, W, H);
    for (k = 0; k < wings.length; k++) {
      w = wings[k]; lit = [];
      ctx.save(); w.outline(ctx); ctx.clip();
      for (i = 0; i < w.pts.length; i++) {
        c = w.pts[i]; if (!c.poly) continue;
        d2 = (c.x - L.x) * (c.x - L.x) + (c.y - L.y) * (c.y - L.y);
        I = Math.exp(-d2 / (R * R));
        if (I < 0.03) continue;
        sh = calm ? 0.86 : 0.72 + 0.28 * Math.sin(t * 0.0009 * c.w + c.f);
        a = Math.min(0.88, I * (0.2 + 0.62 * I) * sh * g);
        col = tint(c.q, I);
        ctx.fillStyle = 'rgba(' + col[0] + ',' + col[1] + ',' + col[2] + ',' + a.toFixed(3) + ')';
        path(ctx, c.poly); ctx.fill();
        if (I > 0.1) lit.push(c, I);
      }
      ctx.restore(); w.lit = lit;
    }
    ctx.drawImage(base, 0, 0, W, H);
    ctx.lineWidth = 1;
    for (k = 0; k < wings.length; k++) {
      w = wings[k];
      ctx.save(); w.outline(ctx); ctx.clip();
      for (i = 0; i < w.lit.length; i += 2) {
        ctx.strokeStyle = 'rgba(255,234,196,' + (w.lit[i + 1] * 0.5 * g).toFixed(3) + ')';
        path(ctx, w.lit[i].poly); ctx.stroke();
      }
      ctx.restore();
    }
  }

  function frame(now) {
    raf = 0;
    if ((tactil || W < 992) && ultimo && now - ultimo < 30) {
      if (!calm && onScreen && !document.hidden) raf = requestAnimationFrame(frame);
      return;
    }
    ultimo = now;
    var t = now - born, e = Math.min(1, t / 2600), g = calm ? 1 : 0.5 + 0.5 * (1 - Math.pow(1 - e, 3));
    var home = wings[0].at(0.44 + (calm ? 0 : 0.16 * Math.sin(t * 0.00019)), 0.5 + (calm ? 0 : 0.22 * Math.sin(t * 0.00031 + 1.3)));
    var tx = aim ? aim.x : home[0], ty = aim ? aim.y : home[1], f = calm ? 1 : 0.07;
    L.x += (tx - L.x) * f; L.y += (ty - L.y) * f;
    draw(t, g);
    if (!calm && onScreen && !document.hidden) raf = requestAnimationFrame(frame);
  }
  function wake() { if (!raf) raf = requestAnimationFrame(frame); }

  build(); born = performance.now(); frame(born);

  var lastW = W, lastH = H, timer = 0;
  window.addEventListener('resize', function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      var r = host.getBoundingClientRect();
      if (Math.round(r.width) === lastW && Math.abs(Math.round(r.height) - lastH) < 90) return;
      L = null; build(); lastW = W; lastH = H; wake();
    }, 160);
  });
  if (!calm) {
    host.addEventListener('pointermove', function (e) {
      if (e.pointerType && e.pointerType !== 'mouse') return;
      var r = cv.getBoundingClientRect();
      aim = { x: e.clientX - r.left, y: e.clientY - r.top };
    });
    host.addEventListener('pointerleave', function () { aim = null; });
    document.addEventListener('visibilitychange', wake);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (en) { onScreen = en[0].isIntersecting; if (onScreen) wake(); }).observe(host);
    }
  }
})();
