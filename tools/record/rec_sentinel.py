import asyncio, json, os, subprocess, sys
from playwright.async_api import async_playwright
from rechelp import INIT
from cast import Cast
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(HERE, "raw")                      # frames and check screenshots (not committed)
CHROME = os.environ.get("CHROME_PATH") or None


OUT = os.path.join(ROOT, "assets", "media", "security")
URL = os.environ.get("SENTINEL_URL", "http://127.0.0.1:8766/")


async def C(pg, loc, label, pause=480):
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
        print("MISS", label, str(e).split("\n")[0][:110])
        return False


async def nav(pg, label, wait=1600):
    ok = await C(pg, pg.locator("nav a, aside a").filter(has_text=label), "nav " + label, 380)
    if not ok:
        await C(pg, pg.get_by_role("link", name=label), "link " + label, 300)
    await pg.wait_for_timeout(wait)


async def tab(pg, label, wait=1500):
    ok = await C(pg, pg.get_by_role("tab", name=label), "tab " + label, 380)
    if not ok:
        await C(pg, pg.get_by_text(label, exact=True), "text " + label, 300)
    await pg.wait_for_timeout(wait)


async def scroll(pg, dy, ms=1400):
    await pg.evaluate(f"""(() => {{
      const cands = [document.scrollingElement, ...document.querySelectorAll('main, [class*=main], [class*=content]')];
      const el = cands.find(e => e && e.scrollHeight > e.clientHeight + 20 && getComputedStyle(e).overflowY !== 'visible') || document.scrollingElement;
      el.scrollBy({{top: {dy}, behavior: 'smooth'}});
    }})()""")
    await pg.wait_for_timeout(ms)


async def top(pg):
    await pg.evaluate("""(() => { for (const e of [document.scrollingElement, ...document.querySelectorAll('main, [class*=main], [class*=content]')]) if (e) e.scrollTop = 0; })()""")


async def typ(pg, loc, text, delay=60):
    if await C(pg, loc, "type", 300):
        await loc.first.fill("")
        await loc.first.press_sequentially(text, delay=delay)


