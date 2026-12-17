"""Makes three pictures from the site's own drawings: the Ink and Breakline tiles on the home page (assets/img/ink.jpg,
breakline.jpg) and the share image (assets/img/og.png). Run it again after changing the bracelet drawing or the trident's points.

    python tools/site/build.py && python tools/record/make_stills.py
"""
import asyncio, functools, http.server, os, threading
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IMG = os.path.join(ROOT, "assets", "img")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}/"
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        pg = await b.new_page(viewport={"width": 960, "height": 600})
        await pg.goto(base + "gear.html"); await pg.wait_for_timeout(600)
        await pg.evaluate("""() => {      // the pen
          const r = document.getElementById('penScene').getBoundingClientRect(); window.scrollTo({ top: r.top + scrollY + r.height * .86, behavior: 'instant' }); }""")
        await pg.wait_for_timeout(900)
        await pg.evaluate("""() => { const s = document.getElementById('penSvg').cloneNode(true), d = document.createElement('div');
          d.id = 'still'; d.style.cssText = 'position:fixed;inset:0;z-index:999;background:radial-gradient(60% 70% at 50% 45%,#14181a,#050606)';
          s.removeAttribute('id'); s.style.cssText = 'position:absolute;left:-6%;top:10%;width:112%;height:80%;opacity:1;filter:brightness(1.5)'; s.querySelectorAll('.pn-lbl').forEach(e => e.remove());
          s.querySelectorAll('.pn-part').forEach(e => e.classList.remove('dim', 'active')); d.append(s); document.body.append(d); }""")
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(IMG, "ink.jpg"), type="jpeg", quality=86)
        await pg.evaluate("document.getElementById('still').remove()")
        await pg.evaluate("""() => { const s = document.querySelector('#brScene svg.br-svg'), d = document.createElement('div');
          d.id = 'still'; d.style.cssText = 'position:fixed;inset:0;z-index:999;background:radial-gradient(60% 70% at 50% 45%,#14181a,#050606)';
          s.style.cssText = 'position:absolute;left:4%;top:6%;width:92%;height:88%;opacity:1;filter:brightness(1.9) contrast(1.05)'; d.append(s); document.body.append(d); }""")
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(IMG, "breakline.jpg"), type="jpeg", quality=86)
        og = await b.new_page(viewport={"width": 1200, "height": 630})
        await og.goto(base + "index.html"); await og.wait_for_timeout(2600)      # the trident has finished drawing
        await og.evaluate("""() => { const t = document.getElementById('trStage').cloneNode(true), d = document.createElement('div');
          d.style.cssText = 'position:fixed;inset:0;z-index:999'; d.className = 'grid-bg';
          const c = getComputedStyle(document.documentElement);
          d.innerHTML = `<div style="position:absolute;left:72px;top:84px"><div class="mark" style="font-size:48px;color:#f4f4f2;line-height:1.1">Sentorin</div>
            <h1 style="font-size:82px;line-height:.98;margin-top:34px">One<br>handle.<br>Four<br>points.</h1>
            <p style="margin:34px 0 0;font:500 15px/1 var(--f-mono);letter-spacing:.12em;color:#90979b;text-transform:uppercase">Operations · Intelligence · Security · Gear</p></div>`;
          t.id = 'ogT'; t.style.cssText = 'position:absolute;right:34px;top:20px;height:596px;width:auto;overflow:visible'; t.setAttribute('viewBox', '0 0 800 1060');
          t.querySelectorAll('.draw,.fade').forEach(e => { e.style.animation = 'none'; e.style.strokeDashoffset = 0; e.style.opacity = 1; });
          t.querySelectorAll('.tr-name').forEach(e => e.style.fontSize = '20px');
          t.querySelectorAll('.tine-a').forEach((a, i) => a.classList.toggle('on', i === 1)); d.append(t); document.body.append(d); }""")
        await og.wait_for_timeout(900)
        await og.screenshot(path=os.path.join(IMG, "og.png"))
        await b.close()

asyncio.run(main())
