# -*- coding: utf-8 -*-
"""ATELIER NOIR — static storefront generator.

Reads assets.json and product.json, writes four pages into dist/ alongside
the stylesheet, scripts and images. Components are functions; no page is
written by hand twice, and no image path appears anywhere but assets.json.

    python build.py
"""
from __future__ import unicode_literals
import io, os, json, shutil, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "docs")      # GitHub Pages serves main /docs

ASSETS = json.load(io.open(os.path.join(HERE, "assets.json"), encoding="utf-8"))["roles"]
CATALOGUE = json.load(io.open(os.path.join(HERE, "product.json"), encoding="utf-8"))
PRODUCTS = CATALOGUE["products"]
BY_HANDLE = dict((p["handle"], p) for p in PRODUCTS)
PRODUCT = BY_HANDLE["world-map-walnut"]          # the piece the editorial copy is about
CUR = CATALOGUE["currency"]


def money(n):
    return "%s %s" % (CUR, "{:,}".format(n))


# ───────────────────────────── icons ─────────────────────────────
# One family: 24-unit box, 1.25 stroke, round caps, no fills.
_P = {
    "search": '<circle cx="11" cy="11" r="6.25"/><path d="m15.6 15.6 4 4"/>',
    "user":   '<circle cx="12" cy="8" r="3.4"/><path d="M5.2 19.2a6.8 6.8 0 0 1 13.6 0"/>',
    "bag":    '<path d="M5.4 7.8h13.2l-1 11.4H6.4z"/><path d="M9 7.8V6.4a3 3 0 0 1 6 0v1.4"/>',
    "close":  '<path d="m6.5 6.5 11 11m0-11-11 11"/>',
    "menu":   '<path d="M4 7.5h16M4 12h16M4 16.5h16"/>',
    "plus":   '<path d="M12 6v12M6 12h12"/>',
    "minus":  '<path d="M6 12h12"/>',
    "right":  '<path d="M4.5 12h15m-5.6-5.6L19.5 12l-5.6 5.6"/>',
    "left":   '<path d="M19.5 12h-15m5.6-5.6L4.5 12l5.6 5.6"/>',
    "lock":   '<rect x="5" y="10.5" width="14" height="9" rx="1"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
    "box":    '<path d="M12 4.2 20 8v8l-8 3.8L4 16V8z"/><path d="M4 8l8 3.8L20 8M12 11.8v8"/>',
    "zoom":   '<circle cx="10.6" cy="10.6" r="6"/><path d="m15 15 4.4 4.4M10.6 8.2v4.8M8.2 10.6h4.8"/>',
    "bulb":   '<path d="M12 3.6a5.2 5.2 0 0 0-3 9.5v2.3h6v-2.3a5.2 5.2 0 0 0-3-9.5z"/><path d="M10 18.1h4M10.6 20.4h2.8"/>',
    "clock": '<path d="M12 4.2a7.8 7.8 0 1 0 0 15.6 7.8 7.8 0 0 0 0-15.6M12 7.9v4.3l3 1.9"/>',
    "vessel": '<path d="M9.5 3.4h5M10.2 3.4v2.3c0 1.1-.5 2.1-1.4 2.8C7 9.8 6.2 11.6 6.2 13.5V18'
              'a3 3 0 0 0 3 3h5.6a3 3 0 0 0 3-3v-4.5c0-1.9-.8-3.7-2.6-5-.9-.7-1.4-1.7-1.4-2.8V3.4"/>',
    "tool":   '<path d="M14.8 5.6a3.8 3.8 0 0 0-5 4.8l-5 5a1.6 1.6 0 0 0 2.3 2.3l5-5a3.8 3.8 0 0 0 4.8-5l-2.3 2.3-2-2z"/>',
}


def icon(name, size=18, cls=""):
    return (
        '<svg viewBox="0 0 24 24" width="%d" height="%d" fill="none" stroke="currentColor" '
        'stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round" '
        'class="%s" aria-hidden="true" focusable="false">%s</svg>' % (size, size, cls, _P[name])
    )


# ───────────────────────────── images ─────────────────────────────
def img(role, cls="", sizes=None, eager=False, ratio_cls=""):
    """Render an asset by role. A role with no file becomes a reserved slot
    at the right aspect ratio, never a broken image."""
    a = ASSETS[role]
    if not a.get("file"):
        return (
            '<div class="slot %s" style="aspect-ratio:%d/%d" data-asset="%s">'
            '<p>%s</p></div>' % (cls, a["w"], a["h"], role, a.get("slot", "Image to follow."))
        )
    return (
        '<img src="img/%s" alt="%s" width="%d" height="%d" class="%s" '
        'data-asset="%s" %s decoding="async"%s>'
        % (a["file"], a["alt"].replace('"', "&quot;"), a["w"], a["h"], cls, role,
           'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"',
           (' sizes="%s"' % sizes) if sizes else "")
    )


