import asyncio, re
from playwright.async_api import async_playwright
from rechelp import INIT
from cast import Cast
import town
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(HERE, "raw")                      # frames and check screenshots (not committed)
CHROME = os.environ.get("CHROME_PATH") or None


OUT = os.path.join(ROOT, "assets", "media", "detail")
URL = os.environ.get("DETAIL_URL", "http://127.0.0.1:8100/")
TILE = re.compile(r"/(\d+)/(\d+)/(\d+)(?:@2x)?\.png")


async def serve_tile(route):
    m = TILE.search(route.request.url)
    if not m:
        return await route.fulfill(status=404, body=b"")
    z, x, y = map(int, m.groups())
    await route.fulfill(body=town.tile(z, x, y), content_type="image/png")


async def C(pg, loc, label, pause=480):
    """Move the visible cursor to an element and click it. Never fatal."""
    try:
        l = loc.first
        await l.scroll_into_view_if_needed(timeout=3000)
        box = await l.bounding_box()
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        await pg.evaluate(f"window.__cursor({x},{y})")
        await pg.wait_for_timeout(pause)
        await pg.evaluate(f"window.__tap({x},{y})")
        await l.click(timeout=3000)
        return True
    except Exception as e:
        print("MISS", label, str(e).split("\n")[0][:100])
        return False


async def at(pg, x_m, y_m):
    la, lo = town.ll(x_m, y_m)
    p = await pg.evaluate(f"(() => {{ const p = detailMap.latLngToContainerPoint([{la}, {lo}]); return [p.x, p.y]; }})()")
    box = await pg.locator("#map").bounding_box()
    return box["x"] + p[0], box["y"] + p[1]


async def mapclick(pg, x_m, y_m, pause=380):
    x, y = await at(pg, x_m, y_m)
    await pg.evaluate(f"window.__cursor({x},{y})")
    await pg.wait_for_timeout(pause)
    await pg.evaluate(f"window.__tap({x},{y})")
    await pg.mouse.click(x, y)


async def fly(pg, x_m, y_m, z, dur=1.1):
    la, lo = town.ll(x_m, y_m)
    await pg.evaluate(f"detailMap.flyTo([{la}, {lo}], {z}, {{duration: {dur}}})")
    await pg.wait_for_timeout(int(dur * 1000) + 300)


