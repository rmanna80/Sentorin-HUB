# Sentorin Hub

The website for Sentorin. The idea is an upside-down trident: **Sentorin** is the handle, and each
point is one part of a police agency's work. Each point opens into the products that do it.

| Point | What it covers | Products | Pages | Source |
|---|---|---|---|---|
| 1 **Operations** | Running the day | Scheduler, Detail | `scheduler.html`, `detail.html` | [Muster](https://github.com/rmanna80/Muster), [Sentorin-4U](https://github.com/rmanna80/Sentorin-4U) |
| 2 **Intelligence** | Working the case | NEXUS | `nexus.html` | [SENTORIN-NEXUS](https://github.com/rmanna80/SENTORIN-NEXUS) |
| 3 **Security** | Protecting the department | Perimeter, Guard | `perimeter.html`, `guard.html` | [Sentinel](https://github.com/rmanna80/Sentinel), Sentorin-Guard |
| 4 **Gear** | What officers carry | Ink, Breakline | `gear.html` | [Sentorin](https://github.com/rmanna80/Sentorin) |

### Adding a product

1. Add a line to its point in `FAMILIES` in `tools/site/build.py`. The menus and footer follow.
2. Add its text to `tools/site/products.py` and its page to `PAGES` in `build.py`.
3. Add a tile to its point in `tools/site/partials/home.html`, a card in `about.html` and a checkbox in `contact.html`.
4. Rebuild, then run `python tools/test/check_site.py`.

Other pages: `index.html` (home), `about.html` (principles and where each product stands),
`contact.html` (briefing request), `404.html`.

## What's on it

- **Home:** the trident starts beside the headline, then slides left and stays on screen while
  the four points scroll past with their products; the point you're reading lights up. Then
  *Start with your job* (pick a role, see which products matter), *How it works* (briefing to go-live), how the points
  connect, principles, FAQ and a call to action.
- **Product pages:** full-screen opening with the app's footage, a sticky section bar,
  overview with key figures, a tabbed demo player (each tab plays a real recording; the next one
  plays when it ends), who it's for, capabilities, specs, FAQ and next steps.
- **Gear:** two pinned scenes. Sentorin Ink, the pen, comes apart as you scroll with each part's
  description beside it (Outside/Cutaway switch, "Work the bolt"); then tap and find demos.
  Sentorin Breakline, the bracelet: window breaker, strike, NFC capsule and the three access
  levels. Specs and FAQ. (`ink.html` forwards to `gear.html`.)
- **Everywhere:** Products menu, full-screen phone menu, pause and enlarge buttons on every
  video, back-to-top, blackout page transition, reduced-motion support, skip link, share image
  (`assets/img/og.png`), icons, `site.webmanifest`, `sitemap.xml`, `robots.txt`.

Look: black-ops / defence styling after anduril.com and spaceforce.com, with a scrollytelling
teardown after mechanical-pencil.com. Fonts are self-hosted (SIL Open Font License).

## Editing

Pages are **built** from sources in `tools/site/`, so the header, menus and footer stay the
same on every page. Edit the sources, then rebuild:

```powershell
python tools/site/build.py
```

- Home, Gear, About, Contact, 404: `tools/site/partials/*.html` (plain HTML)
- Scheduler, Detail, NEXUS, Perimeter, Guard: `tools/site/products.py` (text for each section)
- The four points and the products under each: `FAMILIES` in `tools/site/build.py`
- Header, menus, footer, page titles and share tags: `tools/site/build.py`
- Styles: `assets/css/sentorin.css`; behaviour: `assets/js/*.js`

`SITE_URL` in `build.py` is used for share previews and the sitemap. It points at the GitHub
Pages address; change it when you move to your own domain and rebuild.

## Settings

`assets/js/config.js`:

- `contactEmail`: where briefing requests go. While it is empty, the form shows the finished
  request with a Copy button instead of opening an email.
- `contactPhone`: optional, shown on the contact page.

## Footage

- **Scheduler, Detail, NEXUS, Perimeter, Guard:** recorded from the real apps with Playwright on synthetic
  demo data (`assets/media/scheduler|detail|nexus|security|guard`). `tools/record/README.md` explains how
  to record them again when an app changes.
- **Gear:** the pen film (`assets/media/sentorin-pen.mp4`); the pen teardown and the Breakline
  bracelet are SVG scenes driven by scroll in `assets/js/gear.js`.

## Phones

Phones load a smaller copy of every clip (`name-sm.mp4`). After recording or changing a clip, run
`python tools/record/make_small.py`. Anything that moves uses transforms only, and nothing listens
to touches in a way that makes the page wait for a swipe.

## Check the site

```powershell
pip install playwright; playwright install chromium
python tools/test/check_site.py
```

Opens every page at phone, tablet and computer sizes and checks links, files, menus, scrolling and videos.

## Run it locally

```powershell
python -m http.server 8300
# open http://localhost:8300
```

## Publish on GitHub Pages

Repository **Settings → Pages → Build and deployment → Deploy from a branch → `main` / root**.
`.nojekyll` is already here.

All demo data shown on this site is synthetic. Nothing here claims CJIS compliance.
