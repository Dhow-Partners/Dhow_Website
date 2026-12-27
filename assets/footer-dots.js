/* Footer wordmark as dots that move away from the cursor (or a finger) and settle back.
   Cheap by design: starts only when the footer is on screen, stops drawing when nothing moves,
   pauses off screen, caps the dot count, and shows still dots for reduced motion or slow devices.
   The original image stays as the fallback if anything here cannot run. */
(function () {
  if (window.__dhowDots) return;
  window.__dhowDots = true;

  var SRC_W = 1400, SRC_H = 142;           // assets/wordmark-watermark.webp
  var DOT = { x: 305, y: 89, r: 52 };      // the green dot in "Dhow", in image pixels
  var WHITE = 'rgba(220,230,236,0.26)', MINT = 'rgba(99,184,168,0.85)';
  var MAX = 3200;                          // dot cap
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var slow = (navigator.connection && navigator.connection.saveData) || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2);
  var still = reduce || slow;
  if (/[?&]dotsForce=1/.test(location.search)) still = false; // TEMP test hook
  window.__dotsInfo = { reduce: reduce, slow: slow, cores: navigator.hardwareConcurrency }; // TEMP

  var source = null;   // decoded image
  var cur = null;      // current instance

  function load(cb) {
    if (source) return cb(source);
    var im = new Image();
    im.decoding = 'async';
    im.onload = function () { source = im; cb(im); };
    im.src = '/assets/wordmark-watermark.webp';
  }

  function Dots(img) {
    var self = this;
    this.img = img;
    this.wrap = img.parentNode;
    var cv = this.cv = document.createElement('canvas');
    cv.setAttribute('aria-hidden', 'true');
    cv.style.cssText = 'position:absolute;left:50%;top:0;transform:translateX(-50%);pointer-events:none;display:block';
    if (getComputedStyle(this.wrap).position === 'static') this.wrap.style.position = 'relative';
    this.wrap.appendChild(cv);
    this.ctx = cv.getContext('2d');
    this.p = [];
    this.mx = -1e4; this.my = -1e4; this.active = false; this.raf = 0; this.visible = false; this.lastMove = 0;

    this.onMove = function (e) {
      if (e.pointerType === 'touch') return;
      var t = e.touches ? e.touches[0] : e;
      if (!t) return;
      var r = self.cv.getBoundingClientRect();
      self.mx = t.clientX - r.left; self.my = t.clientY - r.top;
      self.lastMove = performance.now();
      if (self.my > -self.R && self.my < r.height + self.R) self.kick();
    };
    this.onLeave = function () { self.mx = -1e4; self.my = -1e4; self.kick(); };
    var lift = 0;
    this.onTouchEnd = function () { clearTimeout(lift); lift = setTimeout(self.onLeave, 500); };

    this.io = new IntersectionObserver(function (en) {
      var v = en[0].isIntersecting;
      if (v === self.visible) return;
      self.visible = v;
      if (v) self.start(); else self.stop();
    }, { rootMargin: '120px 0px' });
    this.io.observe(this.wrap);

    var t = 0;
    this.ro = new ResizeObserver(function () { clearTimeout(t); t = setTimeout(function () { self.build(); }, 150); });
    this.ro.observe(this.wrap);
    this.build();
  }

  Dots.prototype.build = function () {
    var w = Math.round(this.img.getBoundingClientRect().width);
    if (w < 40) return;
    var h = Math.round(w * SRC_H / SRC_W);
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var cv = this.cv;
    // A little room above and below so dots can move out of the letters.
    var pad = Math.round(h * 0.35);
    cv.width = w * dpr; cv.height = (h + pad * 2) * dpr;
    cv.style.width = w + 'px'; cv.style.height = (h + pad * 2) + 'px';
    cv.style.top = (this.img.offsetTop - pad) + 'px';
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    this.w = w; this.h = h + pad * 2; this.pad = pad;

    var step = Math.max(3, Math.round(w / 230));
    var off = document.createElement('canvas');
    off.width = w; off.height = h;
    var o = off.getContext('2d');
    o.drawImage(source, 0, 0, w, h);
    var data;
    try { data = o.getImageData(0, 0, w, h).data; } catch (e) { return this.fail(); }
    var pts = [], sx = SRC_W / w;
    for (var y = Math.floor(step / 2); y < h; y += step) {
      for (var x = Math.floor(step / 2); x < w; x += step) {
        if (data[(y * w + x) * 4 + 3] > 140) {
          var ix = x * sx, iy = y * sx, dx = ix - DOT.x, dy = iy - DOT.y;
          pts.push({ ox: x, oy: y + pad, x: x, y: y + pad, vx: 0, vy: 0, m: dx * dx + dy * dy <= DOT.r * DOT.r });
        }
      }
    }
    if (pts.length > MAX) { var keep = MAX / pts.length; pts = pts.filter(function () { return Math.random() < keep; }); }
    this.p = pts;
    this.size = Math.max(1.4, step * 0.55);
    this.R = Math.max(40, w * 0.06);
    var tr = /[?&]dotsR=(\d+)/.exec(location.search); if (tr) this.R = +tr[1]; // TEMP test hook
    this.img.style.visibility = 'hidden';
    this.draw();
  };

  Dots.prototype.fail = function () { this.destroy(); };

  Dots.prototype.draw = function () {
    var c = this.ctx, p = this.p, s = this.size, i, q;
    c.clearRect(0, 0, this.w, this.h);
    c.fillStyle = WHITE;
    for (i = 0; i < p.length; i++) { q = p[i]; if (!q.m) c.fillRect(q.x - s / 2, q.y - s / 2, s, s); }
    c.fillStyle = MINT;
    for (i = 0; i < p.length; i++) { q = p[i]; if (q.m) c.fillRect(q.x - s / 2, q.y - s / 2, s, s); }
  };

  Dots.prototype.tick = function () {
    var self = this, p = this.p, R = this.R, R2 = R * R, mx = this.mx, my = this.my, moving = false, away = false;
    for (var i = 0; i < p.length; i++) {
      var q = p[i], dx = q.x - mx, dy = q.y - my, d2 = dx * dx + dy * dy;
      if (d2 < R2) {
        // Soft push that fades to nothing at the edge of the circle, with a touch of drift.
        var d = Math.sqrt(d2) || 1, k = 1 - d / R, f = k * k * 1.1;
        q.vx += dx / d * f + (Math.random() - 0.5) * 0.15;
        q.vy += dy / d * f + (Math.random() - 0.5) * 0.15;
      }
      // Spring home with damping, so dots glide back instead of snapping.
      q.vx = (q.vx + (q.ox - q.x) * 0.045) * 0.86;
      q.vy = (q.vy + (q.oy - q.y) * 0.045) * 0.86;
      q.x += q.vx; q.y += q.vy;
      // Never let a dot wander far from its letter.
      var ex = q.x - q.ox, ey = q.y - q.oy, e2 = ex * ex + ey * ey, lim = R * 0.5;
      if (e2 > lim * lim) { var e = Math.sqrt(e2); q.x = q.ox + ex / e * lim; q.y = q.oy + ey / e * lim; q.vx *= 0.5; q.vy *= 0.5; }
      if (!moving && (Math.abs(q.vx) > 0.03 || Math.abs(q.vy) > 0.03)) moving = true;
      if (!away && (Math.abs(q.x - q.ox) > 0.2 || Math.abs(q.y - q.oy) > 0.2)) away = true;
    }
    this.draw();
    var near = mx > -R && mx < this.w + R && my > -R && my < this.h + R;
    // Keep drawing while dots move, or while they drift home after the cursor leaves.
    // When everything has settled, stop until the cursor moves again.
    if (moving || (!near && away)) this.raf = requestAnimationFrame(function () { self.tick(); });
    else {
      if (!near) { for (var j = 0; j < p.length; j++) { p[j].x = p[j].ox; p[j].y = p[j].oy; p[j].vx = p[j].vy = 0; } this.draw(); }
      this.raf = 0;
    }
  };

  Dots.prototype.kick = function () {
    if (still || !this.visible || this.raf || !this.p.length) return;
    var self = this;
    this.raf = requestAnimationFrame(function () { self.tick(); });
  };

  Dots.prototype.start = function () {
    if (still) return;
    window.addEventListener('pointermove', this.onMove, { passive: true });
    window.addEventListener('touchmove', this.onMove, { passive: true });
    window.addEventListener('touchstart', this.onMove, { passive: true });
    window.addEventListener('touchend', this.onTouchEnd, { passive: true });
    document.addEventListener('pointerleave', this.onLeave);
    window.addEventListener('blur', this.onLeave);
  };

  Dots.prototype.stop = function () {
    window.removeEventListener('pointermove', this.onMove);
    window.removeEventListener('touchmove', this.onMove);
    window.removeEventListener('touchstart', this.onMove);
    window.removeEventListener('touchend', this.onTouchEnd);
    document.removeEventListener('pointerleave', this.onLeave);
    window.removeEventListener('blur', this.onLeave);
    if (this.raf) { cancelAnimationFrame(this.raf); this.raf = 0; }
    if (this.p.length) { for (var j = 0; j < this.p.length; j++) { this.p[j].x = this.p[j].ox; this.p[j].y = this.p[j].oy; this.p[j].vx = this.p[j].vy = 0; } this.draw(); }
  };

  Dots.prototype.destroy = function () {
    this.stop();
    this.io.disconnect(); this.ro.disconnect();
    if (this.cv.parentNode) this.cv.parentNode.removeChild(this.cv);
    this.img.style.visibility = '';
  };

  function find() {
    var img = document.querySelector('footer img[src*="wordmark-watermark"]');
    if (!img) { if (cur) { cur.destroy(); cur = null; } return; }
    if (cur && cur.img === img && cur.cv.isConnected) return;
    if (cur) cur.destroy();
    cur = null;
    if (!window.IntersectionObserver || !window.ResizeObserver || !document.createElement('canvas').getContext) return;
    load(function () { if (!cur || cur.img !== img) { if (cur) cur.destroy(); cur = new Dots(img); } });
  }

  // Do nothing until the footer is close to the screen; look again now and then, because pages are redrawn.
  function check() {
    var f = document.querySelector('footer');
    if (!f) return;
    if (f.getBoundingClientRect().top < window.innerHeight + 400) find();
  }
  setInterval(check, 1000);
  window.addEventListener('scroll', function () { if (!cur) check(); }, { passive: true });
  check();
})();
