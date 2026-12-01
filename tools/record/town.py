import os
"""Riverton: a synthetic town for recording Sentorin Detail without internet.
Writes an Overpass-style fixture (roads + places) and renders matching map tiles."""
import io, json, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

LAT0, LNG0 = 35.7012, -79.8120
M_LAT = 111_320.0
M_LNG = 111_320.0 * math.cos(math.radians(LAT0))


def ll(x, y):
    return (LAT0 + y / M_LAT, LNG0 + x / M_LNG)


ROADS = [  # name, highway, [(x, y) metres]
    ("Main Street", "secondary", [(-1150, 0), (-400, 0), (180, 0), (700, 0), (1000, 30), (1180, 80)]),
    ("Greene Avenue", "primary", [(180, -980), (180, -150), (180, 0), (180, 300), (180, 620), (230, 1000)]),
    ("River Road", "tertiary", [(-1150, -520), (-600, -470), (-200, -540), (300, -610), (800, -560), (1180, -480)]),
    ("Church Street", "residential", [(-900, 150), (180, 150), (900, 150)]),
    ("Market Street", "residential", [(-900, -150), (180, -150), (1000, -150)]),
    ("Elm Street", "residential", [(-720, 300), (180, 300), (720, 300)]),
    ("Water Street", "residential", [(-820, -320), (180, -320), (900, -320)]),
    ("Hill Street", "residential", [(-640, 450), (180, 450), (600, 450)]),
    ("Mill Street", "residential", [(-820, -470), (-820, 0), (-820, 300)]),
    ("Court Street", "residential", [(-640, -460), (-640, 0), (-640, 450)]),
    ("Center Street", "residential", [(-460, -480), (-460, 0), (-460, 520)]),
    ("Bridge Street", "residential", [(-280, -520), (-280, 0), (-280, 450)]),
    ("Depot Street", "residential", [(-100, -540), (-100, 0), (-100, 450)]),
    ("Liberty Street", "residential", [(360, -600), (360, 0), (360, 450)]),
    ("Spring Street", "residential", [(540, -580), (540, 0), (540, 450)]),
    ("Union Street", "residential", [(720, -560), (720, 0), (720, 300)]),
    ("Locust Street", "residential", [(900, -540), (900, 20), (900, 150)]),
    ("Orchard Lane", "residential", [(-1000, 150), (-900, 150)]),
]

PLACES = [  # name, tags, x, y
    ("The Rail Yard", {"amenity": "bar"}, -380, 28),
    ("Murphy's Tavern", {"amenity": "pub"}, -150, -26),
    ("Night Owl", {"amenity": "bar"}, 92, 26),
    ("Copper Still", {"amenity": "bar"}, 420, -28),
    ("Dockside Pub", {"amenity": "pub"}, -560, -340),
    ("Main Street Diner", {"amenity": "restaurant"}, -240, 30),
    ("Bella Napoli", {"amenity": "restaurant"}, 250, 30),
    ("Harbor Grill", {"amenity": "restaurant"}, 610, -24),
    ("Green Leaf Cafe", {"amenity": "cafe"}, -40, 32),
    ("Palace Theatre", {"amenity": "theatre"}, 20, -32),
    ("Riverton Transit Center", {"amenity": "bus_station"}, 230, -170),
    ("Riverton Elementary", {"amenity": "school"}, -700, 380),
    ("First Baptist Church", {"amenity": "place_of_worship"}, -300, 172),
    ("St. Mary's", {"amenity": "place_of_worship"}, 560, 330),
    ("Town Green", {"leisure": "park"}, 540, 225),
    ("Riverton History Museum", {"tourism": "museum"}, 700, 32),
    ("Riverside Inn", {"tourism": "hotel"}, -760, -300),
    ("Riverton Police Department", {"amenity": "police"}, -620, 130),
    ("Station 2", {"amenity": "fire_station"}, 820, 165),
    ("Farmers Market", {"amenity": "marketplace"}, -460, -170),
    ("Package Store", {"shop": "alcohol"}, 300, -170),
]

PARK = [(390, 165), (700, 165), (700, 285), (390, 285)]
RIVER = [(-1300, -640), (-600, -590), (-200, -660), (300, -730), (800, -680), (1300, -600),
         (1300, -760), (800, -840), (300, -890), (-200, -820), (-600, -750), (-1300, -800)]


def fixture():
    els, nid = [], 1
    for i, (name, hw, pts) in enumerate(ROADS):
        els.append({"type": "way", "id": 1000 + i, "tags": {"highway": hw, "name": name},
                    "geometry": [{"lat": ll(x, y)[0], "lon": ll(x, y)[1]} for x, y in pts]})
    for i, (name, tags, x, y) in enumerate(PLACES):
        la, lo = ll(x, y)
        els.append({"type": "node", "id": 5000 + i, "lat": la, "lon": lo, "tags": {**tags, "name": name}})
    return {"elements": els}