def has(role):
    return bool(ASSETS[role].get("file"))


def panel(role, cls="", extra=""):
    """A surface for an image, coloured from that image's own measured
    border rather than from a token picked by eye."""
    return '<div class="%s" style="background:var(--%s)"%s>' % (
        cls, ASSETS[role].get("surface", "chalk"), extra)


# ───────────────────────────── chrome ─────────────────────────────
# Categories the store knows about. A category with no product is still listed
# on the collection page, but disabled, so it is never shown as if it had stock.
CATEGORIES = ["Wall Art", "Lighting", "Decorative Objects"]

# The header has room for a word, not for a phrase. Only the nav abbreviates;
# the breadcrumb, the card, the filter and the footer all say it in full.
NAV_LABEL = {"Decorative Objects": "Objects"}

def slug(s):
    return s.lower().replace(" ", "-")


def in_cat(c):
    return [p for p in PRODUCTS if p["category"] == c]


NAV = ([("Shop", "collection.html")]
       + [(NAV_LABEL.get(c, c), "collection.html#" + slug(c)) for c in CATEGORIES]
       + [("Our Story", "story.html")])


def header(active):
    links = "".join(
        '<a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if label == active else "", label)
        for label, href in NAV
    )
    return """
<div class="announce">Complimentary delivery on orders over %s</div>
<header class="header" id="header">
  <div class="shell header-in">
    <a class="wordmark" href="index.html">Atelier <em>Noir</em></a>
    <nav class="nav" aria-label="Primary">%s</nav>
    <div class="tools">
      <button class="icon-btn burger" type="button" data-open="menu" aria-label="Open menu">%s</button>
      <button class="icon-btn" type="button" data-open="search" aria-label="Search">%s</button>
      <a class="icon-btn" href="#account" aria-label="Account">%s</a>
      <button class="icon-btn" type="button" data-open="bag" data-bag-label aria-label="Shopping bag, empty">
        %s<span class="bag-count" aria-hidden="true">0</span>
      </button>
    </div>
  </div>
</header>""" % (money(1000), links, icon("menu", 20), icon("search", 19),
                icon("user", 19), icon("bag", 19))


def overlays():
    menu_links = "".join('<a href="%s" data-close>%s</a>' % (h, l) for l, h in NAV)
    return """
<div class="scrim" id="scrim"></div>

<div class="drawer drawer-l" id="menu" role="dialog" aria-modal="true" aria-label="Menu" aria-hidden="true">
  <div class="drawer-head">
    <h2>Menu</h2>
    <button class="icon-btn" type="button" data-close aria-label="Close menu">%(close)s</button>
  </div>
  <div class="drawer-body drawer-nav">
    %(links)s
    <p class="eyebrow">Customer care</p>
    <p class="meta">Shipping &amp; Delivery &middot; Returns &middot; FAQs &middot; Care Guide</p>
  </div>
</div>

<div class="search" id="search" role="dialog" aria-modal="true" aria-label="Search" aria-hidden="true">
  <div class="shell">
    <div class="search-in">
      %(mag)s
      <label class="sr" for="search-input">Search the collection</label>
      <input id="search-input" type="search" placeholder="Search the collection" autocomplete="off">
      <button class="icon-btn" type="button" data-close aria-label="Close search">%(close)s</button>
    </div>
    <div class="search-res" id="search-res"></div>
    <p class="search-hint">%(n)d pieces are published. More are joining the collection.</p>
  </div>
</div>

<div class="drawer" id="bag" role="dialog" aria-modal="true" aria-label="Shopping bag" aria-hidden="true">
  <div class="drawer-head">
    <h2>Shopping bag</h2>
    <button class="icon-btn" type="button" data-close aria-label="Close bag">%(close)s</button>
  </div>
  <div class="drawer-body" id="bag-body"></div>
  <div class="drawer-foot" id="bag-foot" hidden>
    <div class="sum"><span class="sum-l">Subtotal</span><span class="price" id="bag-sub">%(zero)s</span></div>
    <div class="ship-bar"><i id="ship-fill"></i></div>
    <p class="note" id="ship-msg"></p>
    <button class="btn btn-wide" type="button" id="checkout">Proceed to checkout</button>
    <p class="note">Taxes and delivery are calculated at checkout.</p>
  </div>
</div>

<div class="toast" id="toast" role="status" aria-live="polite"></div>""" % {
        "close": icon("close", 20), "mag": icon("search", 22),
        "links": menu_links, "zero": money(0), "n": len(PRODUCTS),
    }