async def typ(pg, sel, text, delay=55):
    try:
        await C(pg, pg.locator(sel), sel, 300)
        await pg.locator(sel).first.fill("")
        await pg.locator(sel).first.press_sequentially(text, delay=delay)
    except Exception as e:
        print("MISS type", sel)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        await ctx.add_init_script(INIT)
        await ctx.route("**/tile.openstreetmap.org/**", serve_tile)
        await ctx.route("**/basemaps.cartocdn.com/**", serve_tile)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded")
        await pg.wait_for_timeout(1500)
        await pg.evaluate("window.print = () => {}")
        la, lo = town.ll(0, 0)
        await pg.evaluate(f"detailMap.setView([{la + 3}, {lo - 4}], 6)")
        await pg.wait_for_timeout(900)
        c = Cast(pg, RAW + "/frames/detail", max_w=1920, max_h=1200)
        await c.start()
        await pg.wait_for_timeout(500)

        c.begin("find")
        await typ(pg, "#searchInput", "Riverton", 95)
        await pg.keyboard.press("Enter")
        try:
            await pg.wait_for_selector("#searchResults button[data-i]", timeout=5000)
        except Exception:
            print("MISS search results")
        await pg.wait_for_timeout(700)
        await C(pg, pg.locator("#searchResults button[data-i]"), "result")
        await pg.wait_for_timeout(1800)
        await fly(pg, -300, 80, 16, 1.2)
        await pg.wait_for_timeout(600)
        c.end("find")

        c.begin("route")
        await C(pg, pg.locator('button[data-tool="route"]'), "route tool")
        pts = [(-820, 0), (-460, 0), (-100, 0), (180, 0), (180, 150), (180, 270)]
        for x_m, y_m in pts:
            await mapclick(pg, x_m, y_m)
            await pg.wait_for_timeout(240)
        await mapclick(pg, *pts[-1])
        await pg.wait_for_timeout(1800)
        c.end("route")

        c.begin("area")
        await fly(pg, 300, 140, 16, 0.8)
        await C(pg, pg.locator('button[data-tool="area"]'), "area tool")
        poly = [(390, 165), (700, 165), (700, 285), (390, 285)]
        for x_m, y_m in poly:
            await mapclick(pg, x_m, y_m)
            await pg.wait_for_timeout(260)
        await mapclick(pg, *poly[0])
        await pg.wait_for_timeout(1600)
        c.end("area")

        c.begin("posts")
        await fly(pg, -300, 60, 16, 0.8)
        await C(pg, pg.locator('button[data-tool="post"]'), "post tool")
        await mapclick(pg, -100, 40)
        await pg.wait_for_timeout(700)
        card = pg.locator("#featureList .feature").last
        await C(pg, card.locator('input[data-prop="name"]'), "post name", 300)
        await card.locator('input[data-prop="name"]').press_sequentially("Command post", delay=55)
        await C(pg, card.locator('select[data-prop="post_type"]'), "post type", 300)
        await card.locator('select[data-prop="post_type"]').select_option("command_post")
        await pg.wait_for_timeout(400)
        await C(pg, card.locator('input[data-prop="officers"]'), "officers", 300)
        await card.locator('input[data-prop="officers"]').fill("2")
        await card.locator('input[data-prop="officers"]').dispatch_event("input")
        await pg.wait_for_timeout(700)
        await C(pg, pg.locator('button[data-tool="hotspot"]'), "hotspot tool")
        await mapclick(pg, 20, -40)
        await pg.wait_for_timeout(700)
        card = pg.locator("#featureList .feature").last
        await C(pg, card.locator('input[data-prop="name"]'), "hot name", 300)
        await card.locator('input[data-prop="name"]').fill("")
        await card.locator('input[data-prop="name"]').press_sequentially("Theatre let-out", delay=55)
        await C(pg, card.locator('select[data-prop="weight"]'), "weight", 300)
        await card.locator('select[data-prop="weight"]').select_option("4")
        await pg.wait_for_timeout(1400)
        c.end("posts")

        c.begin("details")
        await pg.evaluate("document.querySelector('#eventForm').scrollIntoView({behavior:'smooth', block:'start'})")
        await pg.wait_for_timeout(700)
        await typ(pg, 'input[name="name"]', "New Year's Eve Parade", 50)
        try:
            await pg.select_option("#eventType", "parade")
        except Exception:
            print("MISS type")
        await pg.fill('input[name="date"]', "2026-12-31")
        await pg.fill('input[name="start_time"]', "18:00")
        await pg.fill('input[name="end_time"]', "21:00")
        await pg.wait_for_timeout(500)
        await typ(pg, 'input[name="expected_attendance"]', "6000", 90)
        for sel, val in (('select[name="threat_level"]', "elevated"), ('select[name="weather"]', "cold")):
            try:
                await C(pg, pg.locator(sel), sel, 300)
                await pg.select_option(sel, val)
                await pg.wait_for_timeout(450)
            except Exception:
                print("MISS", sel)
        await C(pg, pg.locator('input[name="alcohol"]'), "alcohol")
        await pg.wait_for_timeout(600)
        try:
            await pg.locator("#dayInfo").scroll_into_view_if_needed()
        except Exception:
            pass
        await pg.wait_for_timeout(1800)
        c.end("details")

        c.begin("places")
        await pg.locator("#placesInfo").scroll_into_view_if_needed()
        await pg.wait_for_timeout(1200)
        row = pg.locator("#placesList li", has_text="The Rail Yard")
        await C(pg, row.locator("input[type=checkbox]"), "untick")
        await pg.wait_for_timeout(700)
        if await C(pg, pg.locator("#placesList li", has_text="Night Owl").locator("[data-edit]"), "edit"):
            await pg.wait_for_timeout(700)
            try:
                await pg.select_option("#placeEditor select[name='category']", "closed")
                await pg.wait_for_timeout(700)
                await C(pg, pg.locator("#placeEditor button[type='submit']"), "save place")
            except Exception:
                print("MISS closed")
        await pg.wait_for_timeout(700)
        if await C(pg, pg.locator("#btnAddPlace"), "add place"):
            await pg.wait_for_timeout(500)
            await mapclick(pg, -300, -40)
            try:
                await pg.wait_for_selector("#placeEditor form", timeout=4000)
                await typ(pg, "#placeEditor input[name='name']", "The Brass Tap", 60)
                await pg.select_option("#placeEditor select[name='category']", "bar")
                await pg.wait_for_timeout(500)
                await C(pg, pg.locator("#placeEditor button[type='submit']"), "save new place")
            except Exception:
                print("MISS add place form")
        await pg.wait_for_timeout(1500)
        c.end("places")

        c.begin("calculate")
        await C(pg, pg.locator("#btnCalc"), "calc")
        try:
            await pg.wait_for_selector("#result .big", timeout=60000)
        except Exception:
            print("MISS result")
        await pg.wait_for_timeout(1500)
        await fly(pg, -330, 90, 17, 1.0)
        await C(pg, pg.locator("#reachToggle"), "reach")
        await pg.wait_for_timeout(1500)
        await pg.locator("#resultBlock").scroll_into_view_if_needed()
        await pg.wait_for_timeout(1800)
        c.end("calculate")

        c.begin("reasons")
        for _ in range(4):
            await pg.evaluate("document.querySelector('#panel').scrollBy({top: 380, behavior: 'smooth'})")
            await pg.wait_for_timeout(1500)
        c.end("reasons")

        c.begin("keep")
        posts = pg.locator("#result .posts li", has_text="Foot post")
        if await C(pg, posts, "foot post"):
            await pg.wait_for_timeout(1500)
            if await C(pg, pg.locator(".leaflet-popup-content .keep"), "keep"):
                await pg.wait_for_timeout(1000)
                await C(pg, pg.locator("#btnCalc"), "recalc")
                await pg.wait_for_timeout(2600)
        c.end("keep")

        c.begin("save")
        await typ(pg, "#planName", "New Year's Eve Parade 2026", 45)
        await C(pg, pg.locator("#btnSave"), "save")
        await pg.wait_for_timeout(1600)
        if await C(pg, pg.locator("#btnPlans"), "plans"):
            await pg.wait_for_timeout(2400)
            cl = pg.locator("#dlgPlans [data-close]")
            if not await C(pg, cl, "close plans"):
                await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(700)
        c.end("save")

        c.begin("approve")
        try:
            await pg.locator("#approveBlock").scroll_into_view_if_needed()
        except Exception:
            pass
        await typ(pg, "#approvedBy", "Lt. R. Okafor", 55)
        await C(pg, pg.locator("#btnApprove"), "approve")
        await pg.wait_for_timeout(4200)
        await pg.locator("#approveBlock").scroll_into_view_if_needed()
        await pg.wait_for_timeout(800)
        if await C(pg, pg.locator("#btnPayload"), "payload"):
            await pg.wait_for_timeout(2600)
            await pg.evaluate("document.querySelector('#payloadView')?.scrollBy({top: 400, behavior: 'smooth'})")
            await pg.wait_for_timeout(1500)
            cl = pg.locator("#dlgPayload [data-close]")
            if not await C(pg, cl, "close payload"):
                await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(800)
        c.end("approve")

        c.begin("settings")
        if await C(pg, pg.locator("#btnSettings"), "settings"):
            await pg.wait_for_timeout(1500)
            await pg.evaluate("document.querySelector('#dlgSettings').scrollBy({top: 600, behavior: 'smooth'})")
            await pg.wait_for_timeout(1800)
            await pg.evaluate("document.querySelector('#dlgSettings').scrollBy({top: 700, behavior: 'smooth'})")
            await pg.wait_for_timeout(1800)
            cl = pg.locator("#dlgSettings [data-close]")
            if not await C(pg, cl, "close settings"):
                await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(700)
        c.end("settings")

        c.begin("print")
        await C(pg, pg.locator("#btnPrint"), "print")
        await pg.emulate_media(media="print")
        await pg.wait_for_timeout(600)
        await pg.evaluate("window.scrollTo({top: 0})")
        await pg.wait_for_timeout(1800)
        for _ in range(3):
            await pg.evaluate("window.scrollBy({top: 600, behavior: 'smooth'})")
            await pg.wait_for_timeout(1500)
        await pg.emulate_media(media="screen")
        await pg.wait_for_timeout(600)
        c.end("print")

        await c.stop()
        await pg.screenshot(path=RAW + "/d2_end.png")
        for name in c.order:
            d = c.render(name, f"{OUT}/{name}.mp4", width=1920, crf=26)
            print(name, round(d, 1), "s")
        await b.close()

asyncio.run(main())