async def main(part):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2, color_scheme="dark")
        await ctx.add_init_script(INIT)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="networkidle")
        await pg.wait_for_timeout(1200)
        if part != "scan":
            await pg.get_by_label("Username").fill("analyst")
            await pg.get_by_label("Password").first.fill("blackout-demo-2026")
            await pg.get_by_role("button", name="Sign in").click()
            await pg.wait_for_timeout(2200)
        c = Cast(pg, f"{RAW}/frames/sentinel-{part}", max_w=1920, max_h=1200)
        await c.start()
        await pg.wait_for_timeout(400)

        if part == "scan":
            c.begin("signin")
            await typ(pg, pg.get_by_label("Username"), "analyst", 80)
            await typ(pg, pg.get_by_label("Password").first, "blackout-demo-2026", 35)
            await C(pg, pg.get_by_role("button", name="Sign in"), "sign in")
            await pg.wait_for_timeout(2400)
            c.end("signin")

            c.begin("scan")
            await C(pg, pg.get_by_role("link", name="New scan").or_(pg.get_by_role("button", name="New scan")), "new scan")
            await pg.wait_for_timeout(1000)
            dlg = pg.locator("[role=dialog]")
            await C(pg, dlg.get_by_text("Full", exact=True), "full")
            await pg.wait_for_timeout(700)
            await C(pg, dlg.get_by_role("button", name="Queue scan"), "queue")
            try:
                await pg.get_by_text("Result", exact=True).first.wait_for(timeout=90000)
            except Exception:
                print("MISS scan result")
            await pg.wait_for_timeout(1800)
            await scroll(pg, 520, 1700)
            await scroll(pg, 520, 1700)
            c.end("scan")

            c.begin("overview")
            await nav(pg, "Overview", 2400)
            await scroll(pg, 480, 1900)
            await scroll(pg, 480, 1900)
            await C(pg, pg.get_by_text("How this score is calculated"), "how score", 400)
            await pg.wait_for_timeout(2400)
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(600)
            c.end("overview")

        if part == "rest":
            c.begin("findings")
            await nav(pg, "Vulnerabilities", 1800)
            await C(pg, pg.locator("main a").filter(has_text="perfboost.exe"), "finding")
            await pg.wait_for_timeout(2000)
            await C(pg, pg.get_by_role("button", name="Explain"), "explain")
            await pg.wait_for_timeout(2000)
            await scroll(pg, 420, 1800)
            await C(pg, pg.get_by_role("radio", name="Confirmed").or_(pg.get_by_text("Confirmed", exact=True)), "confirmed", 400)
            await pg.wait_for_timeout(500)
            await typ(pg, pg.locator("main textarea"), "Unknown helper in Temp. Isolating and running a full scan.", 30)
            await C(pg, pg.get_by_role("button", name="Update status"), "update status")
            await pg.wait_for_timeout(1800)
            c.end("findings")

            c.begin("software")
            await nav(pg, "Vulnerabilities", 1500)
            await tab(pg, "Software inventory", 1600)
            await scroll(pg, 420, 1700)
            await typ(pg, pg.get_by_placeholder("Name or publisher"), "Chrome", 90)
            await pg.wait_for_timeout(1800)
            c.end("software")

            c.begin("device")
            await nav(pg, "Devices", 1600)
            await C(pg, pg.locator("main a").filter(has_text="RECORDS-01"), "device")
            await pg.wait_for_timeout(2400)
            await scroll(pg, 400, 1800)
            await scroll(pg, 400, 1600)
            c.end("device")

            c.begin("threats")
            await nav(pg, "Threat detection", 1800)
            await C(pg, pg.locator("main a").filter(has_text="Defender reported"), "alert")
            await pg.wait_for_timeout(2200)
            await C(pg, pg.get_by_text("Investigating", exact=True), "investigating", 400)
            await pg.wait_for_timeout(600)
            await scroll(pg, 460, 1800)
            await nav(pg, "Threat detection", 1400)
            await tab(pg, "Detection rules", 1800)
            await scroll(pg, 460, 1900)
            c.end("threats")

            c.begin("behavior")
            await nav(pg, "Behavior", 2000)
            await C(pg, pg.get_by_text("View evidence").first, "evidence")
            await pg.wait_for_timeout(2200)
            await pg.evaluate("""(() => { const d = [...document.querySelectorAll('.mantine-Drawer-body, [role=dialog] .mantine-Drawer-body, [role=dialog]')].find(e => e.scrollHeight > e.clientHeight + 20); if (d) d.scrollBy({top: 520, behavior: 'smooth'}); })()""")
            await pg.wait_for_timeout(2000)
            await pg.evaluate("""(() => { const d = [...document.querySelectorAll('.mantine-Drawer-body, [role=dialog] .mantine-Drawer-body, [role=dialog]')].find(e => e.scrollHeight > e.clientHeight + 20); if (d) d.scrollBy({top: 600, behavior: 'smooth'}); })()""")
            await pg.wait_for_timeout(1800)
            await C(pg, pg.get_by_role("button", name="Acknowledge"), "ack")
            await pg.wait_for_timeout(1600)
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(800)
            c.end("behavior")

            c.begin("logs")
            await nav(pg, "Logs and events", 1800)
            await typ(pg, pg.get_by_placeholder("Message, user, IP or process"), "Defender", 90)
            await pg.wait_for_timeout(1500)
            await C(pg, pg.locator("main button").filter(has_text="Microsoft Defender detected"), "log row")
            await pg.wait_for_timeout(2600)
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(600)
            c.end("logs")

            c.begin("network")
            await nav(pg, "Network security", 1800)
            await scroll(pg, 420, 1800)
            await top(pg)
            await tab(pg, "Scan scope", 1200)
            await C(pg, pg.get_by_role("button", name="Add to scope").first, "add scope")
            await pg.wait_for_timeout(900)
            dlg = pg.locator("[role=dialog]")
            await typ(pg, dlg.locator("input").nth(2), "192.168.1.0/24", 70)
            await typ(pg, dlg.get_by_placeholder("Optional, e.g. Home network"), "Records office LAN", 50)
            await C(pg, dlg.get_by_role("button", name="Add to scope"), "add scope submit")
            await pg.wait_for_timeout(2000)
            c.end("network")

            c.begin("schedule")
            await nav(pg, "Scheduled tasks", 1600)
            await C(pg, pg.get_by_role("button", name="New schedule").first, "new schedule")
            await pg.wait_for_timeout(1600)
            await C(pg, pg.get_by_role("button", name="Create schedule"), "create schedule")
            await pg.wait_for_timeout(2400)
            c.end("schedule")

            c.begin("reports")
            await nav(pg, "Analytics and reports", 2000)
            await scroll(pg, 460, 1900)
            await top(pg)
            await tab(pg, "Reports", 1200)
            await C(pg, pg.get_by_role("button", name="Create report").first, "create report")
            await pg.wait_for_timeout(1200)
            dlg = pg.locator("[role=dialog]")
            await C(pg, dlg.locator("input").nth(1), "format", 400)
            await pg.wait_for_timeout(600)
            print("formats:", await pg.get_by_role("option").all_inner_texts())
            await C(pg, pg.get_by_role("option").filter(has_text="CSV"), "csv", 350)
            await pg.wait_for_timeout(500)
            await C(pg, dlg.get_by_role("button", name="Create report"), "create report submit")
            await pg.wait_for_timeout(3200)
            if await pg.locator("[role=dialog]").count():
                await pg.keyboard.press("Escape")
                await pg.wait_for_timeout(500)
            c.end("reports")

            c.begin("assistant")
            await nav(pg, "AI security assistant", 1600)
            await tab(pg, "Offline explanations", 1200)
            await C(pg, pg.get_by_placeholder("Choose a finished scan"), "scan select")
            await pg.wait_for_timeout(700)
            await C(pg, pg.get_by_role("option").first, "option", 300)
            await C(pg, pg.get_by_role("button", name="Summarize"), "summarize")
            await pg.wait_for_timeout(2400)
            await typ(pg, pg.get_by_placeholder("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"), "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", 18)
            await C(pg, pg.get_by_role("button", name="Explain"), "explain cvss")
            await pg.wait_for_timeout(2600)
            c.end("assistant")

            c.begin("audit")
            await nav(pg, "Settings and audit", 1600)
            await C(pg, pg.get_by_role("button", name="Verify chain"), "verify")
            await pg.wait_for_timeout(2200)
            await scroll(pg, 380, 1800)
            await C(pg, pg.get_by_role("button", name="Show").first, "show", 400)
            await pg.wait_for_timeout(2000)
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(500)
            c.end("audit")

            c.begin("integrations")
            await nav(pg, "Integrations", 1800)
            await scroll(pg, 420, 1900)
            await scroll(pg, 420, 1700)
            c.end("integrations")

        await c.stop()
        await pg.screenshot(path=f"{RAW}/s2_{part}_end.png")
        for name in c.order:
            d = c.render(name, f"{OUT}/{name}.mp4", width=1920, crf=26)
            print(name, round(d, 1), "s")
        await b.close()

asyncio.run(main(sys.argv[1]))