# Each entry is (label, href). An href of None is a line that is not yet a
# place to go — rendered as text with a note, never as a link that lies.
FOOT_COLS = [
    ("Explore", [("Shop All", "collection.html")]
     + [(c, "collection.html#" + slug(c)) if in_cat(c) else (c, None) for c in CATEGORIES]),
    ("About", [("Our Story", "story.html"), ("Our Philosophy", "story.html"),
               ("Contact", "#contact")]),
    ("Customer Care", [("Shipping &amp; Delivery", "#shipping"), ("Returns", "#returns"),
                       ("FAQs", "#faqs"), ("Care Guide", "#care")]),
    ("Social", [("Instagram", "#instagram"), ("Pinterest", "#pinterest")]),
]


def footer():
    cols = "".join(
        '<div class="foot-col"><h3>%s</h3><ul>%s</ul></div>'
        % (title, "".join(
            ('<li><a href="%s">%s</a></li>' % (href, label)) if href else
            ('<li><span class="soon">%s<i>Coming soon</i></span></li>' % label)
            for label, href in links))
        for title, links in FOOT_COLS
    )
    return """
<footer class="footer">
  <div class="shell grid">
    <div class="foot-brand">
      <span class="wordmark">Atelier <em>Noir</em></span>
      <p class="meta" style="max-width:30ch;line-height:1.7;text-wrap:pretty">Objects that make a space
        feel like yours. A considered collection of sculptural pieces for the rooms we live in.</p>
    </div>
    %s
  </div>
  <div class="shell">
    <div class="foot-end">
      <p>&copy; 2026 Atelier Noir. All prices in %s.</p>
      <p class="disclaimer">Atelier Noir is a fictional brand created as a portfolio project. The products,
        prices, policies and imagery are invented to demonstrate a complete storefront; the imagery is
        computer-generated. Nothing here is for sale and no payment is taken.</p>
    </div>
  </div>
</footer>""" % (cols, CUR)


def newsletter(dark=False):
    return """
<section class="band %s">
  <div class="shell grid">
    <div class="news">
      <p class="eyebrow">Newsletter</p>
      <h2 class="d2" style="margin-top:16px">A note from Atelier&nbsp;Noir.</h2>
    </div>
    <div class="news-f">
      <p class="lede" style="margin-bottom:24px">Discover new collections, design inspiration, and
        considered objects for your home.</p>
      <form class="news-form" novalidate>
        <div class="field">
          <label class="sr" for="nl-%s">Email address</label>
          <input id="nl-%s" type="email" placeholder="Email address" autocomplete="email" required>
          <button type="submit">Subscribe</button>
        </div>
      </form>
      <p class="note"></p>
    </div>
  </div>
</section>""" % ("dark" if dark else "chalk", "a" if dark else "b", "a" if dark else "b")


# ───────────────────────────── shell ─────────────────────────────
def page(title, desc, body, active, scripts=""):
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta name="theme-color" content="#F7F5F0">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="atelier.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
%s
<main id="main">
%s
</main>
%s
%s
<script src="data.js"></script>
<script src="site.js"></script>
%s
</body>
</html>
""" % (title, desc, header(active), body, footer(), overlays(), scripts)


# ───────────────────────────── product card ─────────────────────────────
def price_block(p):
    """From-price for a product sold in several sizes, flat price for one. The
    label stays on the price's own line: stacked above it, it made that card
    one line taller than the rest and knocked the row out of alignment."""
    label = '<span class="meta">From</span> ' if len(p["sizes"]) > 1 else ""
    return '%s<span class="price">%s</span>' % (label, money(p["from"]))


def card(p):
    return """
      <a class="card" href="%(page)s" data-cat="%(cat)s" data-price="%(num)d">
        <div class="card-img" style="background:var(--%(surface)s)">%(img)s</div>
        <span class="card-q"><span class="btn btn-ghost" style="background:var(--paper);width:100%%">Quick view</span></span>
        <div class="card-b">
          <div>
            <div class="card-n">%(title)s</div>
            <div class="card-d">%(meta)s</div>
          </div>
          <div style="text-align:right">%(price)s</div>
        </div>
      </a>""" % {
        "page": p["page"], "cat": slug(p["category"]), "num": p["from"],
        "surface": ASSETS[p["hero"]].get("surface", "chalk"),
        "img": img(p["hero"], sizes="(max-width:860px) 100vw, 48vw"),
        "title": p["title"], "meta": p["cardMeta"], "price": price_block(p),
    }


# ───────────────────────────── home ─────────────────────────────
def home():
    before_after = ""
    if has("room-before"):
        before_after = """
