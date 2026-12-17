"""Opens every page at phone, tablet and computer sizes and checks that it works.

    pip install playwright && playwright install chromium
    python tools/test/check_site.py
"""
import asyncio, functools, glob, http.server, os, re, sys, threading
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SIZES = [("phone", 390, 844), ("small phone", 360, 640), ("tablet", 820, 1180), ("laptop", 1280, 800), ("desktop", 1920, 1080)]
good = bad = 0


def check(name, ok, extra=""):
    global good, bad
    good, bad = good + bool(ok), bad + (not ok)
    if not ok:
        print("FAIL", name, extra)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def swipe(s, x, y0, dy, steps=12):
    await s.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y0}]})
    for k in range(1, steps + 1):
        await s.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y0 - dy * k / steps}]})
        await asyncio.sleep(.012)
    await s.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


async def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}/"
    pages = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "*.html")) if os.path.basename(p) not in ("ink.html", "security.html"))
    ids = {p: set(re.findall(r'\bid="([^"]+)"', open(os.path.join(ROOT, p), encoding="utf-8").read())) for p in pages + ["ink.html"]}
    for p in pages:      # every link and file the pages point at
        html = open(os.path.join(ROOT, p), encoding="utf-8").read()
        for h in set(re.findall(r'(?:href|src|poster|data-src|data-poster)="([^"]+)"', html)):
            if re.match(r"(https?:|mailto:|tel:|data:|#?$)", h) or h == "/":
                continue
            path, _, frag = h.partition("#")
            path = path.split("?")[0] or p
            check(f"{p}: {h} exists", os.path.exists(os.path.join(ROOT, path)))
            if frag and path in ids:
                check(f"{p}: {h} has that section", frag in ids[path])
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for name, w, h in SIZES:
            touch = w < 1000
            c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=touch, has_touch=touch, device_scale_factor=2 if touch else 1)
            for p in pages:
                pg = await c.new_page(); errs, miss = [], []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.on("response", lambda r: miss.append(r.url) if r.status >= 400 else None)
                s = await c.new_cdp_session(pg)
                await pg.goto(base + p); await pg.wait_for_timeout(500)
                tag = f"{name} {p}"
                if touch:
                    n = 0
                    for ex in ("window", "document", "document.documentElement", "document.body"):
                        o = (await s.send("Runtime.evaluate", {"expression": ex}))["result"]["objectId"]
                        n += sum(l["type"] in ("touchstart", "touchmove", "wheel") and not l["passive"] for l in (await s.send("DOMDebugger.getEventListeners", {"objectId": o}))["listeners"])
                    check(f"{tag}: nothing makes a swipe wait", n == 0, n)
                    y0 = await pg.evaluate("scrollY"); room = await pg.evaluate("document.documentElement.scrollHeight-innerHeight")
                    await swipe(s, w / 2, h * .8, h * .5); await pg.wait_for_timeout(500)
                    check(f"{tag}: a swipe scrolls", room < 40 or await pg.evaluate("scrollY") > y0 + 60)
                # go down the whole page so everything on it loads and appears
                H = await pg.evaluate("document.documentElement.scrollHeight")
                for y in range(0, H, int(h * .8)):
                    await pg.evaluate(f"window.scrollTo({{top:{y},behavior:'instant'}})"); await pg.wait_for_timeout(60)
                if touch:
                    before = await pg.evaluate("document.documentElement.scrollHeight")
                    await pg.set_viewport_size({"width": w, "height": h + 84}); await pg.wait_for_timeout(260)
                    check(f"{tag}: the page keeps its height when the address bar hides", abs(await pg.evaluate("document.documentElement.scrollHeight") - before) < 200)
                    await pg.set_viewport_size({"width": w, "height": h})
                check(f"{tag}: no sideways scroll", await pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), await pg.evaluate("document.documentElement.scrollWidth"))
                await pg.wait_for_timeout(900)
                check(f"{tag}: everything appeared", await pg.evaluate("[...document.querySelectorAll('.rv')].every(e=>e.classList.contains('in'))"))
                check(f"{tag}: one main heading", await pg.locator("h1").count() == 1)
                vids = await pg.evaluate("[...document.querySelectorAll('video')].map(v=>v.currentSrc).filter(Boolean)")
                check(f"{tag}: phone gets small videos" if w <= 700 else f"{tag}: full videos", all(u.endswith("-sm.mp4") == (w <= 700) for u in vids), vids)
                check(f"{tag}: no errors", not errs, errs); check(f"{tag}: nothing missing", not miss, miss)
                if await pg.locator("#menuBtn").is_visible():
                    await pg.evaluate("window.scrollTo({top:0,behavior:'instant'})"); await pg.click("#menuBtn"); await pg.wait_for_timeout(300)
                    check(f"{tag}: phone menu opens", await pg.locator("#drawer .m-prod").first.is_visible()); await pg.click("#menuBtn"); await pg.wait_for_timeout(300)
                    check(f"{tag}: phone menu closes", not await pg.locator("#drawer").is_visible())
                elif await pg.locator("#prodBtn").count():
                    await pg.evaluate("window.scrollTo({top:0,behavior:'instant'})"); await pg.click("#prodBtn"); await pg.wait_for_timeout(350)
                    check(f"{tag}: Products menu opens", await pg.locator("#mega a").first.is_visible()); await pg.keyboard.press("Escape")
                if await pg.locator(".p-tab").count() > 1:
                    t = pg.locator(".p-tab .t").nth(1); await t.scroll_into_view_if_needed(); await t.click(); await pg.wait_for_timeout(400)
                    check(f"{tag}: demo tab switches the clip", await pg.evaluate("document.querySelector('.p-media video').src.includes(document.querySelectorAll('.p-tab')[1].dataset.src.replace('.mp4',''))"))
                if p == "index.html":      # the trident opens each family, and every product can be reached from here
                    for fam in ("operations", "intelligence", "security", "gear"):
                        await pg.evaluate("window.scrollTo({top:0,behavior:'instant'})"); await pg.wait_for_timeout(350)
                        a = pg.locator(("#trInline" if w <= 1000 else "#trStage") + f' a[href="#p-{fam}"] .hit'); await a.scroll_into_view_if_needed(); await (a.tap() if touch else a.click())
                        await pg.wait_for_timeout(1700)
                        top = await pg.evaluate(f"document.getElementById('p-{fam}').getBoundingClientRect().top")
                        check(f"{tag}: {fam} on the trident goes to its products", -h * .4 < top < h * .5, top)
                    for page in ("scheduler.html", "detail.html", "nexus.html", "perimeter.html", "guard.html", "gear.html#pen", "gear.html#bracelet"):
                        check(f"{tag}: a tile opens {page}", await pg.locator(f'.tile a[href="{page}"]').count() == 1)
                    r = pg.locator("#roles button", has_text="Detective"); await r.scroll_into_view_if_needed(); await r.click(); await pg.wait_for_timeout(200)
                    check(f"{tag}: picking a job changes the list", await pg.locator('#picks a[href="nexus.html"]').count() == 1)
                await pg.close()
            await c.close(); print(f"{name} {w}x{h}: {len(pages)} pages", flush=True)
        await b.close()
    print(f"{good} passed, {bad} failed"); sys.exit(1 if bad else 0)

asyncio.run(main())
