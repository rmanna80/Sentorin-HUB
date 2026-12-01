# Sentorin Hub

The website for Sentorin. The idea is an upside-down trident: **Sentorin** is the handle, and
each point is one product an agency can buy.

| Point | Page | Product | Source |
|---|---|---|---|
| 1 | `scheduler.html` | **Sentorin Scheduler**: schedules, overtime, leave, offline first | [Muster](https://github.com/rmanna80/Muster) |
| 2 | `detail.html` | **Sentorin Detail**: event staffing planner | [Sentorin-4U](https://github.com/rmanna80/Sentorin-4U) |
| 3 | `security.html` | **Sentorin Security**: local-first security checks and detection | [Sentinel](https://github.com/rmanna80/Sentinel) |
| 4 | `ink.html` | **Sentorin Ink**: the pen and the emergency bracelet | [Sentorin](https://github.com/rmanna80/Sentorin) |

`index.html` is the hub: the trident (hover or tab through the points), one chapter per
product with its footage, how the points connect, and a briefing request form.

## Look

Black-ops / defence styling after anduril.com and spaceforce.com: pure black, extended uppercase
Archivo headlines, JetBrains Mono readouts, chamfered buttons, a live Zulu clock, a blackout
transition between pages, and red used only for live signals and the selected point. The
`Sentorin` wordmark is DM Serif Display, matching the end card of the pen film. Fonts are
self-hosted in `assets/fonts` (SIL Open Font License), so the site makes no third-party requests.

## Footage

- **Scheduler, Detail, Security**: recorded from the real apps with Playwright, on synthetic
  demo data (`assets/media/scheduler|detail|security`). See `tools/record/README.md` to record
  them again when an app changes.
- **Ink**: the pen film (`assets/media/sentorin-pen.mp4`). The teardown and the bracelet are
  drawn in SVG and driven by scroll in `assets/js/ink.js`.

## Run it locally

Any static server works:

```powershell
cd Sentorin-HUB
python -m http.server 8300
# open http://localhost:8300
```

## Publish on GitHub Pages

Repository **Settings → Pages → Build and deployment → Deploy from a branch → `main` / root**.
`.nojekyll` is already here, so the files are served as they are.

## Settings

`assets/js/config.js`:

- `contactEmail`: where "Request a briefing" sends. While it is empty, the form shows the
  finished request with a Copy button instead of opening an email.
- `contactPhone`: optional, shown under the briefing text.

## Files

```
index.html                 hub (trident)
scheduler.html detail.html security.html   product pages (same structure)
ink.html                   pen teardown + bracelet
assets/css/sentorin.css    all styles
assets/js/core.js          clock, page transition, video autoplay on screen, briefing form
assets/js/hub.js           trident points and target readout
assets/js/ink.js           pen and bracelet scroll sequences, tap and find demos
assets/media/              app recordings (+ poster frames) and the pen film
tools/record/              scripts that recorded the app footage
```

All demo data shown on this site is synthetic. Nothing here claims CJIS compliance.