<section class="band band-t">
  <div class="shell">
    <div class="head">
      <div class="head-l"><p class="eyebrow">Before and after</p>
        <h2 class="d2">A different perspective.</h2></div>
      <div class="head-r"><p class="lede">The same wall, before and after The World Map is mounted.</p></div>
    </div>
    <div class="grid">
      <div style="grid-column:1/7">%s<p class="meta" style="margin-top:12px">Before</p></div>
      <div style="grid-column:7/13">%s<p class="meta" style="margin-top:12px">After</p></div>
    </div>
  </div>
</section>""" % (img("room-before"), img("product-angle"))

    return """
<section>
  %(hero)s
  %(heroM)s
  <div class="shell grid hero-copy">
    <h1 class="d1">The art of a <br>considered space.</h1>
    <div class="hero-aside">
      <p class="lede">Objects that bring character, warmth, and meaning into your home.</p>
      <a class="btn" href="collection.html">Explore the collection %(arr)s</a>
    </div>
  </div>
  <div class="shell">
    <dl class="facts">
      <div><dt>Collection</dt><dd>%(count)s pieces</dd></div>
      <div><dt>Material</dt><dd>Natural walnut</dd></div>
      <div><dt>Finish</dt><dd>Matte</dd></div>
      <div><dt>Designed</dt><dd>In Europe</dd></div>
    </dl>
  </div>
</section>

<section class="band chalk">
  <div class="shell">
    <div class="head">
      <div class="head-l">
        <p class="eyebrow">Featured</p>
        <h2 class="d2">The objects of home.</h2>
      </div>
      <div class="head-r">
        <p class="lede">A curated collection of thoughtful pieces, designed to live beautifully
          within your space.</p>
      </div>
    </div>
    <div class="grid duo n%(n)d">%(duo)s</div>
  </div>
</section>

<section class="band">
  <div class="shell grid split">
    <div class="split-img">%(story)s</div>
    <div class="split-txt">
      <p class="eyebrow">Our approach</p>
      <h2 class="d2">Designed to belong.</h2>
      <p class="lede">We believe the most meaningful interiors are built through considered choices.
        Natural materials, thoughtful proportions, and objects with a story create spaces that feel
        personal and enduring.</p>
      <p class="lede">At Atelier Noir, every piece is selected for its ability to bring something
        lasting to the everyday.</p>
      <a class="link" href="story.html">Read our story %(arr)s</a>
    </div>
  </div>
</section>

<section class="band">
  <div class="shell grid split rev">
    <div class="split-img">%(detail)s</div>
    <div class="split-txt">
      <p class="eyebrow">Craft</p>
      <h2 class="d2">A closer look at craft.</h2>
      <ol class="craft-list">
        <li><span class="n">01</span><div><b>Natural walnut finish</b>
          <span>Matte, open-grained, and left to show the figure of the wood.</span></div></li>
        <li><span class="n">02</span><div><b>Layered dimensional construction</b>
          <span>Three layers, so continents sit forward of the oceans and cast their own shadow.</span></div></li>
        <li><span class="n">03</span><div><b>12 mm profile</b>
          <span>Enough depth to read as an object, shallow enough to sit quietly on the wall.</span></div></li>
        <li><span class="n">04</span><div><b>Concealed wall mounting</b>
          <span>Nothing visible from the front. The mounting kit is included.</span></div></li>
      </ol>
    </div>
  </div>
</section>
%(ba)s
<section class="band dark">
  <div class="shell statement">
    <p class="eyebrow">Atelier Noir</p>
    <h2 class="d2">Design is in the details.</h2>
    <p class="lede">A quieter approach to living, shaped by natural materials and timeless forms.</p>
  </div>
</section>

%(news)s
""" % {
        "hero": img("homepage-hero-desktop", cls="hero-img", eager=True, sizes="100vw"),
        "heroM": img("homepage-hero-mobile", cls="hero-img mob", eager=True, sizes="100vw"),
        "duo": "".join(
            '<article class="duo-i">%s<div class="duo-txt"><p class="eyebrow">%s</p>'
            '<h3 class="d3">%s</h3><p class="lede" style="font-size:14px">%s</p>'
            '<div class="feature-price">%s</div>'
            '<a class="link" href="%s">View product %s</a></div></article>'
            % ('<a class="duo-img" href="%s" aria-label="%s" style="background:var(--%s)">%s</a>'
               % (p["page"], p["title"], ASSETS[p["hero"]].get("surface", "chalk"),
                  img(p["hero"], sizes="(max-width:860px) 100vw, 45vw")),
               p["category"], p["title"], p["lede"], price_block(p), p["page"],
               icon("right", 14))
            for p in PRODUCTS),
        "n": len(PRODUCTS),
        "count": {1: "One", 2: "Two", 3: "Three"}.get(len(PRODUCTS), str(len(PRODUCTS))),
        "story": img("brand-story", sizes="(max-width:860px) 100vw, 48vw"),
        "detail": img("product-detail", sizes="(max-width:860px) 100vw, 48vw"),
        "arr": icon("right", 14), "ba": before_after, "news": newsletter(),
    }


# ───────────────────────────── collection ─────────────────────────────
def collection():
    chips = "".join(
        '<button class="chip" type="button" data-filter="%s" aria-pressed="%s"%s>%s</button>'
        % (slug(c), "false", "" if in_cat(c) else " disabled", c)
        for c in CATEGORIES
    )
    return """
