"""Builds every page of the Sentorin site.

    python tools/site/build.py

Shared parts (head, header, menus, footer) live here once. Page bodies:
  - Home, Gear, About, Contact, 404: tools/site/partials/*.html (edit the HTML directly)
  - Scheduler, Detail, NEXUS, Perimeter, Guard: products.py (edit the text there)
The four points and the products under each: FAMILIES, below.
Output goes to the repository root (index.html, scheduler.html, ...). Edit the sources, not the output.
"""
import hashlib
import json
import os
from html import escape as E

import re

from products import PRODUCTS, chapters, render_product

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PARTS = os.path.join(os.path.dirname(__file__), "partials")
SITE_URL = "https://sentorin.com/"  # custom domain (GitHub Pages; was https://rmanna80.github.io/Sentorin-HUB/)

# The four points of the trident. Each one is a family; its products sit underneath.
# To add a product, add a line here (key, name, page, one line) and a tile in partials/home.html.
FAMILIES = [
    ("operations", "Operations", "Running the day", [
        ("scheduler", "Scheduler", "scheduler.html", "Schedules, overtime and leave. Works with no signal."),
        ("detail", "Detail", "detail.html", "Event staffing, with a reason for every post.")]),
    ("intelligence", "Intelligence", "Working the case", [
        ("nexus", "NEXUS", "nexus.html", "A case's evidence in one place, cross-checked and cited.")]),
    ("security", "Security", "Protecting the department", [
        ("perimeter", "Perimeter", "perimeter.html", "Checks and detection for your own machines."),
        ("guard", "Guard", "guard.html", "Keeps case details out of AI websites.")]),
    ("gear", "Gear", "What officers carry", [
        ("ink", "Ink", "gear.html#pen", "A pen that finds itself and hands over your card."),
        ("breakline", "Breakline", "gear.html#bracelet", "A bracelet with a window breaker and emergency profile.")]),
]

PAGES = [
    dict(file="index.html", body="home.html", title="Sentorin · Police operations software and field hardware",
         desc="Sentorin is the software and field hardware a police agency runs on: operations, case intelligence, security and the gear officers carry.",
         scripts=["hub.js"], home=True),
    dict(file="scheduler.html", product="scheduler"),
    dict(file="detail.html", product="detail"),
    dict(file="nexus.html", product="nexus"),
    dict(file="perimeter.html", product="perimeter"),
    dict(file="guard.html", product="guard"),
    dict(file="gear.html", body="gear.html", title="Sentorin Gear · The Ink pen and the Breakline bracelet",
         desc="Sentorin Gear: Sentorin Ink, a pen with a Bluetooth locator, NFC business card and cuff key, and Sentorin Breakline, a cord bracelet with a window breaker and three levels of emergency access.",
         scripts=["gear.js"], active="gear", attrs=" data-progress"),
    dict(file="about.html", body="about.html", title="About Sentorin",
         desc="Sentorin builds police operations software and field hardware with the departments that use it.", active="about"),
    dict(file="contact.html", body="contact.html", title="Request a briefing · Sentorin",
         desc="Request a Sentorin briefing for your department: operations, intelligence, security and gear.", active="contact"),
    dict(file="404.html", body="404.html", title="Page not found · Sentorin", desc="This page isn't on the trident.", noindex=True),
]

SYMBOLS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <symbol id="glyph" viewBox="0 0 24 40"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M12 1v17"/><path d="M3 31V23q0-5 5-5h8q5 0 5 5v8"/><path d="M9.5 18v14M14.5 18v14"/></g><g fill="currentColor"><path d="M3 30l-2.4 0 2.4 6 2.4-6zM9.5 31l-2.4 0 2.4 7 2.4-7zM14.5 31l-2.4 0 2.4 7 2.4-7zM21 30l-2.4 0 2.4 6 2.4-6z"/></g></symbol>
  <symbol id="tine" viewBox="0 0 12 34"><path d="M6 0v21" stroke="currentColor" stroke-width="2"/><path d="M6 33L.5 18.5 3.5 20 6 21.5 8.5 20 11.5 18.5Z" fill="currentColor"/></symbol>
