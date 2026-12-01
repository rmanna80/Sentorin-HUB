import os
import asyncio, glob, os
from playwright.async_api import async_playwright
from rechelp import INIT, Clips, tap, smooth, cut

OUT = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")), "assets", "media", "scheduler")
URL = os.environ.get("MUSTER_URL", "http://127.0.0.1:8000/")


async def signin(pg, user):
    await pg.goto(URL, wait_until="networkidle")
    await pg.get_by_label("Username or email").fill(user)
    await pg.get_by_label("Password", exact=True).fill("Demo!2026")
    await pg.get_by_role("button", name="Sign in").click()
    await pg.wait_for_timeout(2500)
    close = pg.locator("button[aria-label*='ismiss'], button[aria-label*='lose']")
    for i in range(await close.count()):
        try:
            await close.nth(i).click(timeout=800)
        except Exception:
            pass


async def home(pg):
    btn = pg.get_by_role("button", name="Home")
    if await btn.count():
        await tap(pg, btn.first)
    else:
        await pg.go_back()
    await pg.wait_for_timeout(700)


async def session(p, user, plan):
    b = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
    vdir = os.path.join(os.path.dirname(__file__), "raw", user)
    for f in glob.glob(vdir + "/*"):
        os.remove(f)
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                              has_touch=True, color_scheme="dark",
                              record_video_dir=vdir, record_video_size={"width": 780, "height": 1688})
    await ctx.add_init_script(INIT)
    pg = await ctx.new_page()
    clips = Clips(); clips.start()
    await signin(pg, user)
    await plan(pg, ctx, clips)
    await ctx.close(); await b.close()
    raw = max(glob.glob(vdir + "/*.webm"), key=os.path.getsize)
    for name, (s, e) in clips.marks.items():
        cut(raw, f"{OUT}/{name}.mp4", s, e, width=780, crf=27)
        print(name, round(e - s, 1), "s")


async def sergeant(pg, ctx, c):
    # 1. Home: the big buttons, supervisor tools underneath
    c.begin("home")
    await pg.wait_for_timeout(900)
    await smooth(pg, 760, 2600); await pg.wait_for_timeout(900)
    await smooth(pg, -760, 1800); await pg.wait_for_timeout(700)
    c.end("home")
    # 2. Calendar
    c.begin("calendar")
    await tap(pg, pg.get_by_role("button", name="Calendar").first)
    await pg.wait_for_timeout(1400)
    await tap(pg, pg.locator("button[aria-label^='Friday 4 December']").first)
    await pg.wait_for_timeout(1200)
    await smooth(pg, 640, 2000); await pg.wait_for_timeout(1500)
    await tap(pg, pg.locator("button[aria-label^='Saturday 12 December']").first)
    await pg.wait_for_timeout(1600)
    c.end("calendar")
    await home(pg)
    # 3. Overtime list
    await pg.evaluate("window.scrollTo(0,0)")
    c.begin("overtime")
    await tap(pg, pg.get_by_role("button", name="Overtime list").first)
    await pg.wait_for_timeout(1300)
    await smooth(pg, 620, 2200); await pg.wait_for_timeout(900)
    await smooth(pg, 620, 2000); await pg.wait_for_timeout(1300)
    c.end("overtime")
    await home(pg)
    # 4. Policy & procedure
    await pg.evaluate("window.scrollTo(0,0)")
    c.begin("policy")
    await tap(pg, pg.get_by_role("button", name="Policy & procedure").first)
    await pg.wait_for_timeout(1300)
    find = pg.get_by_label("Find a policy")
    if await find.count():
        await tap(pg, find.first)
        await find.first.press_sequentially("uniform", delay=120)
        await pg.wait_for_timeout(1800)
    c.end("policy")


async def officer(pg, ctx, c):
    # 5. Offline: request time off with no signal, then sync when back
    c.begin("offline")
    await pg.wait_for_timeout(600)
    await ctx.set_offline(True)
    await pg.wait_for_timeout(1500)
    await tap(pg, pg.get_by_role("button", name="Schedule").first)
    await pg.wait_for_timeout(900)
    await tap(pg, pg.get_by_role("button", name="Time off").first)
    await pg.wait_for_timeout(900)
    dates = pg.locator("input[type=date]")
    await dates.nth(0).fill("2026-12-23"); await pg.wait_for_timeout(300)
    await dates.nth(1).fill("2026-12-24"); await pg.wait_for_timeout(1400)
    await tap(pg, pg.get_by_role("button", name="Send request"))
    await pg.wait_for_timeout(3200)
    closeb = pg.locator("[data-testid] button[aria-label*='lose'], aside[role=dialog] button[aria-label*='lose']")
    if await closeb.count():
        await tap(pg, closeb.first)
    else:
        await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(900)
    await pg.evaluate("window.scrollTo(0,0)")
    await pg.wait_for_timeout(600)
    await ctx.set_offline(False)
    await pg.wait_for_timeout(700)
    sync = pg.get_by_role("button", name="Sync now")
    if await sync.count():
        await tap(pg, sync.first)
    await pg.wait_for_timeout(2200)
    c.end("offline")


async def main():
    async with async_playwright() as p:
        import sys
        if "officer" not in sys.argv:
            await session(p, "sgt.reyes", sergeant)
        if "sergeant" not in sys.argv:
            await session(p, "ofc.bennett", officer)

asyncio.run(main())
