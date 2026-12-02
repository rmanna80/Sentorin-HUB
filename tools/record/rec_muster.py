import asyncio, sys
from playwright.async_api import async_playwright
from rechelp import INIT, smooth
from cast import Cast
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(HERE, "raw")                      # frames and check screenshots (not committed)
CHROME = os.environ.get("CHROME_PATH") or None


OUT = os.path.join(ROOT, "assets", "media", "scheduler")
URL = os.environ.get("MUSTER_URL", "http://127.0.0.1:8000/")


async def T(pg, loc, label, pause=420):
    try:
        l = loc.first
        await l.scroll_into_view_if_needed(timeout=3000)
        box = await l.bounding_box()
        if box:
            await pg.evaluate(f"window.__tap({box['x'] + box['width'] / 2},{box['y'] + box['height'] / 2})")
        await pg.wait_for_timeout(pause)
        await l.click(timeout=3000)
        return True
    except Exception as e:
        print("MISS", label, str(e).split("\n")[0][:90])
        return False


async def close(pg):
    btn = pg.locator("aside[role=dialog] button[aria-label*='lose'], [role=dialog] button[aria-label*='lose']")
    if await btn.count():
        await T(pg, btn, "close", 250)
    else:
        await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(500)


async def dismiss(pg):
    await pg.evaluate("document.querySelectorAll('.toast-close').forEach(b => b.click())")


async def home(pg):
    await pg.keyboard.press("Escape")
    b = pg.get_by_role("button", name="Home")
    if await b.count():
        try:
            await b.first.click(timeout=2000)
        except Exception:
            pass
    await pg.wait_for_timeout(700)
    await pg.evaluate("window.scrollTo(0,0)")
    await dismiss(pg)
    await pg.wait_for_timeout(300)


async def signin(pg, user):
    await pg.goto(URL, wait_until="networkidle")
    await pg.get_by_label("Username or email").fill(user)
    await pg.get_by_label("Password", exact=True).fill("Demo!2026")
    await pg.get_by_role("button", name="Sign in").click()
    await pg.wait_for_timeout(2600)
    await dismiss(pg)
    await pg.wait_for_timeout(400)


async def open_screen(pg, name):
    await T(pg, pg.get_by_role("button", name=name), name)
    await pg.wait_for_timeout(1300)


async def sergeant(pg, c):
    c.begin("home")
    await pg.wait_for_timeout(1200)
    await smooth(pg, 800, 2800); await pg.wait_for_timeout(1000)
    await smooth(pg, -800, 2000); await pg.wait_for_timeout(800)
    c.end("home")

    c.begin("calendar")
    await open_screen(pg, "Calendar")
    await T(pg, pg.locator("button[aria-label^='Friday 4 December']"), "day 4")
    await pg.wait_for_timeout(900)
    await smooth(pg, 560, 1800); await pg.wait_for_timeout(900)
    await T(pg, pg.locator("main button").filter(has_text="0700"), "shift")
    await pg.wait_for_timeout(2600)
    await close(pg)
    await pg.wait_for_timeout(500)
    c.end("calendar")
    await home(pg)

    c.begin("overtime")
    await open_screen(pg, "Overtime list")
    await smooth(pg, 700, 2600); await pg.wait_for_timeout(900)
    await smooth(pg, 700, 2400); await pg.wait_for_timeout(1400)
    c.end("overtime")
    await home(pg)

    c.begin("tasks")
    await open_screen(pg, "Activity sheet")
    if await T(pg, pg.get_by_role("button", name="Give a task"), "give task"):
        await pg.wait_for_timeout(800)
        inp = pg.locator("input[placeholder*='Business']")
        if await inp.count():
            await inp.first.press_sequentially("Extra patrol, school zone 0730", delay=45)
        await pg.wait_for_timeout(900)
        await T(pg, pg.get_by_role("button", name="Give the task"), "task submit")
        await pg.wait_for_timeout(1500)
    await smooth(pg, 700, 2000); await pg.wait_for_timeout(500)
    if await T(pg, pg.get_by_role("button", name="Open"), "open report"):
        await pg.wait_for_timeout(1600)
        await smooth(pg, 500, 1600); await pg.wait_for_timeout(700)
        await T(pg, pg.get_by_role("button", name="Close"), "close report")
    await pg.wait_for_timeout(600)
    c.end("tasks")
    await home(pg)

    c.begin("vehicles")
    await open_screen(pg, "Vehicle / maintenance")
    await smooth(pg, 380, 1400); await pg.wait_for_timeout(500)
    if await T(pg, pg.get_by_role("button", name="Take"), "take car"):
        await pg.wait_for_timeout(1200)
        oks = pg.get_by_text("OK", exact=True)
        for i in range(min(3, await oks.count())):
            await T(pg, oks.nth(i), "ok", 250)
            await pg.wait_for_timeout(350)
        await smooth(pg, 420, 1600); await pg.wait_for_timeout(1200)
        await close(pg)
    c.end("vehicles")
    await home(pg)

    c.begin("uniform")
    await open_screen(pg, "Uniform")
    await smooth(pg, 520, 1800); await pg.wait_for_timeout(700)
    await T(pg, pg.get_by_role("button", name="Ordered"), "ordered")
    await pg.wait_for_timeout(1500)
    await smooth(pg, 400, 1500); await pg.wait_for_timeout(1000)
    c.end("uniform")
    await home(pg)

    c.begin("training")
    await open_screen(pg, "Training")
    await smooth(pg, 300, 1200)
    await T(pg, pg.get_by_role("button", name="Book 12"), "book")
    await pg.wait_for_timeout(1300)
    await smooth(pg, 600, 2200); await pg.wait_for_timeout(1300)
    c.end("training")
    await home(pg)

    c.begin("rotations")
    await open_screen(pg, "Rotations")
    try:
        sel = pg.locator("select[data-testid=pattern]")
        await T(pg, sel, "pattern", 300)
        await sel.select_option(label="Pitman 2-2-3 (14 days)")
    except Exception:
        print("MISS pitman select")
    await pg.wait_for_timeout(1200)
    await smooth(pg, 500, 1800)
    await T(pg, pg.get_by_role("button", name="Preview"), "preview")
    await pg.wait_for_timeout(1300)
    await smooth(pg, 650, 2200); await pg.wait_for_timeout(1400)
    c.end("rotations")
    await home(pg)

    c.begin("leave")
    await open_screen(pg, "Leave")
    await smooth(pg, 520, 2200); await pg.wait_for_timeout(800)
    await smooth(pg, 600, 2200); await pg.wait_for_timeout(1000)
    c.end("leave")
    await home(pg)

    c.begin("rules")
    await open_screen(pg, "Agency rules")
    await smooth(pg, 650, 2600); await pg.wait_for_timeout(900)
    await smooth(pg, 650, 2600); await pg.wait_for_timeout(1100)
    c.end("rules")
    await home(pg)

    c.begin("policy")
    await open_screen(pg, "Policy & procedure")
    find = pg.locator(".policy-find input")
    if await T(pg, find, "find"):
        try:
            await find.first.press_sequentially("uniform", delay=110)
            await pg.wait_for_timeout(1800)
            await find.first.fill("")
        except Exception as e:
            print("MISS find type")
        await pg.wait_for_timeout(900)
    await T(pg, pg.get_by_role("button", name="Post a document"), "post doc")
    await pg.wait_for_timeout(1800)
    await close(pg)
    c.end("policy")
    await home(pg)

    c.begin("mailbox")
    await pg.wait_for_timeout(400)
    await T(pg, pg.locator("button[aria-label^='Mailbox']"), "mailbox")
    await pg.wait_for_timeout(1800)
    await T(pg, pg.get_by_text("Messages", exact=True), "messages")
    await pg.wait_for_timeout(1700)
    await T(pg, pg.get_by_text("Alerts", exact=False), "alerts", 300)
    await pg.wait_for_timeout(1200)
    await close(pg)
    c.end("mailbox")
    await home(pg)

    c.begin("devices")
    await smooth(pg, 900, 1200)
    await open_screen(pg, "Devices")
    await smooth(pg, 400, 1500); await pg.wait_for_timeout(900)
    await T(pg, pg.get_by_text("Activity", exact=True), "activity")
    await pg.wait_for_timeout(1800)
    c.end("devices")


