"""Content for the Scheduler, Detail and Security pages, and the template they share.
Edit the text here, then run build.py."""
from html import escape as E

M = "assets/media/"


def frame(kind, src, label, cap_left, cap_right, auto=True, preload="none"):
    poster = src.replace(".mp4", ".jpg")
    v = (f'<video {"data-auto " if auto else ""}muted loop playsinline preload="{preload}" poster="{poster}" '
         f'aria-label="{E(label)}"><source src="{src}" type="video/mp4"></video>')
    if kind == "phone":
        return f'<div class="handset">{v}</div><p class="cap"><span class="rec">{E(cap_left)}</span></p>'
    return f'<div class="screen">{v}<div class="cap"><span class="rec">{E(cap_left)}</span><span class="sub">{E(cap_right)}</span></div></div>'


def render_product(d):
    phone = d["kind"] == "phone"
    chips = "".join(f'<li class="chip{" red" if i == 0 else ""}">{E(c)}</li>' for i, c in enumerate(d["chips"]))
    brief = f'contact.html?point={d["name"]}'
    stats = "".join(f'<div><p class="label">{E(k)}</p><b>{E(v)}</b><span>{E(t)}</span></div>' for k, v, t in d["stats"])
    n = len(d["demo"])
    tabs = "".join(
        f'<div class="p-tab" data-src="{M}{t["src"]}" data-poster="{M}{t["src"].replace(".mp4", ".jpg")}" '
        f'data-label="{E(t["title"])}" data-sub="{E(t["sub"])}">'
        f'<button type="button" class="t" aria-expanded="false"><small>{i + 1} / {n}</small>{E(t["title"])}</button>'
        f'<div class="d"><div><p>{t["text"]}</p><ul>{"".join(f"<li>{x}</li>" for x in t["points"])}</ul></div></div></div>'
        for i, t in enumerate(d["demo"]))
    first = d["demo"][0]
    player_media = frame(d["kind"], M + first["src"], first["title"], first["title"], first["sub"], auto=True)
    roles = "".join(f'<div class="role brk rv"><p class="label">{E(l)}</p><h3>{E(h)}</h3><p>{x}</p></div>' for l, h, x in d["roles"])
    caps = "".join(f"<div><h3>{t}</h3><p>{x}</p></div>" for t, x in d["caps"])
    specs = "".join(f"<tr><th>{E(k)}</th><td>{v}</td></tr>" for k, v in d["specs"])
    faq = "".join(f'<details><summary>{E(q)}</summary><div class="ans"><p>{a}</p></div></details>' for q, a in d["faq"])
    nxt = "".join(f'<a class="brk" href="{h}" data-go="Sentorin {nm}"><span><span class="label">{l}</span><strong>Sentorin {nm}</strong></span><span class="arr" aria-hidden="true"></span></a>'
                  for l, nm, h in d["next"])
    hero_media = frame(d["kind"], M + d["hero"][0], d["hero"][1], d["hero"][1], d["hero"][2], preload="metadata")
    return f"""<main id="main">
<section class="p-hero grid-bg">
  <div class="wrap">
    <div class="ph-grid{" is-phone" if phone else ""}">
      <div class="ph-copy">
        <p class="label">{d["point"]}</p>
        <h1><span class="mark">Sentorin</span>{d["name"]}</h1>
        <p class="tagline">{d["tagline"]}</p>
        <p class="lead">{d["lead"]}</p>
        <ul class="chips">{chips}</ul>
        <div class="actions"><a class="btn" href="#demo">Watch the demo <span class="arr"></span></a><a class="btn btn-ghost" href="{brief}" data-go="Request a briefing">Request a briefing</a></div>
      </div>
      <div class="ph-media">{hero_media}</div>
    </div>
  </div>
</section>
<nav class="subnav" aria-label="On this page"><div class="wrap subnav-in"><span class="nm">Sentorin {d["name"]}</span><a href="#overview">Overview</a><a href="#demo">Demo</a><a href="#roles">Who it's for</a><a href="#capabilities">Capabilities</a><a href="#specs">Specs</a><a href="#faq">FAQ</a><a class="btn btn-sm" href="{brief}" data-go="Request a briefing">Request a briefing</a></div></nav>

<section class="band" id="overview">
  <div class="wrap">
    <p class="label">Overview</p>
    <p class="big rv">{d["mission"]}</p>
    <div class="stats rv">{stats}</div>
    <p class="note">{d["stats_note"]}</p>
  </div>
</section>

<section class="band" id="demo">
  <div class="wrap">
    <div class="sec-head rv"><div><p class="label">Demo</p><h2>See it work</h2></div><p class="lead">{d["demo_lead"]}</p></div>
    <div class="player{" is-phone" if phone else ""}">
      <div class="p-tabs">{tabs}</div>
      <div class="p-media">{player_media}</div>
    </div>
  </div>
</section>

<section class="band" id="roles">
  <div class="wrap">
    <div class="sec-head rv"><div><p class="label">Who it's for</p><h2>{d["roles_title"]}</h2></div><p class="lead">{d["roles_lead"]}</p></div>
    <div class="roles3">{roles}</div>
  </div>
</section>

<section class="band" id="capabilities">
  <div class="wrap">
    <div class="sec-head rv"><div><p class="label">Capabilities</p><h2>{d["caps_title"]}</h2></div><p class="lead">{d["caps_lead"]}</p></div>
    <div class="caps rv">{caps}</div>
  </div>
</section>

<section class="band" id="specs">
  <div class="wrap spec-wrap">
    <div class="rv"><p class="label">Specs</p><h2>The details</h2></div>
    <div class="rv"><table class="spec-t">{specs}</table></div>
  </div>
</section>

<section class="band" id="faq">
  <div class="wrap faq-grid">
    <div class="rv"><p class="label">FAQ</p><h2>Questions about {d["name"]}</h2></div>
    <div class="faq rv">{faq}</div>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <p class="label">{d["conn_label"]}</p>
    <p class="big rv" style="margin-bottom:48px">{d["conn_text"]}</p>
    <div class="next">{nxt}</div>
  </div>
</section>

<section class="cta-band grid-bg">
  <div class="wrap rv">
    <p class="label">Request a briefing</p>
    <h2>{d["cta"]}</h2>
    <p class="lead">{d["cta_lead"]}</p>
    <div class="actions"><a class="btn" href="{brief}" data-go="Request a briefing">Request a briefing <span class="arr"></span></a><a class="btn btn-ghost" href="index.html#p-scheduler" data-go="Sentorin">All four points</a></div>
  </div>
</section>
</main>"""