<section class="band" style="padding-bottom:0">
  <div class="shell">
    <div class="head" style="margin-bottom:48px">
      <div class="head-l">
        <p class="eyebrow">Wall Art &amp; Lighting</p>
        <h1 class="d1" style="font-size:clamp(34px,4.4vw,60px)">The collection.</h1>
      </div>
      <div class="head-r"><p class="lede">Thoughtful objects for spaces that deserve something special.</p></div>
    </div>

    <div class="coll-bar">
      <div class="filters" role="group" aria-label="Filter by category">
        <button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>
        %(chips)s
      </div>
      <div class="sortwrap">
        <label for="sort">Sort</label>
        <select id="sort">
          <option value="featured">Featured</option>
          <option value="asc">Price, low to high</option>
          <option value="desc">Price, high to low</option>
        </select>
        <span class="count" id="count">%(n)d pieces</span>
      </div>
    </div>

    <div class="coll-grid" id="coll-grid">%(cards)s</div>
    <p class="coll-note" id="coll-empty" hidden>Nothing in this category yet.</p>
    <p class="coll-note">The collection is deliberately small. Objects is reserved for pieces still in
      development and will open when the first of them is ready.</p>
  </div>
</section>

%(news)s
""" % {"cards": "".join(card(p) for p in PRODUCTS), "chips": chips,
       "n": len(PRODUCTS), "news": newsletter()}


# ───────────────────────────── product ─────────────────────────────
def accordion(i, title, inner, open_=False):
    return """
<div class="acc-i">
  <button class="acc-h" type="button" aria-expanded="%s" aria-controls="acc%d" id="accb%d">
    %s %s
  </button>
  <div class="acc-p" id="acc%d" role="region" aria-labelledby="accb%d"><div class="acc-c">%s</div></div>
</div>""" % ("true" if open_ else "false", i, i, title, icon("plus", 16), i, i, inner)


def shot_class(role):
    """Each image keeps its own shape; nothing is cropped to fit a template."""
    a = ASSETS[role]
    r = float(a["w"]) / a["h"]
    if r > 1.45:
        return " wide"
    if r > 1.15:
        return " four3"
    return " port" if r < 0.9 else ""


def related(p):
    """The rest of the collection. One other piece gets the editorial
    side-by-side; several get the card grid. A half-empty row of one is
    neither, so it is never rendered."""
    rest = [q for q in PRODUCTS if q["handle"] != p["handle"]]
    if not rest:
        return ""
    if len(rest) == 1:
        q = rest[0]
        return """
<section class="band chalk">
  <div class="shell">
    <div class="head"><div class="head-l"><p class="eyebrow">You may also like</p>
      <h2 class="d2">Complete the space.</h2></div></div>
    <div class="grid feature">
      <a class="feature-img" href="%(page)s" aria-label="%(title)s" style="background:var(--%(surface)s)">%(img)s</a>
      <div class="feature-txt">
        <p class="eyebrow">%(cat)s</p>
        <h3 class="d3">%(title)s</h3>
        <p class="lede" style="font-size:14px">%(lede)s</p>
        <div class="feature-price">%(price)s</div>
        <a class="link" href="%(page)s">View product %(arr)s</a>
      </div>
    </div>
  </div>
</section>""" % {"page": q["page"], "title": q["title"], "cat": q["category"],
                 "lede": q["lede"], "price": price_block(q), "arr": icon("right", 14),
                 "surface": ASSETS[q["hero"]].get("surface", "chalk"),
                 "img": img(q["hero"], sizes="(max-width:860px) 100vw, 55vw")}
    return """
<section class="band chalk">
  <div class="shell">
    <div class="head"><div class="head-l"><p class="eyebrow">You may also like</p>
      <h2 class="d2">Complete the space.</h2></div>
      <div class="head-r"><p class="lede">The rest of the collection, chosen to sit together.</p></div></div>
    <div class="coll-grid n%d">%s</div>
  </div>
