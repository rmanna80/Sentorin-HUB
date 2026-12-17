"""Records the Sentorin Guard clips from the real add-on and station, on made-up data.

In the Sentorin-Guard folder, in two windows:
    python -m http.server 8123 --directory addon
    python station/station.py --demo --no-browser --port 8790
then here:
    python tools/record/rec_guard.py && python tools/record/make_tours.py guard
"""
import asyncio, os, sys
from playwright.async_api import async_playwright
from rechelp import INIT
from cast import Cast

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "media", "guard")
RAW = os.path.join(HERE, "raw", "frames")
ADDON = os.environ.get("GUARD_ADDON_URL", "http://127.0.0.1:8123/practice.html")
STATION = os.environ.get("GUARD_STATION_URL", "http://127.0.0.1:8790/")
CHROME = os.environ.get("CHROME_PATH") or None

# The pop-up and the bar open above the whole page, so the recorded cursor has to be lifted above it too.
LIFT = """(() => { window.SENTORIN_TEST = true; const up = id => { const d = document.getElementById(id); if (!d || !d.showPopover) return;
  if (!d.popover) { d.popover = 'manual'; Object.assign(d.style, {padding: 0, right: 'auto', bottom: 'auto', overflow: 'visible'}); if (id === '__cur') d.style.border = '0'; }
  if (d.matches(':popover-open')) d.hidePopover(); d.showPopover(); };
  const c = window.__cursor, t = window.__tap; window.__cursor = (x, y) => { c(x, y); up('__cur'); }; window.__tap = (x, y) => { t(x, y); up('__tap'); up('__cur'); }; })();"""


async def click(pg, loc, pause=650, after=700):
    loc = loc.first
    await loc.scroll_into_view_if_needed()
    b = await loc.bounding_box()
    x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    await pg.evaluate(f"window.__cursor({x},{y})"); await pg.wait_for_timeout(pause)
    await pg.evaluate(f"window.__tap({x},{y})"); await loc.click(); await pg.wait_for_timeout(after)


async def glide(pg, dy, ms=1300):
    await pg.evaluate(f"window.__smooth({dy},{ms})"); await pg.wait_for_timeout(ms + 250)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        ctx = await b.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1.5, color_scheme="dark")
        await ctx.add_init_script(INIT); await ctx.add_init_script(LIFT)
        pg = await ctx.new_page(); box = pg.locator("sentorin-guard dialog, sentorin-guard .bar")

        async def fresh():
            await pg.goto(ADDON); await pg.wait_for_timeout(500); await pg.evaluate("window.scrollTo(0,150);window.__cursor(900,560)"); await pg.wait_for_timeout(500)
        cast = Cast(pg, os.path.join(RAW, "guard")); await fresh(); await cast.start()

        cast.begin("block"); await click(pg, pg.locator("#box"), 400, 200)
        await pg.keyboard.type("Clean up this report for case 24-1187, victim John Smith, born March 3rd, 1980.", delay=34); await pg.wait_for_timeout(500)
        await click(pg, pg.get_by_role("button", name="Send", exact=True), 500, 3000); cast.end("block")
        cast.begin("takeout"); await pg.wait_for_timeout(500); await click(pg, box.get_by_text("Remove them for me"), 700, 2300)
        await click(pg, pg.get_by_role("button", name="Send", exact=True), 600, 1900); cast.end("takeout")

        await fresh(); cast.begin("warn"); await click(pg, pg.locator("#box"), 400, 200)
        await pg.keyboard.type("Write a thank you letter to John Smith for helping at the parade.", delay=34); await pg.wait_for_timeout(400)
        await click(pg, pg.get_by_role("button", name="Send", exact=True), 500, 2600); await click(pg, box.get_by_text("Send anyway"), 700, 1400); await glide(pg, 200, 900); await pg.wait_for_timeout(1500); cast.end("warn")

        await pg.goto(STATION); await pg.fill("#name", "Chief Monroe"); await pg.fill("#pw", "demo-password"); await pg.click("button[type=submit]"); await pg.wait_for_selector("tbody tr"); await pg.evaluate("window.__cursor(1000,620)"); await pg.wait_for_timeout(700)
        cast.begin("look"); await pg.wait_for_timeout(2200); await click(pg, pg.get_by_role("button", name="Mark reviewed"), 800, 2000); cast.end("look")

        cast.begin("rules"); await click(pg, pg.locator("nav a", has_text="Rules"), 500, 1500); await glide(pg, 420, 1300)
        row = pg.locator(".rule", has_text="People\u2019s names"); await click(pg, row.locator("label", has_text="Block"), 700, 1300); await click(pg, row.locator("label", has_text="Warn"), 600, 900)
        await click(pg, pg.locator("#rn"), 600, 150); await pg.keyboard.type("Informant numbers", delay=40); await click(pg, pg.locator("#rv"), 400, 150); await pg.keyboard.type("CI-0042", delay=60)
        await click(pg, pg.get_by_role("button", name="Add rule"), 500, 1000); await click(pg, pg.get_by_role("button", name="Save rules"), 600, 2000); cast.end("rules")

        cast.begin("month"); await pg.evaluate("window.scrollTo(0,0)"); await click(pg, pg.locator("nav a", has_text="Monthly summary"), 500, 2200); await glide(pg, 560, 1600); await pg.wait_for_timeout(1500); cast.end("month")
        cast.begin("log"); await pg.evaluate("window.scrollTo(0,0)"); await click(pg, pg.locator("nav a").filter(has_text="Activity log"), 500, 1700); await click(pg, pg.get_by_role("button", name="Check for tampering"), 700, 2600); cast.end("log")
        await pg.wait_for_timeout(300); await cast.stop()
        for n in cast.order:
            print(n, f"{cast.render(n, os.path.join(OUT, n + '.mp4'), size=(1920, 1200), crf=25):.1f}s")
        await b.close()

if __name__ == "__main__":
    asyncio.run(main())
