# Re-recording the app footage

Every video on the Scheduler, Detail, NEXUS, Perimeter and Guard pages, and on the home page, was recorded from the real
app with these scripts. When an app changes, run the matching script again, rebuild the tours, rebuild
the site and commit the new files in `assets/media/`.

Each script signs in and walks through the app the way a person would, with a visible cursor and tap
marker, while `cast.py` captures the browser through the Chrome DevTools screencast at twice the screen
resolution. Each part of the walk-through becomes its own clip: an MP4 at a steady 30 frames a second,
timed from the real frame times so motion plays at its true speed, plus a poster `.jpg`.

Needs Python 3.11+, `pip install playwright pillow`, `python -m playwright install chromium`
(or set `CHROME_PATH` to an installed Chrome), and `ffmpeg` on the PATH.

All data shown is synthetic. Never record against a server holding real people or records.

| Script | Clips |
| --- | --- |
| `rec_muster.py` | 15 Scheduler clips, 780 × 1688 (a 390 × 844 phone at 2×) |
| `rec_detail.py` | 12 Detail clips, 1920 × 1200 (1440 × 900 at 2×, scaled) |
| `rec_sentinel.py` | 15 Perimeter clips (in `assets/media/security`), 1920 × 1200 |
| `rec_guard.py` | 7 Guard clips, 1920 × 1200 |
| `rec_nexus.py` | 9 NEXUS clips, 1920 × 1200, on its fictional "Lantern Quay" case |
| `make_tours.py` | The six-chapter tour of each product, with `tour.json` chapter times |
| `make_small.py` | The phone-size copy of every clip (`name-sm.mp4`). Run it after any recording |
| `make_stills.py` | The Ink and Breakline pictures on the home page, and the share image |
| `contact_sheet.py` | A grid of frames from chosen clips, for checking a recording |

Frames and check screenshots go to `tools/record/raw/` (not committed). `raw/frames/<session>/meta.json`
keeps every frame time and clip mark, so `Cast.load(folder).render(...)` can re-cut a clip later without
recording again.

## Scheduler (Muster)

Reset Muster's demo data first (`python -m app.demo --reset` in the Muster backend, see its README), then:

```powershell
$env:MUSTER_URL = "http://127.0.0.1:8000/"
python tools/record/rec_muster.py sergeant   # home, calendar, overtime, tasks, vehicles, uniform, training,
                                             # rotations, leave, agency rules, policy, mailbox, devices
python tools/record/rec_muster.py officer    # my schedule, offline time-off request
```

Run both without an argument to record both sessions. Recorded as a phone in dark mode. The script tells
the browser its storage is persistent (as it is when Muster is installed to the home screen), so the
"may clear offline data" note does not appear, and closes toast messages before they cover the screen.
Reset the demo data before every run: the tasks, vehicle sign-out and requests are created as it records.

## Detail (Sentorin-4U)

Detail is recorded on **Riverton**, a synthetic town: `town.py` writes the street and places fixture and
draws matching map tiles, so nothing is fetched from OpenStreetMap.

```powershell
python tools/record/town.py                  # writes riverton.json
# in the Sentorin-4U backend folder:
$env:DETAIL_OSM_FIXTURE = "<path>\tools\record\riverton.json"
$env:DETAIL_MUSTER_API_KEY = "rec-key"
$env:DETAIL_MUSTER_WEBHOOK_URL = "http://127.0.0.1:8090/webhook"
$env:DETAIL_MUSTER_WEBHOOK_SECRET = "rec-secret"
python -m uvicorn detail.main:app --port 8100
# second window, repository root: python tools/mock_muster.py  (with DETAIL_URL, the key and secret set)
```

Before the first recording, set the station (Settings → Pick on map, at Riverton Police Department) and add a
cached search result for "Riverton" so the search box finds it. The walk-through plans a New Year's Eve
parade: route, event area, a command post and a hotspot, the event details, place corrections, the
calculation and its reasons, keeping a post, saving, approving and the department settings.

It saves a plan and two department places. Before recording again, cancel and delete that plan and delete
the two places (Plans → Delete; the places' Edit → Delete), or start from a fresh database.

## Perimeter (Sentinel)

Uses Sentinel's demo mode, which replays a hand-written Windows 11 workstation. For the website the fixture
copy was renamed from the developer's machine to `RECORDS-01` / `jdoe`. Start from an empty demo data folder,
because the first clip is the first scan:

1. Start the server in demo mode, open it, and create the account `analyst` with the password in
   `rec_sentinel.py`.
2. Enroll the demo agent with the renamed fixture and start it (`sentinel-agent enroll ...`, then
   `sentinel-agent run --fixtures <fixture>`).
3. Record:

```powershell
$env:SENTINEL_URL = "http://127.0.0.1:8766/"
python tools/record/rec_sentinel.py scan     # sign in, first full scan, overview and score
# ship the sample behaviour telemetry so the Behavior page has detections:
uv run python tools/record/ship_behavior.py packages/agent/samples/sysmon_suspicious.xml   # from the Sentinel repo
python tools/record/rec_sentinel.py rest     # findings, software, device, threats, behavior, logs, network,
                                             # scheduled scans, reports, offline explanations, audit, integrations
```

`rest` changes the demo data (a finding confirmed, a scope range, a schedule, a report), so reset the demo
folder before recording it again. The report is created as CSV: in the current Sentinel build a PDF report
fails when a block of evidence is taller than a page.

## After recording

```powershell
python tools/record/make_tours.py     # rebuild the three tours and their chapters
python tools/site/build.py            # the pages read tour.json for the chapter captions
python tools/record/contact_sheet.py assets/media/detail route,calculate,approve tools/record/raw/check.jpg
```
