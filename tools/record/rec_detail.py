import os
import asyncio, glob, os, re, sys
from playwright.async_api import async_playwright
from rechelp import INIT, Clips, tap, click_xy, smooth, cut
import town

OUT = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")), "assets", "media", "detail")
URL = os.environ.get("DETAIL_URL", "http://127.0.0.1:8100/")
TILE = re.compile(r"/(\d+)/(\d+)/(\d+)(?:@2x)?\.png")


async def serve_tile(route):
    m = TILE.search(route.request.url)
    if not m:
        return await route.fulfill(status=404, body=b"")
    z, x, y = map(int, m.groups())
    await route.fulfill(body=town.tile(z, x, y), content_type="image/png")


async def px(pg, x_m, y_m):
    la, lo = town.ll(x_m, y_m)
    p = await pg.evaluate(f"(() => {{ const p = detailMap.latLngToContainerPoint([{la}, {lo}]); return [p.x, p.y]; }})()")
    box = await pg.locator("#map").bounding_box()
    return box["x"] + p[0], box["y"] + p[1]


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        vdir = os.path.join(os.path.dirname(__file__), "raw", "detail")
        for f in glob.glob(vdir + "/*"):
            os.remove(f)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1,
                                  record_video_dir=vdir, record_video_size={"width": 1440, "height": 900})
        await ctx.add_init_script(INIT)
        await ctx.route("**/tile.openstreetmap.org/**", serve_tile)
        await ctx.route("**/basemaps.cartocdn.com/**", serve_tile)
        pg = await ctx.new_page()
        c = Clips(); c.start()
        await pg.goto(URL, wait_until="domcontentloaded")
        await pg.wait_for_selector("#featureList .muted")
        await pg.wait_for_timeout(800)

        # 1. Find the town, draw the parade route
        c.begin("route")
        await pg.wait_for_timeout(500)
        await tap(pg, pg.locator("#searchInput"), mode="mouse")
        await pg.locator("#searchInput").press_sequentially("Riverton", delay=90)
        await pg.keyboard.press("Enter")
        await pg.wait_for_selector("#searchResults button[data-i]")
        await pg.wait_for_timeout(500)
        await tap(pg, pg.locator("#searchResults button[data-i]").first, mode="mouse")
        await pg.wait_for_timeout(1300)
        la, lo = town.ll(-260, 60)
        await pg.evaluate(f"detailMap.flyTo([{la}, {lo}], 16, {{duration: 1.2}})")
        await pg.wait_for_timeout(1600)
        await tap(pg, pg.locator('button[data-tool="route"]'), mode="mouse")
        pts = [(-820, 0), (-460, 0), (-100, 0), (180, 0), (180, 150), (180, 270)]
        for x_m, y_m in pts:
            x, y = await px(pg, x_m, y_m)
            await click_xy(pg, x, y)
            await pg.wait_for_timeout(260)
        x, y = await px(pg, *pts[-1])
        await click_xy(pg, x, y)
        await pg.wait_for_selector(".feature .kind:text('Route')")
        await pg.wait_for_timeout(1800)
        c.end("route")

        # 2. When and what
        c.begin("event")
        await tap(pg, pg.locator('input[name="name"]'), mode="mouse")
        await pg.locator('input[name="name"]').press_sequentially("Holiday Lights Parade", delay=55)
        await pg.fill('input[name="date"]', "2026-12-12")
        await pg.fill('input[name="start_time"]', "17:30")
        await pg.fill('input[name="end_time"]', "19:30")
        await pg.wait_for_timeout(300)
        await tap(pg, pg.locator('input[name="expected_attendance"]'), mode="mouse")
        await pg.locator('input[name="expected_attendance"]').press_sequentially("6000", delay=90)
        alc = pg.locator('input[name="alcohol"]')
        if await alc.count():
            await tap(pg, alc.first, mode="mouse")
        await pg.wait_for_timeout(600)
        await pg.locator("#placesInfo").scroll_into_view_if_needed()
        await pg.wait_for_timeout(2200)
        c.end("event")

        # 3. Calculate
        c.begin("calculate")
        await tap(pg, pg.locator("#btnCalc"), mode="mouse")
        await pg.wait_for_selector("#result .big", timeout=60000)
        await pg.wait_for_timeout(1200)
        la, lo = town.ll(-300, 90)
        await pg.evaluate(f"detailMap.flyTo([{la}, {lo}], 17, {{duration: 1.0}})")
        await pg.wait_for_timeout(1300)
        await tap(pg, pg.locator("#reachToggle"), mode="mouse")
        await pg.wait_for_timeout(1500)
        await pg.locator("#resultBlock").scroll_into_view_if_needed()
        await pg.wait_for_timeout(900)
        posts = pg.locator("#result .posts li")
        if await posts.count() > 2:
            await tap(pg, posts.nth(2), mode="mouse")
            await pg.wait_for_timeout(2200)
        c.end("calculate")

        # 4. Save, approve, hand to Scheduler (repo's mock Muster fills it)
        c.begin("approve")
        await tap(pg, pg.locator("#btnSave"), mode="mouse")
        await pg.wait_for_timeout(1200)
        await pg.locator("#approveBlock").scroll_into_view_if_needed()
        await pg.wait_for_timeout(600)
        await tap(pg, pg.locator("#approvedBy"), mode="mouse")
        await pg.locator("#approvedBy").press_sequentially("Lt. R. Okafor", delay=60)
        await tap(pg, pg.locator("#btnApprove"), mode="mouse")
        await pg.wait_for_function("document.querySelector('#statusChip').textContent.includes('Approved')")
        await pg.wait_for_timeout(3600)
        try:
            await pg.wait_for_selector("#approveBody .fill", timeout=6000)
        except Exception:
            pass
        await pg.locator("#approveBlock").scroll_into_view_if_needed()
        await pg.wait_for_timeout(2000)
        c.end("approve")
        await ctx.close(); await b.close()
        raw = max(glob.glob(vdir + "/*.webm"), key=os.path.getsize)
        for name, (s, e) in c.marks.items():
            cut(raw, f"{OUT}/{name}.mp4", s, e, width=1440, crf=28)
            print(name, round(e - s, 1), "s")

asyncio.run(main())
