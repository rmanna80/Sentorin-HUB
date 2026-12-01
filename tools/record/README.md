# Re-recording the app footage

Every video on the Scheduler, Detail and Security pages was recorded from the real app with
these scripts. When an app changes, run the matching script again and commit the new files
in `assets/media/`. Each script signs in, walks through the app with a visible tap or cursor
marker, then cuts the session into short MP4 clips plus a poster `.jpg` for each.

Needs Python 3.11+, `pip install playwright pillow`, `python -m playwright install chromium`
(or set `CHROME_PATH` to an installed Chrome), and `ffmpeg` on the PATH.

All data shown is synthetic. Never record against a server holding real people or records.

## Scheduler (Muster)

Start Muster with its demo data (`python -m app.demo --reset`, see the Muster README), then:

```powershell
$env:MUSTER_URL = "http://127.0.0.1:8000/"
python tools/record/rec_muster.py            # both sessions
python tools/record/rec_muster.py sergeant   # home, calendar, overtime, policy
python tools/record/rec_muster.py officer    # offline time-off request
```

Recorded as a 390 × 844 phone in dark mode. The script tells the browser storage is persistent
(as it is when Muster is installed to the home screen), so the "may clear offline data" note
does not appear.

## Detail (Sentorin-4U)

Detail is recorded on **Riverton**, a synthetic town: `town.py` writes the street and places
fixture and draws matching map tiles, so nothing is fetched from OpenStreetMap.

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

Before recording, set the station (Settings → Pick on map, at Riverton Police Department) and
add a cached search result for "Riverton" so the search box finds it, then run
`python tools/record/rec_detail.py`.

## Security (Sentinel)

Uses Sentinel's own demo mode (`scripts/demo.ps1`), which replays a hand-written Windows 11
workstation. For the website the fixture copy was renamed from the developer's machine to
`RECORDS-01` / `jdoe`. Finish setup in the browser with the username `analyst` and the password
in `rec_sentinel.py`, then:

```powershell
$env:SENTINEL_URL = "http://127.0.0.1:8766/"
python tools/record/rec_sentinel.py scan     # first full scan, ending on the score
python tools/record/rec_sentinel.py detect   # findings, threat detection, logs
```
