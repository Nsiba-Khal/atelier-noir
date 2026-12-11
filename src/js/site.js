/* ATELIER NOIR — shared behaviour: header, overlays, search, bag, newsletter.
   The bag is the only persisted state. Everything else is derived from
   window.CATALOGUE, which build.py writes from product.json. */
(function () {
  'use strict';

  var CAT = window.CATALOGUE || { currency: 'AED', products: [] };
  var KEY = 'atelier-noir-bag';
  var FREE_FROM = 1000;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ── money ─────────────────────────────────────────────────────────── */
  function money(n) {
    return CAT.currency + ' ' + Number(n).toLocaleString('en-US');
  }
  window.ANmoney = money;

  /* ── catalogue lookup ──────────────────────────────────────────────── */
  function product(handle) {
    for (var i = 0; i < CAT.products.length; i++) {
      if (CAT.products[i].handle === handle) return CAT.products[i];
    }
    return null;
  }
  function size(p, id) {
    for (var i = 0; i < p.sizes.length; i++) if (p.sizes[i].id === id) return p.sizes[i];
    return p.sizes[0];
  }

  /* ── bag state ─────────────────────────────────────────────────────── */
  function read() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY));
      return Array.isArray(v) ? v.filter(function (l) { return product(l.handle); }) : [];
    } catch (e) { return []; }
  }
  function write() {
    try { localStorage.setItem(KEY, JSON.stringify(bag)); } catch (e) {}
    paint();
  }
  var bag = read();

  function lineTotal(l) {
    return size(product(l.handle), l.size).price * l.qty;
  }
  function subtotal() {
    return bag.reduce(function (a, l) { return a + lineTotal(l); }, 0);
  }
  function units() {
    return bag.reduce(function (a, l) { return a + l.qty; }, 0);
  }

  /* ── bag rendering ─────────────────────────────────────────────────── */
  var bodyEl = $('#bag-body'), footEl = $('#bag-foot');

  function paint() {
    var n = units();
    $$('.bag-count').forEach(function (b) {
      b.textContent = n;
      b.classList.toggle('on', n > 0);
    });
    $$('[data-bag-label]').forEach(function (b) {
      b.setAttribute('aria-label', n
        ? 'Shopping bag, ' + n + ' item' + (n === 1 ? '' : 's')
        : 'Shopping bag, empty');
    });
    if (!bodyEl) return;

    if (!bag.length) {
      bodyEl.innerHTML =
        '<div class="empty"><p class="lede" style="margin:0 auto 24px">Your bag is empty.</p>' +
        '<a class="btn btn-ghost" href="collection.html">Browse the collection</a></div>';
      footEl.hidden = true;
      return;
    }
    footEl.hidden = false;
    bodyEl.innerHTML = bag.map(function (l, i) {
      var p = product(l.handle), s = size(p, l.size);
      return '<div class="line">' +
        '<img src="' + p.image + '" alt="" width="76" height="76">' +
        '<div><div class="line-t">' + p.title + '</div>' +
        '<div class="line-s">' + (p.sizes.length > 1
          ? s.name + ' &middot; ' + s.dims
          : p.category) + '</div>' +
        '<div class="line-b"><div class="stepper">' +
        '<button type="button" data-step="-1" data-i="' + i + '" aria-label="Decrease quantity">' + ic('minus') + '</button>' +
        '<span>' + l.qty + '</span>' +
        '<button type="button" data-step="1" data-i="' + i + '" aria-label="Increase quantity">' + ic('plus') + '</button>' +
        '</div><span class="price">' + money(s.price * l.qty) + '</span></div>' +
        '<button type="button" class="remove" data-drop="' + i + '">Remove</button>' +
        '</div></div>';
    }).join('');

    var sub = subtotal(), left = Math.max(0, FREE_FROM - sub);
    $('#bag-sub').textContent = money(sub);
    $('#ship-fill').style.width = Math.min(100, (sub / FREE_FROM) * 100) + '%';
    $('#ship-msg').textContent = left
      ? money(left) + ' away from complimentary delivery.'
      : 'Your order qualifies for complimentary delivery.';
  }

  if (bodyEl) {
    bodyEl.addEventListener('click', function (e) {
      var st = e.target.closest('[data-step]'), dr = e.target.closest('[data-drop]');
      if (st) {
        var l = bag[+st.dataset.i];
        l.qty += +st.dataset.step;
        if (l.qty < 1) bag.splice(+st.dataset.i, 1);
        write();
      } else if (dr) {
        bag.splice(+dr.dataset.drop, 1);
        write();
      }
    });
  }

  window.ANbag = {
    add: function (handle, sizeId, qty) {
      qty = Math.max(1, qty | 0);
      var hit = null;
      bag.forEach(function (l) { if (l.handle === handle && l.size === sizeId) hit = l; });
      if (hit) hit.qty = Math.min(99, hit.qty + qty);
      else bag.push({ handle: handle, size: sizeId, qty: qty });
      write();
      open(drawerBag);
    }
  };

  var checkout = $('#checkout');
  if (checkout) {
    checkout.addEventListener('click', function () {
      toast('This is a concept store built for a portfolio. There is no checkout and no payment is taken.');
    });
  }

  /* ── minimal line-icon set (one family, 1.25 stroke, 24 box) ───────── */
  var ICONS = {
    minus: '<path d="M6 12h12"/>',
    plus: '<path d="M12 6v12M6 12h12"/>'
  };
  function ic(n) {
    return '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" ' +
      'stroke-width="1.25" stroke-linecap="round" aria-hidden="true">' + ICONS[n] + '</svg>';
  }

  /* ── overlays ──────────────────────────────────────────────────────── */
  var scrim = $('#scrim'),
      drawerBag = $('#bag'),
      searchEl = $('#search'),
      openEl = null, lastFocus = null;

  function open(el) {
    if (!el) return;
    if (openEl && openEl !== el) {
      openEl.classList.remove('on');
      openEl.setAttribute('aria-hidden', 'true');
      openEl = null;
    }
    lastFocus = document.activeElement;
    openEl = el;
    el.classList.add('on');
    el.removeAttribute('aria-hidden');
    scrim.classList.add('on');
    document.body.style.overflow = 'hidden';
    var f = el.querySelector('input, button, a');
    if (f) setTimeout(function () { f.focus(); }, 60);
  }
  function close() {
    if (!openEl) return;
    openEl.classList.remove('on');
    openEl.setAttribute('aria-hidden', 'true');
    openEl = null;
    scrim.classList.remove('on');
    document.body.style.overflow = '';
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  window.ANclose = close;

  $$('[data-open]').forEach(function (b) {
    b.addEventListener('click', function () { open($('#' + b.dataset.open)); });
  });
  $$('[data-close]').forEach(function (b) {
    b.addEventListener('click', function () { close(); });
  });
  if (scrim) scrim.addEventListener('click', function () { close(); });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var lb = $('#lightbox');
    if (lb && lb.classList.contains('on')) return;   /* the lightbox closes itself */
    close();
  });

  /* keep tabbing inside an open overlay */
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Tab' || !openEl) return;
    var f = $$('a[href], button:not([disabled]), input, select, [tabindex]:not([tabindex="-1"])', openEl)
      .filter(function (el) { return el.offsetParent !== null; });
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  /* ── search ────────────────────────────────────────────────────────── */
  var sIn = $('#search-input'), sRes = $('#search-res');
  if (sIn) {
    sIn.addEventListener('input', function () {
      var q = sIn.value.trim().toLowerCase();
      if (!q) { sRes.innerHTML = ''; return; }
      var hits = CAT.products.filter(function (p) {
        return (p.title + ' ' + p.category + ' ' + p.lede).toLowerCase().indexOf(q) > -1;
      });
      sRes.innerHTML = hits.length
        ? hits.map(function (p) {
            return '<a class="line" style="border-bottom:0" href="' + p.url + '">' +
              '<img src="' + p.image + '" alt="" width="76" height="76">' +
              '<div><div class="line-t">' + p.title + '</div>' +
              '<div class="line-s">' + p.category + ' &middot; from ' + money(p.from) + '</div></div></a>';
          }).join('')
        : '<p class="meta">Nothing matches &ldquo;' + sIn.value.replace(/[<>&]/g, '') +
          '&rdquo;. The collection currently holds ' + CAT.products.length + ' pieces.</p>';
    });
  }

  /* ── collection: filter and sort ───────────────────────────────────── */
  var collGrid = $('#coll-grid');
  if (collGrid) {
    var cards = $$('.card', collGrid),
        chips = $$('.chip'),
        sortSel = $('#sort'),
        countEl = $('#count'),
        emptyEl = $('#coll-empty'),
        order = cards.slice();          /* 'Featured' is the catalogue's own order */

    function applyColl() {
      var want = (chips.filter(function (c) {
            return c.getAttribute('aria-pressed') === 'true';
          })[0] || {}).dataset;
      want = want ? want.filter : 'all';

      var mode = sortSel ? sortSel.value : 'featured',
          list = order.slice();
      if (mode === 'asc' || mode === 'desc') {
        list.sort(function (a, b) {
          var d = (+a.dataset.price) - (+b.dataset.price);
          return mode === 'asc' ? d : -d;
        });
      }
      var shown = 0;
      list.forEach(function (c) {
        var on = want === 'all' || c.dataset.cat === want;
        c.hidden = !on;
        if (on) shown++;
        collGrid.appendChild(c);
      });
      if (countEl) countEl.textContent = shown + (shown === 1 ? ' piece' : ' pieces');
      if (emptyEl) emptyEl.hidden = shown > 0;
    }

    chips.forEach(function (c) {
      if (c.disabled) return;
      c.addEventListener('click', function () {
        chips.forEach(function (o) { o.setAttribute('aria-pressed', 'false'); });
        c.setAttribute('aria-pressed', 'true');
        var f = c.dataset.filter;
        history.replaceState(null, '', f === 'all' ? location.pathname : '#' + f);
        applyColl();
      });
    });
    if (sortSel) sortSel.addEventListener('change', applyColl);

    /* A category link in the nav lands here with the filter already chosen.
       Following one while already on this page changes only the hash, which
       is not a page load, so the same handler runs on hashchange too. */
    function fromHash() {
      var want = location.hash.replace('#', '') || 'all',
          hit = chips.filter(function (c) {
            return c.dataset.filter === want && !c.disabled;
          })[0];
      if (!hit) return;
      chips.forEach(function (o) { o.setAttribute('aria-pressed', 'false'); });
      hit.setAttribute('aria-pressed', 'true');
      applyColl();
    }
    window.addEventListener('hashchange', fromHash);
    fromHash();
  }

  /* ── newsletter ────────────────────────────────────────────────────── */
  $$('.news-form').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var inp = f.querySelector('input'), note = f.parentNode.querySelector('.note');
      var ok = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(inp.value.trim());
      note.textContent = ok
        ? 'Thank you. This is a concept store, so no address is stored.'
        : 'Please enter a valid email address.';
      if (ok) inp.value = '';
    });
  });

  /* ── toast ─────────────────────────────────────────────────────────── */
  var toastEl = $('#toast'), toastT;
  function toast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('on');
    clearTimeout(toastT);
    toastT = setTimeout(function () { toastEl.classList.remove('on'); }, 4600);
  }
  window.ANtoast = toast;

  /* ── header: stays reachable, gets out of the way going down ───────── */
  var header = $('#header'), last = 0;
  if (header) {
    window.addEventListener('scroll', function () {
      var y = window.pageYOffset;
      header.classList.toggle('is-hidden', y > 280 && y > last && !openEl);
      last = y;
    }, { passive: true });
  }

  paint();
})();
