"""Contact sheet of clips for checking a recording: python contact_sheet.py <media dir> <clip,clip> <out.jpg> [0.2,0.5,0.85]"""
import os, subprocess, sys
from PIL import Image, ImageDraw
d, names, out = sys.argv[1], sys.argv[2].split(","), sys.argv[3]
fr = [float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "0.2,0.5,0.85").split(",")]
ims = []
for n in names:
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{d}/{n}.mp4"],capture_output=True,text=True).stdout)
    for f in fr:
        p = os.path.join(os.path.dirname(out) or ".", f"_{n}_{f}.jpg")
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(dur*f),"-i",f"{d}/{n}.mp4","-frames:v","1","-vf","scale=640:-2",p])
        ims.append((f"{n} {f}", Image.open(p)))
w, h = ims[0][1].size
cols = len(fr)
sheet = Image.new("RGB", (w*cols, h*((len(ims)+cols-1)//cols)), "black")
dr = ImageDraw.Draw(sheet)
for i, (lab, im) in enumerate(ims):
    x, y = (i % cols)*w, (i//cols)*h
    sheet.paste(im, (x, y)); dr.rectangle([x, y, x+130, y+16], fill="black"); dr.text((x+3, y+3), lab, fill="yellow")
sheet.save(out, quality=85)