async def officer(pg, c, ctx):
    c.begin("schedule")
    await open_screen(pg, "Schedule")
    if await T(pg, pg.locator("main button").filter(has_text="Wednesday 2 December"), "next shift"):
        await pg.wait_for_timeout(2200)
        await close(pg)
    await T(pg, pg.get_by_role("button", name="Trade"), "trade")
    await pg.wait_for_timeout(2200)
    await close(pg)
    await smooth(pg, 700, 2400); await pg.wait_for_timeout(1200)
    c.end("schedule")
    await home(pg)

    c.begin("offline")
    await pg.wait_for_timeout(600)
    await ctx.set_offline(True)
    await pg.wait_for_timeout(1600)
    await open_screen(pg, "Schedule")
    await T(pg, pg.get_by_role("button", name="Time off"), "time off")
    await pg.wait_for_timeout(900)
    d = pg.locator("input[type=date]")
    await d.nth(0).fill("2026-12-23"); await pg.wait_for_timeout(300)
    await d.nth(1).fill("2026-12-24"); await pg.wait_for_timeout(1500)
    await T(pg, pg.get_by_role("button", name="Send request"), "send")
    await pg.wait_for_timeout(3200)
    await close(pg)
    await pg.evaluate("window.scrollTo(0,0)")
    await pg.wait_for_timeout(700)
    await ctx.set_offline(False)
    await pg.wait_for_timeout(700)
    await T(pg, pg.get_by_role("button", name="Sync now"), "sync")
    await pg.wait_for_timeout(2400)
    c.end("offline")


async def session(p, user, fn):
    b = await p.chromium.launch(executable_path=CHROME)
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                              has_touch=True, color_scheme="dark")
    await ctx.add_init_script(INIT)
    pg = await ctx.new_page()
    await signin(pg, user)
    c = Cast(pg, f"{RAW}/frames/{user}", max_w=780, max_h=1688)
    await c.start()
    await pg.wait_for_timeout(500)
    if fn is officer:
        await fn(pg, c, ctx)
    else:
        await fn(pg, c)
    await pg.wait_for_timeout(400)
    await c.stop()
    for name in c.order:
        d = c.render(name, f"{OUT}/{name}.mp4", width=780, crf=24)
        print(name, round(d, 1), "s")
    await b.close()


async def main():
    async with async_playwright() as p:
        if "officer" not in sys.argv:
            await session(p, "sgt.reyes", sergeant)
        if "sergeant" not in sys.argv:
            await session(p, "ofc.bennett", officer)

asyncio.run(main())