PRODUCTS = {}

PRODUCTS["scheduler"] = dict(
    name="Scheduler", kind="phone",
    title="Sentorin Scheduler · Police scheduling that works offline",
    desc="Sentorin Scheduler: schedules, overtime, leave and notices for police departments on iPhone, Android and the web, built to keep working with no signal.",
    point="Point 1 of 4 · Codename <b>Muster</b>",
    tagline="The department's schedule, overtime list and policy manual, in every officer's pocket.",
    lead="Schedules, overtime, leave and notices for a police department, built to keep working when the network does not.",
    chips=["Version 0.6 · pilot", "iPhone", "Android", "Web"],
    hero=("scheduler/home.mp4", "Sentorin Scheduler home screen", "Demo department"),
    mission="Shift work runs on paper calendars, group texts and a sergeant's memory. <span class=\"dim\">Scheduler puts the whole department's month, the overtime list, the contract rules and the policy manual in one app that still works in a basement with no signal.</span>",
    stats=[("Platforms", "3", "iPhone, Android and the web, from one codebase"),
           ("Overtime offer", "15 min", "Each person on the list gets 15 minutes before it moves on"),
           ("Automated tests", "413", "Server, sync engine and real-browser tests"),
           ("Agencies", "Walled off", "Each agency's records separated by the database itself")],
    stats_note="Test count from the current build. Pilots run on synthetic data until security, legal, procurement and hosting reviews are complete.",
    demo_lead="Recorded in the app on a demo department. Pick a step, or let it play through.",
    demo=[
        dict(title="Home", src="scheduler/home.mp4", sub="Signed in as a sergeant",
             text="The screens officers use every shift sit on one page, in the order the department sketched them. Supervisors get their tools underneath.",
             points=["Calendar, schedule, activity sheet, vehicles, uniform, policy", "Overtime list, training, rotations, leave, payroll", "Online and sync status always at the top"]),
        dict(title="Calendar", src="scheduler/calendar.mp4", sub="December, demo department",
             text="Everyone's shifts for the month, colour-coded by shift. Tap a day to see who is on days, nights, school and dispatch.",
             points=["Filter by squad or just your own shifts", "Your working days marked", "Supervisors change shifts from here"]),
        dict(title="Overtime", src="scheduler/overtime.mp4", sub="Supervisor view",
             text="An open shift goes down the overtime list one person at a time, 15 minutes each. Nothing is assigned until a supervisor approves.",
             points=["One list by rank, then seniority", "People inside their rest hours are skipped", "Minimum staffing for every line"]),
        dict(title="Offline", src="scheduler/offline.mp4", sub="Network switched off",
             text="An officer asks for two vacation days with the phone offline. The contract rule is checked on the spot, and the request goes to the sergeant when the phone reconnects.",
             points=["Rules such as “3 off per squad; the 3rd uses a personal day”", "Changes wait safely on the phone", "One tap to sync when the network is back"]),
        dict(title="Policy", src="scheduler/policy.mp4", sub="Demo documents",
             text="The department's documents are kept on every phone, so they open with no signal. Search looks inside documents as well as titles.",
             points=["Posted by an administrator or sergeant, many files at once", "Documents can require acknowledgement", "Never stored in the source code"]),
    ],
    roles_title="Built for every rank", roles_lead="The same app, with the tools each person needs.",
    roles=[("Officers", "Your shifts, your way", "See your schedule, request time off, trade shifts and read policies, even with no signal."),
           ("Sergeants and supervisors", "Run the shift", "Fill open shifts from the overtime list, approve swaps and time off, handle sick calls and give tasks."),
           ("Command and admin", "See the whole department", "Minimum staffing, rotations, contract rules, payroll hours, training and policy acknowledgements in one place.")],
    caps_title="Everything a shift needs", caps_lead="Built from a department's own requests and field feedback from officers and sergeants.",
    caps=[("Rotations", "Build a repeating schedule from ready-made patterns."),
          ("Leave and comp time", "Balances, holidays and contract limits on time off."),
          ("Trades and swaps", "Officers trade shifts across squads; sergeants approve."),
          ("Activity sheet", "Start-of-shift checklist, tasks from the sergeant and the daily activity report."),
          ("Vehicles and equipment", "Inspections, radios and body cameras signed out and in, or issued to one person."),
          ("Uniform", "Inspection due dates and requests, with who is not done yet."),
          ("Training planner", "Suggests who should go to which class at the least overtime."),
          ("Fatigue alerts", "Warns before someone works too long; minimum staffing per line."),
          ("Alerts", "Push, text and email, each switched off until the department sets it up.")],
    specs=[("Platforms", "iPhone, Android and any modern browser"),
           ("Offline", "Schedule, policies and changes kept on the device; sync on reconnect"),
           ("Notifications", "Push, text message and email, off until configured"),
           ("Data", "PostgreSQL with row-level security on every agency table"),
           ("Customization", "Agency name, forms, rank titles and order, contract rules, policies"),
           ("Connects to", "Receives approved Detail plans as staffing requests"),
           ("Status", "Version 0.6; pilot on synthetic data")],
    faq=[("Does it really work without a signal?", "Yes. The schedule and the policy manual are kept on each phone, and changes made offline wait on the device until it reconnects. Adding Scheduler to the home screen keeps its offline data safe."),
         ("Can it follow our contract?", "Yes. Rules such as “3 off at most in a squad; the 3rd uses a personal day”, rest hours, and the overtime order by rank and seniority are set by the agency and checked as requests are made."),
         ("Which phones does it run on?", "iPhone and Android, plus any modern browser on a desktop or laptop."),
         ("Can officers trade shifts?", "Yes. Officers can trade across squads, and a supervisor approves the trade.")],
    conn_label="Connected", conn_text="Fed by Detail. <span class=\"dim\">When a commander approves a Detail plan, it arrives as a staffing request with one slot per officer, ready to go down the overtime list.</span>",
    next=[("Point 2 · Next", "Detail", "detail.html"), ("Point 4 · Field gear", "Ink", "ink.html")],
    cta="Run your next month in Scheduler", cta_lead="See it with your rotations, contract rules and overtime list.",
)

