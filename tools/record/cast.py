"""High-resolution screen recording for Playwright pages via the Chrome DevTools screencast.

Frames arrive at device-pixel resolution (deviceScaleFactor 2 gives crisp video), are kept as
JPEGs with their timestamps, and each named clip is assembled into a constant-frame-rate MP4."""
import asyncio, base64, json, os, shutil, subprocess, time


class Cast:
    def __init__(self, page, workdir, max_w=1920, max_h=1920, quality=88):
        self.page, self.dir, self.max_w, self.max_h, self.q = page, workdir, max_w, max_h, quality
        self.frames, self.marks, self.order = [], {}, []

    async def start(self):
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        self.cdp = await self.page.context.new_cdp_session(self.page)
        self.cdp.on("Page.screencastFrame", self._on)
        await self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": self.q,
                                                     "maxWidth": self.max_w, "maxHeight": self.max_h, "everyNthFrame": 1})

    def _on(self, params):
        ts = params["metadata"]["timestamp"]
        path = os.path.join(self.dir, f"{len(self.frames):06d}.jpg")
        with open(path, "wb") as f:
            f.write(base64.b64decode(params["data"]))
        self.frames.append((ts, path))
        asyncio.ensure_future(self._ack(params["sessionId"]))

    async def _ack(self, sid):
        try:
            await self.cdp.send("Page.screencastFrameAck", {"sessionId": sid})
        except Exception:
            pass

    async def stop(self):
        try:
            await self.cdp.send("Page.stopScreencast")
        except Exception:
            pass
        self.save()

    def begin(self, name):
        self.marks[name] = [time.time(), None]
        self.order.append(name)

    def end(self, name):
        self.marks[name][1] = time.time()

    def save(self):
        """Keep frame times and clip marks next to the frames, so clips can be re-cut later."""
        with open(os.path.join(self.dir, "meta.json"), "w") as f:
            json.dump({"frames": self.frames, "marks": self.marks, "order": self.order}, f)

    @classmethod
    def load(cls, workdir):
        c = cls(None, workdir)
        with open(os.path.join(workdir, "meta.json")) as f:
            m = json.load(f)
        c.frames = [tuple(x) for x in m["frames"]]
        c.marks, c.order = m["marks"], m["order"]
        return c

    def render(self, name, out, width=None, crf=23, fps=30, size=None):
        """Resample the variable-rate screencast onto a constant fps timeline: each output frame shows the
        newest captured frame at that moment, so motion keeps its real speed and the clip its real length."""
        s, e = self.marks[name]
        fr = sorted(self.frames)
        if not fr:
            raise RuntimeError(f"no frames for {name}")
        n = max(1, round((e - s) * fps))
        runs, j, cur = [], 0, fr[0][1]
        for k in range(n):
            t = s + k / fps
            while j < len(fr) and fr[j][0] <= t:
                cur = fr[j][1]
                j += 1
            if runs and runs[-1][0] == cur:
                runs[-1][1] += 1
            else:
                runs.append([cur, 1])
        lst = os.path.join(self.dir, f"_{name}.txt")
        with open(lst, "w") as f:
            for p, cnt in runs:
                f.write(f"file '{p}'\nduration {cnt / fps:.6f}\n")
            f.write(f"file '{runs[-1][0]}'\n")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        vf = []
        if size:
            vf.append(f"scale={size[0]}:{size[1]}:flags=lanczos:force_original_aspect_ratio=decrease,pad={size[0]}:{size[1]}:(ow-iw)/2:(oh-ih)/2:color=black")
        elif width:
            vf.append(f"scale={width}:-2:flags=lanczos")
        vf.append("format=yuv420p")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                        "-fps_mode", "cfr", "-r", str(fps), "-frames:v", str(n), "-vf", ",".join(vf), "-an",
                        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-movflags", "+faststart", out], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.4", "-i", out, "-frames:v", "1", "-q:v", "3",
                        out.replace(".mp4", ".jpg")], check=True)
        return e - s


def tour(clips, out, chapters_out, crf=24):
    """Join clips (list of (path, label)) into one tour video and write its chapter times."""
    lst = out + ".txt"
    t, chapters = 0.0, []
    with open(lst, "w") as f:
        for path, label in clips:
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                     capture_output=True, text=True).stdout.strip())
            chapters.append({"t": round(t, 2), "label": label})
            t += d
            f.write(f"file '{os.path.abspath(path)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-an", "-c:v", "libx264",
                    "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    os.remove(lst)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", out, "-frames:v", "1", "-q:v", "3",
                    out.replace(".mp4", ".jpg")], check=True)
    with open(chapters_out, "w") as f:
        json.dump(chapters, f)
    return t, chapters
