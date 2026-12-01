import os
"""Helpers for recording app walkthroughs with Playwright: visible taps, smooth scrolls,
clip markers, and ffmpeg cutting into web-ready MP4s."""
import subprocess, time, os

TOUCH_CSS = """
#__tap{position:fixed;z-index:2147483647;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;
background:rgba(255,255,255,.35);border:2px solid rgba(255,255,255,.9);pointer-events:none;opacity:0;
transform:scale(.6);transition:opacity .18s,transform .18s}
#__tap.on{opacity:1;transform:scale(1)}
#__cur{position:fixed;z-index:2147483647;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;
background:rgba(229,55,44,.9);box-shadow:0 0 0 6px rgba(229,55,44,.25);pointer-events:none;transition:left .45s cubic-bezier(.2,.7,.1,1),top .45s cubic-bezier(.2,.7,.1,1)}
"""

INIT = """
(() => {
  if (navigator.storage) { navigator.storage.persisted = async () => true; navigator.storage.persist = async () => true; }
  const add = () => {
    if (document.getElementById('__tapstyle') || !document.head) return;
    const s = document.createElement('style'); s.id='__tapstyle'; s.textContent = %r; document.head.appendChild(s);
  };
  document.addEventListener('DOMContentLoaded', add); add();
  window.__tap = (x, y) => { add(); let d = document.getElementById('__tap');
    if (!d) { d = document.createElement('div'); d.id='__tap'; document.body.appendChild(d); }
    d.style.left = x+'px'; d.style.top = y+'px'; d.classList.add('on'); setTimeout(() => d.classList.remove('on'), 420); };
  window.__cursor = (x, y) => { add(); let d = document.getElementById('__cur');
    if (!d) { d = document.createElement('div'); d.id='__cur'; d.style.left = (innerWidth/2)+'px'; d.style.top=(innerHeight/2)+'px'; document.body.appendChild(d); }
    requestAnimationFrame(() => { d.style.left = x+'px'; d.style.top = y+'px'; }); };
  window.__smooth = (dy, ms, el) => new Promise(res => { const t = el || document.scrollingElement; const y0 = t.scrollTop; const s = performance.now();
    const step = now => { const p = Math.min(1, (now - s) / ms); const e = p<.5 ? 2*p*p : 1 - Math.pow(-2*p+2,2)/2; t.scrollTop = y0 + dy*e; p < 1 ? requestAnimationFrame(step) : res(); };
    requestAnimationFrame(step); });
})();
""" % TOUCH_CSS


class Clips:
    def __init__(self):
        self.t0 = None
        self.marks = {}
    def start(self):
        self.t0 = time.monotonic()
    def now(self):
        return time.monotonic() - self.t0
    def begin(self, name):
        self.marks[name] = [self.now(), None]
    def end(self, name):
        self.marks[name][1] = self.now()


async def tap(pg, loc, mode="touch", pause=350):
    await loc.scroll_into_view_if_needed()
    box = await loc.bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    if mode == "touch":
        await pg.evaluate(f"window.__tap({x},{y})")
        await pg.wait_for_timeout(pause)
    else:
        await pg.evaluate(f"window.__cursor({x},{y})")
        await pg.wait_for_timeout(520)
        await pg.mouse.move(x, y)
        await pg.evaluate(f"window.__tap({x},{y})")
        await pg.wait_for_timeout(160)
    await loc.click()


async def click_xy(pg, x, y, mode="mouse"):
    if mode != "touch":
        await pg.evaluate(f"window.__cursor({x},{y})")
        await pg.wait_for_timeout(480)
    await pg.evaluate(f"window.__tap({x},{y})")
    await pg.mouse.click(x, y)


async def smooth(pg, dy, ms=1200, selector=None):
    if selector:
        await pg.evaluate(f"window.__smooth({dy},{ms},document.querySelector({selector!r}))")
    else:
        await pg.evaluate(f"window.__smooth({dy},{ms})")


def cut(src, dst, start, end, width=None, crf=26, lead=0.0):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    vf = "format=yuv420p"
    if width:
        vf = f"scale={width}:-2:flags=lanczos,format=yuv420p"
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-ss", f"{max(0, start + lead):.2f}", "-to", f"{end:.2f}",
           "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-movflags", "+faststart", dst]
    subprocess.run(cmd, check=True)
    poster = dst.replace(".mp4", ".jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.3", "-i", dst, "-frames:v", "1", "-q:v", "4", poster], check=True)