PRODUCTS["detail"] = dict(
    name="Detail", kind="screen",
    title="Sentorin Detail · Event staffing for police departments",
    desc="Sentorin Detail: event staffing planner for police departments. Draw the route, get the fewest officers, and a reason for every post.",
    point="Point 2 of 4 · Codename <b>4U</b>",
    tagline="Draw the route. Get the fewest officers, each placed where they watch the most.",
    lead="Event staffing for parades, festivals and holiday crowds, with officers on standby at the station as backup.",
    chips=["Working build", "Web", "Map-based", "Commander approval"],
    hero=("detail/route.mp4", "Drawing a parade route in Sentorin Detail", "Synthetic town"),
    mission="A flat crowd ratio sends too many officers to the wrong corners. <span class=\"dim\">Detail places each officer where they watch the most, keeps every barricaded side street within reach of someone, and explains every line of the number so a commander can defend it.</span>",
    stats=[("Demo plan", "13", "Officers on duty for a 6,000-person holiday parade"),
           ("Flat ratio", "21", "What 1 officer per 500 people would have called for"),
           ("Foot posts", "Fewest", "Found by an exact optimiser where it can finish in time"),
           ("Hand-off", "Signed", "Approved plans sent to Scheduler through a signed API")],
    stats_note="Demo figures from the recording below: a synthetic town, synthetic places and the department's default settings. Defaults are starting points, not standards.",
    demo_lead="Recorded in the app on a synthetic town. Pick a step, or let it play through.",
    demo=[
        dict(title="Draw the route", src="detail/route.mp4", sub="Synthetic town",
             text="Find the town, then click along the parade route from start to finish, or outline the event area. Draw as many areas as the event has sites.",
             points=["Routes, event areas, known posts and hotspots", "Bars, venues, transit, schools and parks looked up nearby", "Add a missing place, rename one, or mark it closed"]),
        dict(title="Describe the day", src="detail/event.mp4", sub="Holiday parade",
             text="Date, times, expected crowd, alcohol, threat level, weather and past incidents. Risky conditions shorten each officer's reach, so posts move closer together.",
             points=["Holidays and high-activity days built in", "National Weather Service forecast", "Places weighted by the hours of the event"]),
        dict(title="Calculate", src="detail/calculate.mp4", sub="13 on duty · flat ratio 21",
             text="One number with its reasons. Posts appear on the map with report and release times; tick a box to see each post's reach.",
             points=["Closures, staging, foot posts, busy places, supervisors", "Counts before, during and after, and a range for crowd size", "Keep any calculated post as your own"]),
        dict(title="Approve", src="detail/approve.mp4", sub="Shown with the repository's test stand-in for Scheduler",
             text="A commander approves and the plan is sent as a versioned staffing request, one slot per officer. Scheduler reports back the fills and overtime hours.",
             points=["Every approval versioned and kept", "Signed delivery, with the exact message shown", "After-action records over time"]),
    ],
    roles_title="Built for the commander's question", roles_lead="How many, where, and why.",
    roles=[("Command staff", "A number you can defend", "Every line of the headcount has a reason, and every approved version is kept."),
           ("Special events and patrol", "A plan in minutes", "Draw the route, check the places nearby, calculate, adjust posts and print the plan."),
           ("Scheduling", "Shifts that fill themselves", "Approved plans arrive in Scheduler as open shifts with report and release times.")],
    caps_title="Planning, end to end", caps_lead="And it keeps working when the map service is down.",
    caps=[("Several sites", "Draw every area an event uses; each gets its own crowd, density and reach."),
          ("Station standby", "Officers at a nearby station back up the detail instead of a standing reserve."),
          ("Your own places", "Bars and buildings the map lacks, saved once and used by every plan."),
          ("Risk factors", "Alcohol, holidays, night, weekends, incidents, threat level, VIPs and weather."),
          ("Shift splits", "Long details split into shifts with report and release times."),
          ("Commander control", "Lock any calculated post as your own and recalculate around it."),
          ("Print the plan", "A printable plan with posts, times and the reasons behind the number."),
          ("Plans library", "Save, reopen and copy last year's plan into this year's draft."),
          ("Cached map data", "A plan reopened tomorrow works even if the map service is slow.")],
    specs=[("Platform", "Web app for desktop and tablet"),
           ("Maps", "OpenStreetMap places and roads, cached; the department's own places"),
           ("Weather", "National Weather Service forecast (US, about 7 days ahead)"),
           ("Planning", "Parade routes, event areas, posts and hotspots; exact optimiser for foot posts"),
           ("Output", "Printable plan; versioned staffing request with a signed webhook"),
           ("Connects to", "Scheduler, through a small API; separate databases"),
           ("Status", "Working build; synthetic data")],
    faq=[("How does it decide the number?", "It places each officer where they watch the most, keeps every barricaded side street within reach, and shortens reach on risky days. The defaults and where each came from are written down, and every line of the plan says why it is there."),
         ("Do we need Scheduler to use it?", "No. Detail works on its own and prints the plan. With Scheduler, approved plans arrive as open shifts."),
         ("What if the map service is down?", "Map data for a plan is cached, and the department's own places are saved locally, so plans keep working."),
         ("Can we use our own numbers?", "Yes. Foot-post reach, closure staffing, supervisor ratio, rank titles and department dates are all in Settings.")],
    conn_label="Connected", conn_text="Hands off to Scheduler. <span class=\"dim\">Detail and Scheduler stay separate apps with separate databases. Approved plans go out; fills and overtime hours come back.</span>",
    next=[("Point 1 · Fills the shifts", "Scheduler", "scheduler.html"), ("Point 3 · Next", "Security", "security.html")],
    cta="Plan your next event in Detail", cta_lead="Bring a route and we'll staff it together in the briefing.",
)

