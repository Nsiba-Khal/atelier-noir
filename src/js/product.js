/* ATELIER NOIR — product page: size, quantity, accordions, gallery lightbox. */
(function () {
  'use strict';

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  var root = $('#pdp');
  if (!root) return;

  var CAT = window.CATALOGUE || { products: [] };
  var handle = root.dataset.handle;
  var P = null;
  CAT.products.forEach(function (p) { if (p.handle === handle) P = p; });
  if (!P) return;

  /* ── size ──────────────────────────────────────────────────────────── */
  var sizeBtns = $$('.size'),
      dimsOut = $('#dims'),
      priceOut = $('#price'),
      current = P.sizes.filter(function (s) { return s.default; })[0] || P.sizes[0];

  function setSize(s) {
    current = s;
    sizeBtns.forEach(function (b) {
      var on = b.dataset.size === s.id;
      b.setAttribute('aria-checked', on ? 'true' : 'false');
      b.tabIndex = on ? 0 : -1;
    });
    dimsOut.textContent = s.dims;
    priceOut.textContent = window.ANmoney(s.price);
  }

  sizeBtns.forEach(function (b, i) {
    b.addEventListener('click', function () {
      setSize(P.sizes.filter(function (s) { return s.id === b.dataset.size; })[0]);
    });
    /* a radio group is driven with the arrow keys, not Tab */
    b.addEventListener('keydown', function (e) {
      var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
      if (!d) return;
      e.preventDefault();
      var n = sizeBtns[(i + d + sizeBtns.length) % sizeBtns.length];
      n.focus();
      n.click();
    });
  });
  setSize(current);

  /* ── quantity ──────────────────────────────────────────────────────── */
  var qty = 1, qtyOut = $('#qty');
  $$('[data-q]').forEach(function (b) {
    b.addEventListener('click', function () {
      qty = Math.min(99, Math.max(1, qty + (+b.dataset.q)));
      qtyOut.textContent = qty;
    });
  });

  /* ── add to bag ────────────────────────────────────────────────────── */
  $('#add').addEventListener('click', function () {
    window.ANbag.add(P.handle, current.id, qty);
  });

  /* ── accordions ────────────────────────────────────────────────────── */
  $$('.acc-h').forEach(function (h) {
    var panel = document.getElementById(h.getAttribute('aria-controls'));
    h.addEventListener('click', function () {
      var open = h.getAttribute('aria-expanded') === 'true';
      h.setAttribute('aria-expanded', open ? 'false' : 'true');
      panel.style.height = open ? '0px' : panel.scrollHeight + 'px';
      if (open) panel.setAttribute('inert', ''); else panel.removeAttribute('inert');
    });
    if (h.getAttribute('aria-expanded') === 'true') {
      panel.style.height = panel.scrollHeight + 'px';
    } else {
      panel.setAttribute('inert', '');
    }
  });
  /* an open panel must still fit after a resize reflows its text */
  window.addEventListener('resize', function () {
    $$('.acc-h[aria-expanded="true"]').forEach(function (h) {
      var p = document.getElementById(h.getAttribute('aria-controls'));
      p.style.height = 'auto';
      var t = p.scrollHeight;
      p.style.height = t + 'px';
    });
  });

  /* ── lightbox ──────────────────────────────────────────────────────── */
  var shots = $$('.shot'),
      lb = $('#lightbox'),
      lbImg = $('#lb-img'),
      lbCap = $('#lb-cap'),
      stage = $('#lb-stage'),
      zoomBtn = $('#lb-zoom'),
      at = 0, returnTo = null, zoomed = false;

  /* -- magnifier ------------------------------------------------------
     The image scales about the point under the pointer, so moving the
     mouse pans across the picture instead of only enlarging its middle. */
  function origin(e) {
    var r = lbImg.getBoundingClientRect(),
        x = Math.min(100, Math.max(0, ((e.clientX - r.left) / r.width) * 100)),
        y = Math.min(100, Math.max(0, ((e.clientY - r.top) / r.height) * 100));
    lbImg.style.transformOrigin = x + '% ' + y + '%';
  }
  function setZoom(on, e) {
    zoomed = !!on;
    stage.classList.toggle('zoomed', zoomed);
    zoomBtn.setAttribute('aria-pressed', zoomed ? 'true' : 'false');
    zoomBtn.setAttribute('aria-label', zoomed ? 'Reduce this image' : 'Magnify this image');
    if (zoomed && e) origin(e);
    else lbImg.style.transformOrigin = '50% 50%';
  }
  lbImg.addEventListener('click', function (e) { setZoom(!zoomed, e); });
  zoomBtn.addEventListener('click', function () { setZoom(!zoomed); });
  stage.addEventListener('mousemove', function (e) { if (zoomed) origin(e); });

  function show(i) {
    setZoom(false);
    at = (i + shots.length) % shots.length;
    var im = shots[at].querySelector('img');
    lbImg.src = im.src;
    lbImg.alt = im.alt;
    lbCap.textContent = (at + 1) + ' / ' + shots.length;
  }
  function openLb(i) {
    returnTo = document.activeElement;
    show(i);
    lb.classList.add('on');
    lb.removeAttribute('aria-hidden');
    document.body.style.overflow = 'hidden';
    $('#lb-close').focus();
  }
  function closeLb() {
    setZoom(false);
    lb.classList.remove('on');
    lb.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
    if (returnTo && returnTo.focus) returnTo.focus();
  }

  shots.forEach(function (s, i) {
    s.addEventListener('click', function () { openLb(i); });
    s.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openLb(i); }
    });
  });
  $('#lb-close').addEventListener('click', closeLb);
  $('#lb-prev').addEventListener('click', function () { show(at - 1); });
  $('#lb-next').addEventListener('click', function () { show(at + 1); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('on')) return;
    if (e.key === 'Escape') {
      e.stopPropagation();
      if (zoomed) { setZoom(false); return; }   /* unzoom first, then close */
      closeLb();
    }
    if (e.key === 'ArrowLeft') show(at - 1);
    if (e.key === 'ArrowRight') show(at + 1);
  });
})();
