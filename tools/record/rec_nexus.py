"""Records the Sentorin NEXUS clips from the real app, on its fictional demo case ("Lantern Quay").

In the SENTORIN-NEXUS folder (see its README): load the demo case with scripts/load_demo.py, then start the
API (port 8000) and the web app (port 3000). Then here:
    $env:NEXUS_PASSWORD = "the demo password load_demo.py printed"
    python tools/record/rec_nexus.py && python tools/record/make_tours.py nexus && python tools/record/make_small.py
"""
import asyncio, os, re
from playwright.async_api import async_playwright
from rechelp import INIT
from cast import Cast

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "media", "nexus")
RAW = os.path.join(HERE, "raw", "frames")
URL = os.environ.get("NEXUS_URL", "http://localhost:3000")
EMAIL = os.environ.get("NEXUS_EMAIL", "demo.investigator@nexus.demo")
SCROLLER = "(() => { let b = document.scrollingElement; document.querySelectorAll('main, main *').forEach(e => { if (e.scrollHeight > e.clientHeight + 40 && /auto|scroll/.test(getComputedStyle(e).overflowY) && e.clientHeight > 400 && b.scrollHeight <= b.clientHeight + 4) b = e; }); let m = document.querySelector('main'); while (m && b.scrollHeight <= b.clientHeight + 4) { if (m.scrollHeight > m.clientHeight + 40 && /auto|scroll/.test(getComputedStyle(m).overflowY)) b = m; m = m.parentElement; } return b; })()"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=4 / 3, color_scheme="dark")
        await ctx.add_init_script(INIT); pg = await ctx.new_page()
        wait = pg.wait_for_timeout

        async def click(loc, pause=650, after=900):
            loc = loc.first; await loc.scroll_into_view_if_needed(); bx = await loc.bounding_box()
            x, y = bx["x"] + min(bx["width"] / 2, 220), bx["y"] + bx["height"] / 2
            await pg.evaluate(f"window.__cursor({x},{y})"); await wait(pause)
            await pg.evaluate(f"window.__tap({x},{y})"); await loc.click(); await wait(after)

        async def glide(dy, ms=1500):
            await pg.evaluate(f"window.__smooth({dy},{ms},{SCROLLER})"); await wait(ms + 350)

        async def go(name):
            await click(pg.get_by_role("navigation", name="Primary").get_by_role("link", name=name, exact=True), 450, 1700)

        async def ready(path):      # off camera: start the next clip on a settled page, scrolled to the top
            await pg.goto(case + path); await wait(2600); await pg.evaluate("window.__cursor(760,430)"); await wait(700)

        await pg.goto(URL + "/login"); await pg.get_by_label("Email").fill(EMAIL); await pg.get_by_label("Password").fill(os.environ["NEXUS_PASSWORD"])
        await pg.get_by_role("button", name="Sign in").click(); await pg.get_by_role("heading", name="Command Center").wait_for()
        if not await pg.evaluate("document.documentElement.classList.contains('dark')"):
            await pg.get_by_role("switch", name="Dark").click()
        await pg.goto(URL + "/cases"); await pg.locator('main a[href^="/cases/"]').first.click(); await pg.wait_for_url("**/cases/*-*"); case = pg.url
        await wait(2500); await pg.evaluate("window.__cursor(760,430)"); await wait(600)
        cast = Cast(pg, os.path.join(RAW, "nexus")); await cast.start()

        cast.begin("overview"); await wait(1800); await glide(430); await wait(1200); cast.end("overview")

        await ready("/documents"); cast.begin("conflicts"); await wait(1200)
        await pg.evaluate("window.__cursor(520,290)"); await wait(1500); await pg.evaluate("window.__cursor(980,290)"); await wait(1500); await glide(260); await wait(1300); cast.end("conflicts")

        await ready("/findings"); cast.begin("findings"); await wait(900)
        art = pg.get_by_role("article").filter(has_text="Conflicting statements (color)")
        await click(art.get_by_role("button", name="Conflicting statements"), 700, 1800)
        await click(art.get_by_role("button", name=re.compile(r"^EV-0081\s*p")), 800, 3000)
        cast.end("findings")

        await ready("/timeline"); cast.begin("timeline"); await wait(1600); await glide(330); await wait(900); await glide(420); await wait(900); cast.end("timeline")

        await ready("/graph"); cast.begin("graph"); await wait(1500)
        bx = await pg.locator("main canvas").last.bounding_box(); x, y = bx["x"] + bx["width"] * .47, bx["y"] + bx["height"] * .3
        await pg.evaluate(f"window.__cursor({x},{y})"); await pg.mouse.move(x, y); await wait(700)
        for _ in range(26): await pg.mouse.wheel(0, -90); await wait(45)
        await wait(900); await pg.mouse.down()
        for k in range(24): await pg.mouse.move(x - k * 7, y + k * 5); await pg.evaluate(f"window.__cursor({x - k * 7},{y + k * 5})"); await wait(28)
        await pg.mouse.up(); await wait(1500)
        cast.end("graph")

        await ready("/hypotheses"); cast.begin("theory"); t = pg.get_by_label("Theory statement"); await click(t, 600, 200)
        await pg.keyboard.type("The rear door opened at 21:55. A white van was parked beside the loading dock gate.", delay=26); await wait(400)
        await click(pg.get_by_role("button", name="Add and review"), 600, 2800); await glide(240); await wait(1700); cast.end("theory")

        await ready("/assistant"); cast.begin("ask"); box = pg.get_by_role("main").get_by_label("Ask about this case").first; await click(box, 500, 200)
        await pg.keyboard.type("What color was the van parked beside the loading dock gate?", delay=32); await pg.keyboard.press("Enter"); await wait(3600)
        await click(box, 400, 150); await pg.keyboard.type("What color hat was the driver wearing?", delay=32); await pg.keyboard.press("Enter"); await wait(3000); cast.end("ask")

        await ready("/briefing"); cast.begin("briefing"); await wait(1500); await glide(380); await wait(1000); await glide(420); await wait(900); cast.end("briefing")

        await ready("/reports"); cast.begin("report"); await wait(700); await click(pg.get_by_role("button", name="Contradiction Report"), 500, 500) if await pg.get_by_role("button", name="Contradiction Report").count() else None
        await click(pg.get_by_role("button", name="Generate draft"), 700, 3400); cast.end("report")
        await wait(300); await cast.stop()
        for n in cast.order:
            print(n, f"{cast.render(n, os.path.join(OUT, n + '.mp4'), size=(1920, 1200), crf=25):.1f}s", flush=True)
        await b.close()

if __name__ == "__main__":
    asyncio.run(main())