</section>""" % (len(rest), "".join(card(q) for q in rest))


def product_page(p):
    multi = len(p["sizes"]) > 1
    default = [s for s in p["sizes"] if s.get("default")][0]

    size_block = ""
    if multi:
        buttons = "".join(
            '<button class="size" type="button" role="radio" data-size="%s" '
            'aria-checked="%s" tabindex="%d"><b>%s</b><i>%s</i></button>'
            % (s["id"], "true" if s.get("default") else "false",
               0 if s.get("default") else -1, s["name"], s["dims"])
            for s in p["sizes"]
        )
        size_block = """
      <div class="opt-head">
        <span class="eyebrow">Size</span>
        <span class="dims" id="dims">%s</span>
      </div>
      <div class="sizes" role="radiogroup" aria-label="Size">%s</div>""" % (default["dims"], buttons)
    else:
        size_block = """
      <div class="opt-head single">
        <span class="eyebrow">Dimensions</span>
        <span class="dims" id="dims">%s</span>
      </div>""" % default["dims"]

    # A gallery may name a picture that has not been supplied yet. The role
    # holds its place in the sequence; the page shows what exists rather than
    # an empty frame a shopper would read as a fault.
    shown = [r for r in p["gallery"] if ASSETS[r]["file"]]
    gallery = "".join(
        '<figure class="shot%s" style="background:var(--%s)" tabindex="0" role="button" '
        'aria-label="Enlarge image %d of %d">%s<span class="zoom" aria-hidden="true">%s</span></figure>'
        % (shot_class(r), ASSETS[r].get("surface", "chalk"), i + 1, len(shown),
           img(r, eager=(i == 0), sizes="(max-width:860px) 84vw, 50vw"), icon("zoom", 17))
        for i, r in enumerate(shown)
    )

    spec = "".join("<dt>%s</dt><dd>%s</dd>" % (k, v) for k, v in p["specs"])
    dims = "".join("<dt>%s</dt><dd>%s</dd>" % (k, v) for k, v in p["dimensions"])
    care = "".join("<dt>%s</dt><dd>%s</dd>" % (k, v) for k, v in p["care"])
    included = "".join("<li>%s</li>" % x for x in p["included"])

    dims_extra = ""
    if multi:
        dims_extra = ("<p style=\"margin-top:16px\">%s Profile thickness 12 mm. Mounts on a concealed "
                      "system; the kit and a printed installation guide are included in the box.</p>"
                      % p["weightNote"])
    assure = [(icon(k, 17), label) for k, label in p["assure"]]

    def dl(rows):
        return '<dl class="spec">%s</dl>' % "".join(
            "<dt>%s</dt><dd>%s</dd>" % (k, v) for k, v in rows)

    def note(key, top=16):
        return ('<p style="margin-top:%dpx">%s</p>' % (top, p[key])) if p.get(key) else ""

    # Each panel is built only if the product asks for it, so a piece with a
    # movement gets a movement panel and one without never shows an empty heading.
    PANEL = {
        "overview": lambda: '<p>%s</p><dl class="spec" style="margin-top:16px">%s</dl>%s'
                            % (p["body"], spec, note("origin")),
        "materials": lambda: dl(p["materials"]),
        "care": lambda: dl(p["care"]) + note("careNote"),
        "movement": lambda: dl(p["movement"]),
        "dimensions": lambda: '<dl class="spec">%s</dl>%s%s'
                              '<p class="eyebrow" style="margin-top:20px">In the box</p>'
                              '<ul class="dotlist" style="margin-top:10px">%s</ul>'
                              % (dims, dims_extra, note("dimensionsNote"), included),
        "shipping": lambda: "<p>Complimentary delivery on orders over %s. Returns are accepted "
                            "within 30 days in the original packaging.</p>"
                            "<p style=\"margin-top:12px\">Atelier Noir is a concept store built "
                            "for a portfolio, so no order is ever placed and no delivery date is "
                            "promised.</p>" % money(1000),
    }
    panels = "".join(
        accordion(i + 1, title, PANEL[block](), i == 0)
        for i, (block, title) in enumerate(p["panels"]))

    # One editorial band or several; several alternate sides so the page reads
    # as a column rather than a list.
    eds = p["editorial"]
    if isinstance(eds, dict):
        eds = [eds]
    bands = "".join("""
<section class="band%s" style="margin-top:%s">
  <div class="shell grid split%s">
    <div class="split-img">%s</div>
    <div class="split-txt">
      <p class="eyebrow">%s</p>
      <h2 class="d2">%s</h2>
      %s
    </div>
  </div>
