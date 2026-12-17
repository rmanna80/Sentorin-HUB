"""Makes the phone-size copy of every clip: name.mp4 -> name-sm.mp4 (phones load these instead).

    python tools/record/make_small.py            # only clips that are new or have changed
    python tools/record/make_small.py --all
"""
import glob, os, subprocess, sys

MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "media")


def size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout
    return tuple(int(n) for n in out.strip().split(",")[:2])


for src in sorted(glob.glob(os.path.join(MEDIA, "**", "*.mp4"), recursive=True)):
    if src.endswith("-sm.mp4"):
        continue
    dst = src[:-4] + "-sm.mp4"
    if "--all" not in sys.argv and os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        continue
    w, h = size(src)
    nw = min(w, 560 if h > w else 960)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", f"scale={nw}:-2:flags=lanczos", "-c:v", "libx264", "-profile:v", "main", "-preset", "slow", "-crf", "27",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst], check=True)
    print(f"{os.path.relpath(dst, MEDIA):34} {os.path.getsize(src) // 1024:>6} KB -> {os.path.getsize(dst) // 1024:>5} KB", flush=True)