def buildings():
    rnd = random.Random(7)
    out = []
    xs = [-1000, -820, -640, -460, -280, -100, 180, 360, 540, 720, 900, 1080]
    ys = [-470, -320, -150, 0, 150, 300, 450]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x0, x1, y0, y1 = xs[i] + 12, xs[i + 1] - 12, ys[j] + 12, ys[j + 1] - 12
            if x0 >= 390 - 12 and x1 <= 700 + 12 and y0 >= 150 and y1 <= 300:
                continue  # the green
            downtown = -500 < (x0 + x1) / 2 < 760 and -200 < (y0 + y1) / 2 < 200
            for side in (0, 1):  # frontage along the north and south edge of each block
                x = x0
                while x < x1 - 8:
                    w = rnd.uniform(14, 22) if downtown else rnd.uniform(10, 16)
                    d = rnd.uniform(16, 26) if downtown else rnd.uniform(9, 14)
                    gap = rnd.uniform(1, 3) if downtown else rnd.uniform(6, 14)
                    if x + w > x1:
                        break
                    if side == 0:
                        out.append([(x, y1 - 3), (x + w, y1 - 3), (x + w, y1 - 3 - d), (x, y1 - 3 - d)])
                    else:
                        out.append([(x, y0 + 3), (x + w, y0 + 3), (x + w, y0 + 3 + d), (x, y0 + 3 + d)])
                    x += w + gap
    return out


BLD = buildings()


def world_px(lat, lng, z):
    n = 256 * 2 ** z
    x = (lng + 180) / 360 * n
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n
    return x, y


STYLE = {"primary": ("#fcd6a4", "#cfa070", 16), "secondary": ("#f7fabf", "#bfc28a", 14),
         "tertiary": ("#ffffff", "#b9b2a8", 11), "residential": ("#ffffff", "#c9c1b8", 9)}
FONT_CANDIDATES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf", "arial.ttf", "Arial.ttf"]


def _font(size):
    for f in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default()


@lru_cache(maxsize=4096)
def tile(z, tx, ty):
    S = 2  # supersample
    W = 256 * S
    img = Image.new("RGB", (W, W), "#f2efe9")
    d = ImageDraw.Draw(img)
    ox, oy = tx * 256, ty * 256
    ppm = 256 * 2 ** z / (40075016.0 * math.cos(math.radians(LAT0)))

    def P(x, y):
        la, lo = ll(x, y)
        wx, wy = world_px(la, lo, z)
        return ((wx - ox) * S, (wy - oy) * S)

    d.polygon([P(*p) for p in RIVER], fill="#aad3df")
    d.polygon([P(*p) for p in PARK], fill="#cdebb0", outline="#b5d29a")
    if z >= 15:
        for b in BLD:
            d.polygon([P(*p) for p in b], fill="#d9d0c9", outline="#c4b5aa")
    order = ["residential", "tertiary", "secondary", "primary"]
    for layer in ("case", "fill"):
        for hw in order:
            for name, h, pts in ROADS:
                if h != hw:
                    continue
                fill, case, w_m = STYLE[hw]
                w = max(w_m * ppm, {13: 1.5, 14: 2.5, 15: 4, 16: 6}.get(z, 7)) * S
                pp = [P(*p) for p in pts]
                if layer == "case":
                    d.line(pp, fill=case, width=int(w + 2 * S), joint="curve")
                    for p in pp:
                        r = (w + 2 * S) / 2
                        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=case)
                else:
                    d.line(pp, fill=fill, width=int(w), joint="curve")
                    for p in pp:
                        r = w / 2
                        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)
    if z >= 16:
        fs = int((11 if z == 16 else 13) * S)
        font = _font(fs)
        for name, h, pts in ROADS:
            if z == 16 and h == "residential":
                continue
            (x0, y0), (x1, y1) = pts[1], pts[2] if len(pts) > 2 else pts[1]
            if len(pts) > 2:
                (x0, y0), (x1, y1) = pts[0], pts[-1]
                mx, my = pts[len(pts) // 2 - 1], pts[len(pts) // 2]
                (x0, y0), (x1, y1) = mx, my
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            horiz = abs(x1 - x0) >= abs(y1 - y0)
            px, py = P(cx, cy)
            tw = d.textlength(name, font=font)
            lbl = Image.new("RGBA", (int(tw + 8 * S), fs + 8 * S), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lbl)
            ld.text((4 * S, 2 * S), name, font=font, fill="#3b3b3b", stroke_width=int(1.5 * S), stroke_fill="#ffffff")
            if not horiz:
                lbl = lbl.rotate(90, expand=True)
            img.paste(lbl, (int(px - lbl.width / 2), int(py - lbl.height / 2)), lbl)
    img = img.resize((256, 256), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=False)
    return buf.getvalue()


if __name__ == "__main__":
    json.dump(fixture(), open(os.path.join(os.path.dirname(__file__), "riverton.json"), "w"))
    la, lo = ll(0, 0)
    z = 16
    wx, wy = world_px(la, lo, z)
    tx, ty = int(wx // 256), int(wy // 256)
    sheet = Image.new("RGB", (256 * 4, 256 * 3))
    for i in range(-2, 2):
        for j in range(-1, 2):
            sheet.paste(Image.open(io.BytesIO(tile(z, tx + i, ty + j))), ((i + 2) * 256, (j + 1) * 256))
    sheet.save(os.path.join(os.path.dirname(__file__), "town16.png"))
    z = 17
    wx, wy = world_px(la, lo, z)
    tx, ty = int(wx // 256), int(wy // 256)
    sheet = Image.new("RGB", (256 * 4, 256 * 3))
    for i in range(-2, 2):
        for j in range(-1, 2):
            sheet.paste(Image.open(io.BytesIO(tile(z, tx + i, ty + j))), ((i + 2) * 256, (j + 1) * 256))
    sheet.save(os.path.join(os.path.dirname(__file__), "town17.png"))
    print("ok")