</section>""" % (" band-t" if i == 0 else "",
                 "var(--band)" if i == 0 else "0",
                 " rev" if i % 2 else "",
                 img(e["image"] if ASSETS[e["image"]]["file"] else p["hero"],
                     sizes="(max-width:860px) 100vw, 48vw"),
                 e["eyebrow"], e["heading"],
                 "".join('<p class="lede">%s</p>' % x for x in e["paras"]))
        for i, e in enumerate(eds))
    return """
<div class="shell">
  <div class="pdp grid" id="pdp" data-handle="%(handle)s">
    <div class="gallery">%(gallery)s</div>

    <div class="info">
      <p class="crumb">Atelier Noir / %(cat)s</p>
      <h1 class="d3">%(title)s</h1>
      <div class="pdp-price"><span class="price" id="price">%(price)s</span></div>
      <p class="pdp-lede">%(lede)s</p>
%(size)s
      <div class="buy">
        <div class="stepper" role="group" aria-label="Quantity">
          <button type="button" data-q="-1" aria-label="Decrease quantity">%(minus)s</button>
          <span id="qty">1</span>
          <button type="button" data-q="1" aria-label="Increase quantity">%(plus)s</button>
        </div>
        <button class="btn" type="button" id="add">Add to bag</button>
      </div>

      <ul class="assure">%(assure)s</ul>

      <div class="acc">
        %(panels)s
      </div>
    </div>
  </div>
</div>

%(bands)s

%(related)s

%(news)s

<div class="lb" id="lightbox" role="dialog" aria-modal="true" aria-label="Product image" aria-hidden="true">
  <button class="icon-btn lb-close" type="button" id="lb-close" aria-label="Close">%(close)s</button>
  <button class="lb-nav lb-prev" type="button" id="lb-prev" aria-label="Previous image">%(left)s</button>
  <div class="lb-stage" id="lb-stage">
    <img id="lb-img" src="%(lbSrc)s" alt="%(lbAlt)s">
  </div>
  <button class="lb-nav lb-next" type="button" id="lb-next" aria-label="Next image">%(right)s</button>
  <button class="icon-btn lb-zoom" type="button" id="lb-zoom" aria-pressed="false"
    aria-label="Magnify this image">%(zoom)s</button>
  <p class="lb-cap" id="lb-cap"></p>
</div>
""" % {
        "handle": p["handle"], "gallery": gallery, "title": p["title"], "cat": p["category"],
        "price": money(default["price"]), "lede": p["lede"], "size": size_block,
        "minus": icon("minus", 14), "plus": icon("plus", 14),
        "assure": "".join("<li>%s %s</li>" % a for a in assure),
        "panels": panels, "bands": bands,
        "related": related(p), "news": newsletter(),
        "close": icon("close", 20), "left": icon("left", 18), "right": icon("right", 18),
        "zoom": icon("zoom", 19),
        "lbSrc": "img/" + ASSETS[shown[0]]["file"],
        "lbAlt": ASSETS[shown[0]]["alt"].replace('"', "&quot;"),
    }


# ───────────────────────────── story ─────────────────────────────
def story():
    return """
<section class="band">
  <div class="shell grid">
    <div class="story-lede">
      <p class="eyebrow">Our story</p>
      <h1 class="d1" style="margin-top:20px">Designing a more considered home.</h1>
    </div>
  </div>
</section>

<section>
  <div class="shell grid">
    <div class="story-img">%(hero)s</div>
  </div>
</section>

<section class="band">
  <div class="shell grid">
    <div class="story-p">
      <p>Atelier Noir is built around a simple belief: the objects we choose to live with should bring
        something meaningful to our spaces.</p>
      <p>We explore the relationship between form, material, and atmosphere, curating pieces that feel at
        home in contemporary interiors.</p>
      <p>Our approach is considered rather than excessive. We value natural textures, balanced proportions,
        and details that reveal themselves over time.</p>
      <p>The result is a collection shaped by simplicity, warmth, and enduring character.</p>
    </div>
  </div>
</section>

<section class="band chalk">
  <div class="shell grid split rev">
    <div class="split-img">%(story)s</div>
    <div class="split-txt">
      <p class="eyebrow">Philosophy</p>
      <h2 class="d2">Fewer things, chosen well.</h2>
      <p class="lede">A room does not become yours through quantity. It becomes yours through the few
        things in it that were chosen deliberately &mdash; the ones you would carry to the next place
        you live.</p>
      <p class="lede">That is the standard every piece has to meet before it joins the collection.</p>
    </div>
  </div>
</section>