</svg>"""


def v(path):
    """Asset URL with a content hash, so a browser that cached an older copy fetches the new one
    as soon as the page changes (GitHub Pages lets browsers cache files for 10 minutes)."""
    with open(os.path.join(ROOT, path), "rb") as f:
        return path + "?v=" + hashlib.sha1(f.read()).hexdigest()[:8]


def head(p):
    url = SITE_URL + ("" if p["file"] == "index.html" else p["file"])
    robots = '<meta name="robots" content="noindex">\n' if p.get("noindex") else ""
    canon = "" if p.get("noindex") else f'<link rel="canonical" href="{url}">\n'
    # GitHub Pages serves 404.html for any missing path, even deep ones like /a/b; on a root domain,
    # resolve its relative links from the site root so it keeps its styles there
    base = '<base href="/">\n' if p["file"] == "404.html" and SITE_URL.count("/") == 3 else ""
    ld = ""
    if p.get("home"):
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "Organization", "name": "Sentorin", "url": SITE_URL,
            "logo": SITE_URL + "assets/img/apple-touch-icon.png",
            "description": p["desc"]}) + "</script>\n"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{base}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(p["title"])}</title>
<meta name="description" content="{E(p["desc"])}">
{robots}{canon}<meta property="og:type" content="website">
<meta property="og:site_name" content="Sentorin">
<meta property="og:title" content="{E(p["title"])}">
<meta property="og:description" content="{E(p["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}assets/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#000000">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/archivo-latin-wdth-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{v("assets/css/sentorin.css")}">
{ld}</head>
"""


def family(fam, active):
    """One point of the trident in the menus: the family, then its products."""
    key, name, line, products = fam
    items = ""
    for k, n, href, text in products:
        here = k == active or (active == "gear" and href.startswith("gear.html"))
        cur = ' aria-current="page"' if here and "#" not in href else ""
        items += (f'<a class="m-prod{" here" if here else ""}" href="{href}" data-go="Sentorin {n}"{cur}>'
                  f'<b><span class="mark">Sentorin</span> {n}</b><span>{text}</span></a>')
    return (f'<div class="m-fam"><a class="m-head" href="index.html#p-{key}" data-go="Sentorin {name}">'
            f'<svg class="tg" aria-hidden="true"><use href="#tine"/></svg><span><b>{name}</b><small>{line}</small></span></a>{items}</div>')


def header(active):
    items = "".join(family(f, active) for f in FAMILIES)
    prod_cur = ' class="cur"' if active == "gear" or active in {p[0] for f in FAMILIES for p in f[3]} else ""
    def cur(key):
        return ' aria-current="page"' if key == active else ""
    return f"""<body{{attrs}}>
<a class="skip" href="#main">Skip to content</a>
{SYMBOLS}
<header class="hdr">
  <div class="wrap hdr-in">
    <a class="brand" href="index.html" data-go="Sentorin" aria-label="Sentorin home"><svg viewBox="0 0 24 40" aria-hidden="true"><use href="#glyph"/></svg>Sentorin</a>
    <nav class="mainnav" aria-label="Main">
      <button type="button" id="prodBtn" aria-expanded="false" aria-controls="mega"{prod_cur}>Products</button>
      <a href="index.html#how" data-go="How it works">How it works</a>
      <a href="about.html" data-go="About Sentorin"{cur("about")}>About</a>
      <a href="index.html#faq" data-go="FAQ">FAQ</a>
    </nav>
    <a class="btn btn-sm" href="contact.html" data-go="Request a briefing">Request a briefing</a>
    <button type="button" class="menu-btn" id="menuBtn" aria-expanded="false" aria-controls="drawer"><span>Menu</span><i aria-hidden="true"></i></button>
  </div>
  <div class="mega" id="mega">
    <div class="wrap">
      <div class="mega-grid">{items}</div>
      <div class="mega-foot"><a href="index.html#p-operations" data-go="Sentorin">See all four points</a><a href="index.html#finder" data-go="Start with your job">Start with your job</a><a href="about.html#status" data-go="About Sentorin">Where each product stands</a></div>
    </div>
  </div>
</header>
<div class="drawer" id="drawer" aria-hidden="true" data-lenis-prevent>
  {items}
  <p class="label">Sentorin</p>
  <a class="big-link" href="index.html" data-go="Sentorin">Home</a>
  <a class="big-link" href="index.html#finder" data-go="Start with your job">Start with your job</a>
  <a class="big-link" href="index.html#how" data-go="How it works">How it works</a>
  <a class="big-link" href="about.html" data-go="About Sentorin">About</a>
  <a class="big-link" href="index.html#faq" data-go="FAQ">FAQ</a>
  <a class="btn" href="contact.html" data-go="Request a briefing">Request a briefing</a>
</div>
"""