PRODUCTS["security"] = dict(
    name="Security", kind="screen",
    title="Sentorin Security · Local-first security for agency machines",
    desc="Sentorin Security: local-first security checks, log detection and vulnerability matching for an agency's own Windows and Linux machines.",
    point="Point 3 of 4 · Codename <b>Sentinel</b>",
    tagline="Read-only checks, detection and plain-language fixes for the agency's own machines.",
    lead="A local-first security assistant. Every finding keeps its evidence, and the dashboard never leaves the building.",
    chips=["Windows + Linux", "Read-only", "Local first", "Evidence kept"],
    hero=("security/scan.mp4", "Sentorin Security running a full scan", "Demo mode"),
    mission="Small agencies rarely have a security team, but their records systems are still targets. <span class=\"dim\">Security checks each machine, scores it from a documented formula, watches the logs for attacks, and tells you in plain language what to fix first and how.</span>",
    stats=[("Demo workstation", "93", "Security score out of 100, shown with its check coverage"),
           ("Detection rules", "9", "From brute force to log clearing and protection turned off"),
           ("Integrations on", "None", "Every outside service starts off; each request is listed"),
           ("Reports", "3", "PDF, CSV and JSON with evidence and limitations")],
    stats_note="Demo figures come from Sentorin Security's demo mode, which replays a hand-written Windows 11 workstation and badges it as demo data on every screen.",
    demo_lead="Recorded in the app's demo mode. Pick a step, or let it play through.",
    demo=[
        dict(title="Scan and score", src="security/scan.mp4", sub="Demo mode",
             text="Queue a full scan and the agent runs read-only checks. The score comes with its coverage, or reads Incomplete when too few checks ran.",
             points=["Firewall, Defender, updates, UAC, accounts, encryption, Secure Boot", "Checks needing administrator rights are listed, not guessed", "Scheduled scans with quiet hours"]),
        dict(title="Findings", src="security/findings.mp4", sub="Demo mode",
             text="Each finding says what was found, why it matters and how to fix it, with the raw evidence the agent collected. Nothing is changed on the machine.",
             points=["Severity, confidence, verified or heuristic", "Plain-language explanation, no AI needed", "Owners, target dates and full history"]),
        dict(title="Detections", src="security/threats.mp4", sub="Demo mode",
             text="Rules run over Windows and Linux logs. Related alerts are grouped into incidents, with steps to investigate and what to do next.",
             points=["Brute force, and brute force followed by success", "Log clearing, admin-group changes, new accounts", "Defender detections and protection switched off"]),
        dict(title="Logs", src="security/logs.mp4", sub="Demo mode",
             text="Security-relevant events from every enrolled machine, normalised across Windows and Linux and searchable by user, address or action.",
             points=["Failed sign-ins before the successful one", "Messages shown as plain text, never run", "Statistics by device, action and severity"]),
    ],
    roles_title="Security without a security team", roles_lead="Clear enough for a small department, deep enough for IT.",
    roles=[("IT and records", "Know every machine", "Read-only checks, findings with evidence, detections and fix steps for every workstation and server."),
           ("Command", "Track the risk", "A score with its coverage, open findings by severity and reports for the council or auditors."),
           ("Small departments", "Start with what matters", "Recommended actions first, in plain language, with nothing sent outside unless you allow it.")],
    caps_title="One dashboard, nothing outsourced", caps_lead="Outside services are optional, off by default and logged when used.",
    caps=[("Vulnerabilities", "Installed software matched through OSV, Microsoft and NVD, ranked with CISA KEV and EPSS."),
          ("Email exposure", "Breach checks for addresses you own; password checks hashed in the browser."),
          ("Network", "Scans of a scope you control, TLS certificates and HTTP security headers."),
          ("Malware", "ClamAV signature scans of folders you choose. It never deletes or quarantines."),
          ("Secret scanning", "Committed API keys, private keys and risky config in your own project folders."),
          ("Field Data", "Passive Wi-Fi surveys flag access points imitating your network."),
          ("Assistant", "An optional local AI model answers from stored findings with citations."),
          ("Operations", "Scheduled scans, notifications, a tamper-evident audit log and backups."),
          ("Behaviour", "Correlates process and system telemetry into behavioural detections.")],
    specs=[("Covers", "Windows 10 and 11, and Linux (including Raspberry Pi)"),
           ("Runs on", "Your own server and machines; dashboard on the local network"),
           ("Agent", "Read-only checks; administrator checks optional"),
           ("Logs", "Windows Security, System and Defender; Linux SSH and sudo"),
           ("Vulnerability data", "OSV, Microsoft, NVD, CISA KEV, EPSS; all optional, off by default"),
           ("Reports", "PDF, CSV and JSON"),
           ("Status", "Working build; badged demo mode with replayed data")],
    faq=[("Does it change anything on our machines?", "No. Checks are read-only, and it never deletes or quarantines anything. It tells you what to fix and how; you decide."),
         ("Does any of our data leave?", "Only if you switch an integration on. Every integration starts off, and every outside request is listed on the Outbound data page."),
         ("Do we need AI to use it?", "No. Explanations and scan summaries are built by fixed rules. A local AI assistant is optional and runs on your own machine."),
         ("What does it run on?", "The server and agents run on Windows and Linux machines you control.")],
    conn_label="Connected", conn_text="Guards the rest. <span class=\"dim\">Scheduler and Detail run on agency servers and workstations. Security watches those machines, so the systems that schedule and staff the department stay patched and watched.</span>",
    next=[("Point 2 · Previous", "Detail", "detail.html"), ("Point 4 · Next", "Ink", "ink.html")],
    cta="Scan your first workstation", cta_lead="See the score, the findings and the fixes for a machine like yours.",
)

for key, d in PRODUCTS.items():
    d["title"] = d["title"]