<section class="band">
  <div class="shell">
    <div class="head">
      <div class="head-l"><p class="eyebrow">What we look for</p>
        <h2 class="d2">Three questions.</h2></div>
    </div>
    <ul class="pillars">
      <li><h3>Material</h3><p>Natural, honest, and allowed to look like what it is. Wood that shows its
        grain, surfaces that take on character rather than wearing out.</p></li>
      <li><h3>Proportion</h3><p>The size and weight a piece needs to hold a wall without dominating the
        room. Most of our work is deciding what to leave out.</p></li>
      <li><h3>Atmosphere</h3><p>What the object does to the light and the quiet of a room. A piece earns
        its place by changing how the space feels, not how it looks in a photograph.</p></li>
    </ul>
  </div>
</section>

<section class="band dark">
  <div class="shell statement">
    <p class="eyebrow">Atelier Noir</p>
    <h2 class="d2">Objects that make a space feel like yours.</h2>
    <a class="btn" href="collection.html" style="margin-top:12px">Explore the collection %(arr)s</a>
  </div>
</section>

%(news)s
""" % {"hero": img("homepage-hero-desktop", sizes="100vw"),
       "story": img("product-lifestyle", sizes="(max-width:860px) 100vw, 48vw"),
       "arr": icon("right", 14), "news": newsletter()}


# ───────────────────────────── write ─────────────────────────────
def data_js():
    """The catalogue the front end reads. Derived from product.json so the
    page markup and the bag can never disagree about a price."""
    out = {"currency": CUR, "products": []}
    for p in CATALOGUE["products"]:
        out["products"].append({
            "handle": p["handle"], "title": p["title"], "category": p["category"],
            "lede": p["lede"], "from": p["from"], "url": p["page"],
            "image": "img/" + ASSETS[p["hero"]]["file"],
            "sizes": [{"id": s["id"], "name": s["name"], "dims": s["dims"],
                       "price": s["price"], "default": bool(s.get("default"))}
                      for s in p["sizes"]],
        })
    return "window.CATALOGUE=%s;\n" % json.dumps(out, separators=(",", ":"))


def stamp(src, versions):
    """Version each asset link with a hash of that file's own bytes, so a
    pushed change reaches a returning visitor instead of their cached copy."""
    for name, v in versions.items():
        src = src.replace('"%s"' % name, '"%s?v=%s"' % (name, v))
    return src


def main():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, "img"))

    shutil.copy(os.path.join(HERE, "src", "css", "atelier.css"), DIST)
    shutil.copy(os.path.join(HERE, "src", "js", "site.js"), DIST)
    shutil.copy(os.path.join(HERE, "src", "js", "product.js"), DIST)
    io.open(os.path.join(DIST, "data.js"), "w", encoding="utf-8").write(data_js())

    used = 0
    for role, a in ASSETS.items():
        if a.get("file"):
            shutil.copy(os.path.join(HERE, "img", a["file"]), os.path.join(DIST, "img"))
            used += 1

    versions = {}
    for name in ("atelier.css", "site.js", "product.js", "data.js"):
        h = hashlib.sha256(io.open(os.path.join(DIST, name), "rb").read()).hexdigest()[:8]
        versions[name] = h

    pages = {
        "index.html": page(
            "Atelier Noir — Objects that make a space feel like yours",
            "A considered collection of sculptural pieces and timeless objects for contemporary interiors.",
            home(), "Shop"),
        "collection.html": page(
            "The Collection — Atelier Noir",
            "Thoughtful objects for spaces that deserve something special.",
            collection(), "Shop"),
        "story.html": page(
            "Our Story — Atelier Noir",
            "Atelier Noir is built around a simple belief: the objects we choose to live with should "
            "bring something meaningful to our spaces.",
            story(), "Our Story"),
    }

    for p in PRODUCTS:
        pages[p["page"]] = page(
            "%s — Atelier Noir" % p["title"], p["lede"],
            product_page(p), p["nav"],
            scripts='<script src="product.js"></script>')

    # the single-product site lived at product.html; keep that URL working
    pages["product.html"] = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta http-equiv="refresh" content="0;url=%s">'
        '<link rel="canonical" href="%s"><title>The World Map — Atelier Noir</title></head>'
        '<body><p><a href="%s">Continue to The World Map — Walnut Edition</a></p></body></html>'
        % ((PRODUCT["page"],) * 3))

    print("ATELIER NOIR")
    print("  assets: %d in use, %d reserved" % (used, len(ASSETS) - used))
    for fn, src in pages.items():
        src = stamp(src, versions)
        io.open(os.path.join(DIST, fn), "w", encoding="utf-8").write(src)
        print("  %-16s %7d bytes" % (fn, len(src)))
    print("  versions: " + ", ".join("%s=%s" % kv for kv in sorted(versions.items())))


if __name__ == "__main__":
    main()