def footer(scripts):
    def col(*fams):
        out = ""
        for key, name, _, products in (f for f in FAMILIES if f[0] in fams):
            links = "".join(f'<li><a href="{h}" data-go="Sentorin {n}">{n}</a></li>' for _, n, h, _ in products)
            out += f'<div class="f-fam"><p class="label">{name}</p><ul>{links}</ul></div>'
        return out
    js = "".join(f'\n<script src="{v("assets/js/" + s)}"></script>' for s in scripts)
    return f"""<footer class="foot">
  <div class="wrap">
    <div class="foot-top">
      <div>
        <a class="brand" href="index.html" data-go="Sentorin" aria-label="Sentorin home"><svg viewBox="0 0 24 40" aria-hidden="true"><use href="#glyph"/></svg>Sentorin</a>
        <p>Software and field hardware for police agencies: operations, intelligence, security and the gear officers carry.</p>
        <a class="btn btn-sm" href="contact.html" data-go="Request a briefing">Request a briefing</a>
      </div>
      <div>{col("operations", "intelligence")}</div>
      <div>{col("security", "gear")}</div>
      <div><p class="label">Company</p><ul><li><a href="about.html" data-go="About Sentorin">About</a></li><li><a href="index.html#how" data-go="How it works">How it works</a></li><li><a href="index.html#faq" data-go="FAQ">FAQ</a></li><li><a href="contact.html" data-go="Request a briefing">Contact</a></li><li><a href="about.html#status" data-go="About Sentorin">Where each product stands</a></li><li><a href="index.html#finder" data-go="Start with your job">Start with your job</a></li></ul></div>
    </div>
    <div class="foot-bot"><span>© <span data-year>2026</span> Sentorin</span><span>Demonstrations on this site use synthetic data.</span><span><span class="live"></span><span data-zulu>--:--:--Z</span></span></div>
  </div>
</footer>
<script src="{v("assets/js/config.js")}"></script>
<script src="{v("assets/js/vendor/lenis.min.js")}"></script>
<script src="{v("assets/js/core.js")}"></script>{js}
</body>
</html>
"""


def build():
    for p in PAGES:
        if p.get("product"):
            d = PRODUCTS[p["product"]]
            p = {**p, "title": d["title"], "desc": d["desc"], "active": p["product"], "scripts": []}
            body = render_product(d)
        else:
            body = open(os.path.join(PARTS, p["body"]), encoding="utf-8").read()
            body = re.sub(r"\{\{CH:(\w+)\}\}", lambda m: chapters(m.group(1)), body)  # tour chapter times
        body = re.sub(r'<source src="([^"]+)\.mp4" type="video/mp4">',   # phones get the small copy (tools/record/make_small.py)
                      r'<source media="(max-width: 700px)" src="\1-sm.mp4" type="video/mp4"><source src="\1.mp4" type="video/mp4">', body)
        html = head(p) + header(p.get("active")).replace("{attrs}", p.get("attrs", "")) + body + "\n" + footer(p.get("scripts", []))
        with open(os.path.join(ROOT, p["file"]), "w", encoding="utf-8") as f:
            f.write(html)
        print("wrote", p["file"])
    urls = "".join(f"  <url><loc>{SITE_URL}{'' if p['file'] == 'index.html' else p['file']}</loc></url>\n"
                   for p in PAGES if not p.get("noindex"))
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    # old addresses forward to the new page (and keep any #section)
    for old, new, title in (("ink.html", "gear.html", "Sentorin Gear"), ("security.html", "perimeter.html", "Sentorin Perimeter")):
        with open(os.path.join(ROOT, old), "w", encoding="utf-8") as f:
            f.write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="robots" content="noindex"><link rel="canonical" href="{SITE_URL}{new}"><meta http-equiv="refresh" content="0; url={new}"><script>location.replace("{new}" + location.search + location.hash)</script></head><body style="background:#000;color:#ccc;font-family:sans-serif"><p><a href="{new}" style="color:#fff">{title}</a></p></body></html>
''')
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n")
    print("wrote sitemap.xml, robots.txt")


if __name__ == "__main__":
    build()
