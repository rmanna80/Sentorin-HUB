import os
import asyncio, glob, os, sys
from playwright.async_api import async_playwright
from rechelp import INIT, Clips, tap, smooth, cut

OUT = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")), "assets", "media", "security")
URL = os.environ.get("SENTINEL_URL", "http://127.0.0.1:8766/")


async def login(pg):
    await pg.goto(URL, wait_until="networkidle")
    if await pg.get_by_label("Username").count():
        await pg.get_by_label("Username").fill("analyst")
        await pg.get_by_label("Password").first.fill("blackout-demo-2026")
        await pg.get_by_role("button", name="Sign in").click()
        await pg.wait_for_timeout(2000)


async def main(part):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        vdir = os.path.join(os.path.dirname(__file__), "raw", "sentinel-" + part)
        for f in glob.glob(vdir + "/*"):
            os.remove(f)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark",
                                  record_video_dir=vdir, record_video_size={"width": 1440, "height": 900})
        await ctx.add_init_script(INIT)
        pg = await ctx.new_page()
        c = Clips(); c.start()
        await login(pg)
        await pg.wait_for_timeout(800)
        if part == "scan":
            c.begin("scan")
            await pg.wait_for_timeout(600)
            await tap(pg, pg.get_by_role("link", name="New scan").first, mode="mouse")
            await pg.wait_for_timeout(900)
            dlg = pg.locator("[role=dialog]")
            full = dlg.get_by_text("Full", exact=True)
            if await full.count():
                await tap(pg, full.first, mode="mouse")
            await pg.wait_for_timeout(500)
            await tap(pg, dlg.get_by_role("button", name="Queue scan"), mode="mouse")
            await pg.wait_for_timeout(1500)
            for _ in range(60):
                await pg.wait_for_timeout(500)
                t = await pg.inner_text("body")
                if "Completed" in t:
                    break
            await pg.wait_for_timeout(1800)
            await smooth(pg, 420, 1600)
            await pg.wait_for_timeout(1200)
            await tap(pg, pg.get_by_role("link", name="Overview").first, mode="mouse")
            await pg.wait_for_timeout(2600)
            await smooth(pg, 560, 2200)
            await pg.wait_for_timeout(1800)
            c.end("scan")
        if part == "detect":
            async def page_tour(name, link, shot):
                c.begin(name)
                await tap(pg, pg.get_by_role("link", name=link).first, mode="mouse")
                await pg.wait_for_timeout(1800)
                row = pg.locator("table tbody tr")
                if await row.count() and await row.first.locator("a").count():
                    await tap(pg, row.first.locator("a").first, mode="mouse")
                    await pg.wait_for_timeout(2600)
                    await smooth(pg, 420, 1600)
                    await pg.wait_for_timeout(1400)
                    await pg.keyboard.press("Escape")
                    await pg.wait_for_timeout(400)
                c.end(name)
            await page_tour("findings", "Overview", "findings") if False else None
            c.begin("findings")
            await tap(pg, pg.get_by_role("link", name="All findings").first, mode="mouse")
            await pg.wait_for_timeout(1800)
            row = pg.locator("table tbody tr")
            if await row.count() and await row.first.locator("a").count():
                await tap(pg, row.first.locator("a").first, mode="mouse")
                await pg.wait_for_timeout(2200)
                await smooth(pg, 520, 1800)
                await pg.wait_for_timeout(1600)
            c.end("findings")
            await page_tour("threats", "Threat detection", "threats")
            c.begin("logs")
            await tap(pg, pg.get_by_role("link", name="Logs and events").first, mode="mouse")
            await pg.wait_for_timeout(1600)
            await smooth(pg, 640, 2600)
            await pg.wait_for_timeout(1500)
            c.end("logs")
        await ctx.close(); await b.close()
        raw = max(glob.glob(vdir + "/*.webm"), key=os.path.getsize)
        for name, (s, e) in c.marks.items():
            cut(raw, f"{OUT}/{name}.mp4", s, e, width=1440, crf=28)
            print(name, round(e - s, 1), "s")

asyncio.run(main(sys.argv[1]))
