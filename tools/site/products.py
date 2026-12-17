"""Content for the Scheduler, Detail, NEXUS, Perimeter and Guard pages, and the template they share.
Edit the text here, then run build.py."""
import json
import os
from html import escape as E

M = "assets/media/"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def chapters(name):
    """Chapter times of a product tour (written by tools/record/cast.py next to tour.mp4), as an HTML attribute."""
    path = os.path.join(ROOT, M, name, "tour.json")
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f' data-chapters="{E(json.dumps(json.load(f), separators=(",", ":")))}"'


def frame(kind, src, label, cap_left, cap_right, auto=True, preload="none", chap=""):
    poster = src.replace(".mp4", ".jpg")
    v = (f'<video {"data-auto " if auto else ""}muted loop playsinline preload="{preload}" poster="{poster}" '
         f'aria-label="{E(label)}"{chap}><source src="{src}" type="video/mp4"></video>')
    if kind == "phone":
        return f'<div class="handset">{v}</div><p class="cap"><span class="rec">{E(cap_left)}</span></p>'
    return f'<div class="screen">{v}<div class="cap"><span class="rec">{E(cap_left)}</span><span class="sub">{E(cap_right)}</span></div></div>'


def render_product(d):
    phone = d["kind"] == "phone"
    chips = "".join(f'<li class="chip{" red" if i == 0 else ""}">{E(c)}</li>' for i, c in enumerate(d["chips"]))
    brief = f'contact.html?point={d["name"]}'
    stats = "".join(f'<div><p class="label">{E(k)}</p><b>{E(v)}</b><span>{E(t)}</span></div>' for k, v, t in d["stats"])
    n = len(d["demo"])
    def group(i, t):
        g = t.get("group")
        return f'<p class="p-group">{E(g)}</p>' if g and (i == 0 or d["demo"][i - 1].get("group") != g) else ""
    tabs = "".join(
        group(i, t) + f'<div class="p-tab" data-src="{M}{t["src"]}" data-poster="{M}{t["src"].replace(".mp4", ".jpg")}" '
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
    key = d["hero"][0].split("/")[0]
    hero_media = frame(d["kind"], M + d["hero"][0], d["hero"][1], d["hero"][1], d["hero"][2], preload="metadata",
                       chap=chapters(key) if d["hero"][0].endswith("tour.mp4") else "")
    return f"""<main id="main">
<section class="p-hero grid-bg">
  <div class="wrap">
    <div class="ph-grid{" is-phone" if phone else ""}">
      <div class="ph-copy">
        <p class="label"><a class="crumb" href="index.html#p-{d["family"][0]}" data-go="Sentorin {d["family"][1]}">{d["family"][1]}</a> · {d["point"]}</p>
        <h1><span class="mark">Sentorin</span>{d["name"]}</h1>
        <p class="tagline">{d["tagline"]}</p>
        <p class="lead">{d["lead"]}</p>
        <ul class="chips">{chips}</ul>
        <div class="actions"><a class="btn" href="#demo">See every feature <span class="arr"></span></a><a class="btn btn-ghost" href="{brief}" data-go="Request a briefing">Request a briefing</a></div>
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
    <div class="actions"><a class="btn" href="{brief}" data-go="Request a briefing">Request a briefing <span class="arr"></span></a><a class="btn btn-ghost" href="index.html#p-operations" data-go="Sentorin">All four points</a></div>
  </div>
</section>
</main>"""


PRODUCTS = {}

PRODUCTS["scheduler"] = dict(
    name="Scheduler", kind="phone",
    title="Sentorin Scheduler · Police scheduling that works offline",
    desc="Sentorin Scheduler: schedules, overtime, leave and notices for police departments on iPhone, Android and the web, built to keep working with no signal.",
    family=("operations", "Operations"), point="Scheduling",
    tagline="The department's schedule, overtime list and policy manual, in every officer's pocket.",
    lead="Schedules, overtime, leave and notices for a police department, built to keep working when the network does not.",
    chips=["Version 0.6 · pilot", "iPhone", "Android", "Web"],
    hero=("scheduler/tour.mp4", "Sentorin Scheduler tour, recorded in the app", "Demo department"),
    mission="Shift work runs on paper calendars, group texts and a sergeant's memory. <span class=\"dim\">Scheduler puts the whole department's month, the overtime list, the contract rules and the policy manual in one app that still works in a basement with no signal.</span>",
    stats=[("Platforms", "3", "iPhone, Android and the web, from one codebase"),
           ("Overtime offer", "15 min", "Each person on the list gets 15 minutes before it moves on"),
           ("Automated tests", "413", "Server, sync engine and real-browser tests"),
           ("Agencies", "Walled off", "Each agency's records separated by the database itself")],
    stats_note="Test count from the current build. Pilots run on synthetic data until security, legal, procurement and hosting reviews are complete.",
    demo_lead="Fifteen clips recorded in the app on a demo department, one for each part of it. Pick one, or let them play through.",
    demo=[
        dict(group="Every officer", title="Shift home", src="scheduler/home.mp4", sub="Signed in as a sergeant",
             text="Everything an officer opens during a shift sits on one page, in the order the department sketched it. Supervisors get their tools underneath, and the sync status is always at the top.",
             points=["Calendar, schedule, activity sheet, vehicles, uniform, policy", "Overtime list, training, rotations, leave, payroll, agency rules, devices", "Online or offline, and when it last synced"]),
        dict(group="Every officer", title="Calendar", src="scheduler/calendar.mp4", sub="December, demo department",
             text="Everyone's shifts for the month, colour-coded by shift. Tap a day to see who is on days, nights, school and dispatch.",
             points=["Filter by squad or just your own shifts", "Your working days marked", "Supervisors change shifts from here"]),
        dict(group="Every officer", title="My schedule", src="scheduler/schedule.mp4", sub="Signed in as an officer",
             text="An officer's next shift, the shifts after it, and one place to ask for time off, extra hours or a trade.",
             points=["Next shift with beat and squad", "Day off, extension and trade requests", "Requests go to a supervisor; nothing changes until approved"]),
        dict(group="Every officer", title="Offline", src="scheduler/offline.mp4", sub="Network switched off",
             text="An officer asks for two vacation days with the phone offline. The contract rule is shown on the spot, and the request goes to the sergeant when the phone reconnects.",
             points=["Rules such as “3 off per squad; the 3rd uses a personal day”", "Changes wait safely on the phone", "One tap to sync when the network is back"]),
        dict(group="Every officer", title="Policy", src="scheduler/policy.mp4", sub="Demo documents",
             text="The department's documents are kept on every phone, so they open with no signal. Search looks inside documents as well as titles.",
             points=["Posted by an administrator or sergeant, many files at once", "Documents can require acknowledgement", "Never stored in the source code"]),
        dict(group="Every officer", title="Mailbox", src="scheduler/mailbox.mp4", sub="Alerts and messages",
             text="Requests waiting on you come first, then alerts: a vehicle problem, a uniform request, a vacation request. Messages go to a squad or one person.",
             points=["What is waiting for you, at the top", "Messages to squads or people", "Kept as department records: never edited or deleted"]),
        dict(group="Supervisors", title="Overtime", src="scheduler/overtime.mp4", sub="Supervisor view",
             text="An open shift goes down the overtime list one person at a time, 15 minutes each. Nothing is assigned until a supervisor approves.",
             points=["One list by rank, then seniority", "People inside their rest hours are skipped", "Minimum staffing for every line"]),
        dict(group="Supervisors", title="Activity sheet and tasks", src="scheduler/tasks.mp4", sub="Sergeant's view",
             text="A sergeant gives a squad a task for the day and sees whether it was done. The daily activity reports from the squad arrive for review.",
             points=["Start-of-shift checklist", "Tasks by squad and day, marked done by officers", "Calls, stops, citations and reports; reviewed and signed"]),
        dict(group="Supervisors", title="Vehicles", src="scheduler/vehicles.mp4", sub="Signing out Car 15",
             text="Who has which car, which are free and which are out of service. Taking a car starts with its inspection; anything not OK goes to the supervisor.",
             points=["Lights and siren, tires, fuel, first aid kit, rear seat, mileage", "Out of service with the reason", "Radios and body cameras signed out the same way"]),
        dict(group="Supervisors", title="Uniform", src="scheduler/uniform.mp4", sub="Inspections and requests",
             text="Inspection due dates for each officer or for everyone, requests for new items, and the inspections waiting for a sergeant's review.",
             points=["Set a date for everyone or by officer", "Requests marked ordered, issued or declined with a note", "Who is not done yet"]),
        dict(group="Supervisors", title="Training planner", src="scheduler/training.mp4", sub="CPR and first aid",
             text="Who still needs a class this year, and who should go to each session: people already on duty first, then whoever costs the least overtime.",
             points=["Done, booked and still needed for every person", "Seats per session", "Overtime estimate for each person sent"]),
        dict(group="Supervisors", title="Rotations", src="scheduler/rotations.mp4", sub="Pitman 2-2-3",
             text="Build a repeating schedule from a ready-made pattern, preview it with any blocking problems, then create drafts. Officers see nothing until it is published.",
             points=["Ready-made patterns such as Pitman 2-2-3, or your own", "Squads or single officers, with offsets", "Drafts first; publishing is a separate step"]),
        dict(group="Supervisors", title="Leave balances", src="scheduler/leave.mp4", sub="Every person",
             text="Vacation, holiday, sick, personal and comp time for every person, with the holiday calendar. Every change is recorded with who made it and why.",
             points=["Search by person", "Balances checked when time off is asked for", "A full history of changes"]),
        dict(group="Administration", title="Agency rules", src="scheduler/rules.mp4", sub="Set by the department",
             text="What officers can see, rest hours, overtime rate, comp time, fatigue alerts and the order of the overtime list, all set by the agency.",
             points=["Own shifts, own squad or the whole agency", "Fatigue alerts: hours in 7 days, days in a row", "Overtime order: rotating, seniority, or rank then seniority"]),
        dict(group="Administration", title="Devices and accounts", src="scheduler/devices.mp4", sub="Administrator view",
             text="Every phone and computer holding department data. Revoking one signs it out and erases its copy the next time it connects.",
             points=["Last user and last sync for each device", "Changes the server refused, if any", "Push, text and email status"]),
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
    next=[("Also in Operations", "Detail", "detail.html"), ("Intelligence", "NEXUS", "nexus.html")],
    cta="Run your next month in Scheduler", cta_lead="See it with your rotations, contract rules and overtime list.",
)

PRODUCTS["detail"] = dict(
    name="Detail", kind="screen",
    title="Sentorin Detail · Event staffing for police departments",
    desc="Sentorin Detail: event staffing planner for police departments. Draw the route, get the fewest officers, and a reason for every post.",
    family=("operations", "Operations"), point="Event staffing",
    tagline="Draw the route. Get the fewest officers, each placed where they watch the most.",
    lead="Event staffing for parades, festivals and holiday crowds, with officers on standby at the station as backup.",
    chips=["Working build", "Web", "Map-based", "Commander approval"],
    hero=("detail/tour.mp4", "Sentorin Detail tour, recorded in the app", "Synthetic town"),
    mission="A flat crowd ratio sends too many officers to the wrong corners. <span class=\"dim\">Detail places each officer where they watch the most, keeps every barricaded side street within reach of someone, and explains every line of the number so a commander can defend it.</span>",
    stats=[("Demo plan", "18", "On duty for a 6,000-person New Year's Eve parade with alcohol served"),
           ("Flat ratio", "30", "The app's comparison: 1 officer per 500 people, before placement"),
           ("Foot posts", "Fewest", "Found by an exact optimiser where it can finish in time"),
           ("Hand-off", "Signed", "Approved plans sent to Scheduler through a signed API")],
    stats_note="Demo figures from the recording below: a synthetic town, synthetic places and the department's default settings. Defaults are starting points, not standards.",
    demo_lead="A whole plan, start to finish, recorded in the app on a synthetic town. Pick a step, or let it play through.",
    demo=[
        dict(group="Draw the event", title="Find the town", src="detail/find.mp4", sub="Synthetic town",
             text="Search for a town or address and the map flies there. Roads and places for the area are looked up and cached.",
             points=["OpenStreetMap search", "Map data cached for each plan", "Works on a synthetic town for demos"]),
        dict(group="Draw the event", title="Parade route", src="detail/route.mp4", sub="Main Street",
             text="Click along the route from start to finish. The route's length appears with the crowd depth on each side, which you can change.",
             points=["Any number of routes and areas", "Length shown for every route", "Edit or remove shapes later"]),
        dict(group="Draw the event", title="Event area", src="detail/area.mp4", sub="Town Green",
             text="Outline a site the event uses. Each area is planned on its own, with its share of the crowd or a figure you give it.",
             points=["Several sites per event", "Crowd per area", "Close roads into an area"]),
        dict(group="Draw the event", title="Posts and hotspots", src="detail/posts.mp4", sub="Command post, theatre let-out",
             text="Add the posts you already know you need, with their type and officers, and mark spots you know get busy.",
             points=["Fixed, traffic, entry and command posts", "Hotspots weighted from 1 to 5", "Named on the map and in the list"]),
        dict(group="Describe it", title="When and what", src="detail/details.mp4", sub="New Year's Eve, 6,000 people",
             text="Date, times, crowd, density, past incidents, threat level, weather, alcohol and VIPs. The date is recognised as New Year's Eve, a high-activity day.",
             points=["Holidays and high-activity days built in", "National Weather Service forecast", "Notes for the commander"]),
        dict(group="Describe it", title="Places nearby", src="detail/places.mp4", sub="Bars, venues, transit",
             text="Places near the drawing, grouped by kind. Untick one to leave it out of this plan, mark one closed for good, or add a bar the map is missing.",
             points=["Bars, venues, attractions, transit, schools, parks", "Corrections saved for every plan", "Places weighted by the hours of the event"]),
        dict(group="Plan", title="Calculate", src="detail/calculate.mp4", sub="18 on duty · flat ratio 30",
             text="One number for the busiest time, with a range for crowd size. Posts appear on the map; tick a box to see each post's reach.",
             points=["Closures, staging, foot posts, busy places, supervisors", "Station standby instead of a standing reserve", "Exact optimiser for the fewest foot posts"]),
        dict(group="Plan", title="The reasons", src="detail/reasons.mp4", sub="Every line explained",
             text="The crowd, the risk factors and how they combine, the counts before, during and after, the checks, and every post with its report and release times.",
             points=["Risk factors multiply, up to a cap", "Before, during and dispersal counts", "Warnings when a commander should take a look"]),
        dict(group="Plan", title="Keep a post", src="detail/keep.mp4", sub="Commander control",
             text="Click a post to find it on the map, then keep it as your own. It stays put, and the next calculation plans around it.",
             points=["Drag kept posts with Edit shapes", "Change their officers", "Recalculate in seconds"]),
        dict(group="Approve", title="Save and reopen", src="detail/save.mp4", sub="Plans library",
             text="Name the plan and save it. The library lists every plan with its date and status; open one, or copy last year's into a new draft.",
             points=["Draft, approved, changed or cancelled", "Copy a plan as a new draft", "Drafts also kept in the browser"]),
        dict(group="Approve", title="Approve and send", src="detail/approve.mp4", sub="Shown with the repository's test stand-in for Scheduler",
             text="A commander approves by name and rank, and the plan goes out as a versioned staffing request, one slot per officer. The exact message is one click away.",
             points=["Every approval versioned and kept", "Signed delivery to Scheduler", "Cancel a plan and the shifts are released"]),
        dict(group="Department", title="Settings", src="detail/settings.mp4", sub="Your numbers",
             text="Every default the planner uses is the department's to change: reach, coverage, closures, ratios, shift lengths, rank titles and the weight of each kind of place.",
             points=["Restore the default numbers any time", "Calibration from after-action records", "Rank titles sent with every request"]),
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
    next=[("Also in Operations · Fills the shifts", "Scheduler", "scheduler.html"), ("Intelligence", "NEXUS", "nexus.html")],
    cta="Plan your next event in Detail", cta_lead="Bring a route and we'll staff it together in the briefing.",
)

PRODUCTS["nexus"] = dict(
    name="NEXUS", kind="screen",
    title="Sentorin NEXUS · Case evidence, cross-checked and cited",
    desc="Sentorin NEXUS puts a case's photos, documents, recordings and records in one place, points out conflicts and gaps, and shows the source for every finding. It runs on your own machines.",
    family=("intelligence", "Intelligence"), point="Case evidence",
    tagline="Everything in the case, in one place, with the source for every finding.",
    lead="NEXUS reads a case's photos, documents, recordings and spreadsheets on your own computer. It points a detective at what conflicts, what's missing and what connects.",
    chips=["Runs on your machines", "Every finding cited", "People decide", "Prototype"],
    hero=("nexus/tour.mp4", "Sentorin NEXUS tour, recorded in the app", "Fictional case"),
    mission="The detail that matters is often on page forty, or in the background of a photo. <span class=\"dim\">NEXUS goes through all of it the same way every time, and puts what it finds in front of a person, with the exact source beside it. It doesn't decide what happened, and it never scores or ranks people.</span>",
    stats=[("Files in the demo case", "90", "Photos, documents, records, audio and video, all fictional"),
           ("Report types", "12", "As PDF, Word, CSV or JSON, marked draft until approved"),
           ("Outside services", "None", "Once installed, it needs no internet"),
           ("Sources shown", "Every", "The page, photo area, video frame or moment in a recording")],
    stats_note="NEXUS is a prototype. Everything shown here is a fictional case. It hasn't had an independent security review, and it makes no compliance claim.",
    demo_lead="Nine clips recorded in the real app on a fictional warehouse break-in. Pick one, or let them play through.",
    demo=[
        dict(group="The case", title="Where the case stands", src="nexus/overview.mp4", sub="What's done, what's next",
             text="The front page of a case: how much has been read, what needs a person's attention, and the next step. One button goes through everything again when evidence is added.",
             points=["Four stages, from adding evidence to the report", "Says what couldn't be read, not only what could", "Every file keeps its fingerprint and custody record"]),
        dict(group="What NEXUS finds", title="Statements that disagree", src="nexus/conflicts.mp4", sub="Both passages, side by side",
             text="The alarm log says the rear door opened at 21:12. A neighbor says 21:55. NEXUS puts both sentences next to each other and leaves the question to the detective.",
             points=["Times, dates, amounts, colors and counts", "The original wording, not a summary", "A conflict isn't treated as a lie"]),
        dict(group="What NEXUS finds", title="Straight to the source", src="nexus/findings.mp4", sub="One click to the exact sentence",
             text="Open a finding and it shows the evidence, other explanations that fit, and how to check it. Click the source, and the document opens with the sentence highlighted.",
             points=["Unverified until a person reviews it", "Other explanations listed every time", "The reviewer's notes stay with the decision"]),
        dict(group="What NEXUS finds", title="The timeline", src="nexus/timeline.mp4", sub="Every time in the evidence",
             text="Reported events, camera times and file dates in one list, with the original wording kept. Times that can't both be right, and stretches with nothing recorded, are called out.",
             points=["Camera clocks aren't taken as fact", "Gaps shown, never filled in", "Choose which kinds of times to show"]),
        dict(group="What NEXUS finds", title="What connects", src="nexus/graph.mp4", sub="Documents, places, numbers",
             text="A map of how documents, photos, places and reference numbers relate. Solid lines are in the evidence. Dashed lines are only possible.",
             points=["Pick two items to find the path between them", "Open the source behind any line", "Being well connected proves nothing, and it says so"]),
        dict(group="Testing ideas", title="Two theories, same evidence", src="nexus/theory.mp4", sub="Supports, contradicts, not addressed",
             text="Write down what might have happened, then write another version. NEXUS checks each claim against the same evidence and shows which items actually tell the two apart.",
             points=["No score, and no winner", "Lists claims that nothing supports", "Catches a theory that only fits half the evidence"]),
        dict(group="Testing ideas", title="Ask the case", src="nexus/ask.mp4", sub="Quotes, or it says it doesn't know",
             text="Ask in plain words and the answer comes back as quotes from the evidence, with the source for each. If nothing in the case covers the question, it says so.",
             points=["Uses this case only", "Shows both sides when statements disagree", "Won't guess"]),
        dict(group="Handing it on", title="Case briefing", src="nexus/briefing.mp4", sub="For someone joining the case",
             text="What to read first and why, which conflicts nobody has settled, and what's mentioned but missing. Useful for a handover, or for a supervisor catching up.",
             points=["Built from what's recorded in the case", "Missing attachments listed by name", "What's decided, and what's still to do"]),
        dict(group="Handing it on", title="Reports and disclosure", src="nexus/report.mp4", sub="Draft until approved",
             text="Twelve kinds of report, each marked as a draft until someone with approval rights signs off. A disclosure package puts every original and every finding in one file.",
             points=["PDF, Word, CSV or JSON", "Every export is logged", "Rejected findings are included too"]),
    ],
    roles_title="Built for the people working the case", roles_lead="Every screen says what it's for and what it can't tell you.",
    roles=[("Detectives", "Find what doesn't line up", "Conflicting statements, gaps in the timeline and missing attachments, each with the place to go and check."),
           ("Crime analysts", "Read the records", "Payments, calls and messages read as tables, and one index of every phone number, account and name in the case."),
           ("Supervisors", "Take over a case", "A briefing on what to read first, what's unresolved and what's still to do, and a record of who reviewed what.")],
    caps_title="From evidence to report", caps_lead="Fixed rules and small models that run on your own computer do the reading. People do the deciding.",
    caps=[("Evidence vault", "Originals are stored once and never changed, each with a fingerprint and a chain of custody."),
          ("Reads the files", "Text in photos and scans, documents by page, speech in recordings, and key frames in video."),
          ("Conflicts and gaps", "Statements that disagree, times that can't both be right, and stretches with nothing recorded."),
          ("Repeats aren't proof", "Documents that copy each other are grouped, so repetition doesn't look like agreement."),
          ("Test a theory", "Write what you think happened and see what supports it, what conflicts, and what nothing covers."),
          ("Ask the case", "Answers are quoted from the evidence. If the evidence doesn't cover it, NEXUS says so."),
          ("Leads and tasks", "Work people have decided on, with an owner, a due date and a written outcome."),
          ("Disclosure package", "Every original, a list of fingerprints, the custody log and every finding in one file."),
          ("Nothing erased", "Corrections are added beside the original. Replaced findings are marked, not deleted.")],
    specs=[("Runs on", "Your own Linux server or workstation; opens in Chrome on a desktop"),
           ("Reads", "Photos, PDFs and documents, spreadsheets, audio and video"),
           ("Network", "No internet needed once installed; no outside services"),
           ("Storage", "Originals never altered; encryption on disk is available"),
           ("Findings", "Unverified until a person reviews them"),
           ("Won't do", "Decide guilt, score or rank people, recommend arrests, or identify anyone by face or voice"),
           ("Known limits", "English only; no handwriting; machine transcripts need checking by a person"),
           ("Status", "Prototype; fictional data only")],
    faq=[("Does it tell us who did it?", "No. It shows what's in the evidence, where things conflict and what's missing. It doesn't determine guilt, score people or recommend an arrest."),
         ("Can it make mistakes?", "Yes. Text read from photos and machine transcripts contain errors, and it misses conflicts worded very differently. That's why every finding shows its source and stays unverified until a person checks it."),
         ("Does the evidence leave our building?", "No. The reading and the analysis run on your own machines, and NEXUS contacts no outside service."),
         ("Can we use it on a real case?", "Not yet. It's a prototype and hasn't had an independent security review. Pilots use fictional data until your own reviews are done.")],
    conn_label="In the family", conn_text="Intelligence is for working the case. <span class=\"dim\">NEXUS is the first product in it. It keeps its own data and runs on its own, apart from scheduling and security.</span>",
    next=[("Safer AI use", "Guard", "guard.html"), ("Running the day", "Detail", "detail.html")],
    cta="See NEXUS work a case", cta_lead="We'll walk through a fictional case from the first upload to the report.",
)

PRODUCTS["perimeter"] = dict(
    name="Perimeter", kind="screen",
    title="Sentorin Perimeter · Local-first security for agency machines",
    desc="Sentorin Perimeter: local-first security checks, log detection and vulnerability matching for an agency's own Windows and Linux machines.",
    family=("security", "Security"), point="Cybersecurity",
    tagline="Read-only checks, detection and plain-language fixes for the agency's own machines.",
    lead="A local-first security assistant. Every finding keeps its evidence, and the dashboard never leaves the building.",
    chips=["Windows + Linux", "Read-only", "Local first", "Evidence kept"],
    hero=("security/tour.mp4", "Sentorin Perimeter tour, recorded in the app", "Demo mode"),
    mission="Small agencies rarely have a security team, but their records systems are still targets. <span class=\"dim\">Perimeter checks each machine, scores it from a documented formula, watches the logs for attacks, and tells you in plain language what to fix first and how.</span>",
    stats=[("Demo workstation", "93", "Security score out of 100, shown with its check coverage"),
           ("Detection rules", "12", "From brute force to log clearing and protection turned off"),
           ("Integrations on", "None", "Every outside service starts off; each request is listed"),
           ("Reports", "3", "PDF, CSV and JSON with evidence and limitations")],
    stats_note="Demo figures come from Sentorin Perimeter's demo mode, which replays a hand-written Windows 11 workstation and badges it as demo data on every screen.",
    demo_lead="Fifteen clips recorded in the app's demo mode, from the first scan to the audit log. Pick one, or let them play through.",
    demo=[
        dict(group="Posture", title="Sign in", src="security/signin.mp4", sub="Local account",
             text="A local account on the agency's own server. Nothing is sent to the internet to sign in, and a forgotten password is reset from the server itself.",
             points=["Runs on your own computer or server", "Every sign-in is written to the audit log", "Demo mode badged on every page"]),
        dict(group="Posture", title="Run a scan", src="security/scan.mp4", sub="Full scan · 34 checks",
             text="Queue a full scan and the agent picks it up, check by check. Checks that need administrator rights are listed as skipped, never guessed.",
             points=["Firewall, Defender, updates, UAC, accounts, encryption, Secure Boot", "Progress updates every two seconds", "Export the scan as JSON"]),
        dict(group="Posture", title="Score and posture", src="security/overview.mp4", sub="93 / 100",
             text="A score from a documented formula, shown with its check coverage. It reads Incomplete when too few checks ran. Below it: findings by severity and what to fix first.",
             points=["Threat level and open alerts", "Recommended actions, most urgent first", "Device health at a glance"]),
        dict(group="Posture", title="Findings", src="security/findings.mp4", sub="perfboost.exe in Temp",
             text="What was found, why it matters and how to fix it, with the evidence the agent collected. A plain-language explanation is built by fixed rules, with no AI.",
             points=["Severity, confidence, verified or heuristic", "Status changes with a note and full history", "Owners and target dates"]),
        dict(group="Posture", title="Software inventory", src="security/software.mp4", sub="Installed programs",
             text="Every installed program with its version, ready to be matched against public vulnerability data when those sources are switched on.",
             points=["Search by name or publisher", "Known-exploited and fix-available counts", "OSV, Microsoft and NVD, each optional"]),
        dict(group="Posture", title="Device", src="security/device.mp4", sub="RECORDS-01",
             text="One machine's score, threat level, CPU, memory and disk, system details, open findings and recent scans.",
             points=["Scan now, rename or revoke", "Health charts over time", "All findings for the device"]),
        dict(group="Detection", title="Threat detection", src="security/threats.mp4", sub="12 detection rules",
             text="An alert explains what happened, how to investigate and what to do, with the matching log events. The rules themselves are listed with their triggers and an on/off switch.",
             points=["Brute force, log clearing, new admins and accounts", "Defender detections and protection turned off", "Triage status and notes"]),
        dict(group="Detection", title="Behavior", src="security/behavior.mp4", sub="Office → PowerShell chain",
             text="Process and system telemetry correlated into one detection: an Office document launched PowerShell, which reached the internet and turned off protection. The evidence explains why it fired.",
             points=["MITRE ATT&CK techniques", "Process tree and triggering events", "Nothing is remediated automatically"]),
        dict(group="Detection", title="Logs and events", src="security/logs.mp4", sub="Windows Defender and System",
             text="Security events from every enrolled machine, normalised across Windows and Linux. Search by message, user, address or process and open any event for its fields.",
             points=["Filter by severity, category, action and date", "Alerts that include the event", "Messages shown as plain text, never run"]),
        dict(group="Detection", title="Network", src="security/network.mp4", sub="Exposure and scan scope",
             text="Listening ports, network interfaces, DNS and Wi-Fi security from the last scan. Network scans can only reach the ranges you add to the scope.",
             points=["What each device exposes", "Scope by network range or host", "Nothing scanned outside the scope"]),
        dict(group="Operations", title="Scheduled scans", src="security/schedule.mp4", sub="Daily full scan",
             text="A daily full scan keeps the score, the inventory and the logs current. A scan the agent misses is reported as missed.",
             points=["Daily, at the time you choose", "In the agency's time zone", "Switch a schedule on or off"]),
        dict(group="Operations", title="Analytics and reports", src="security/reports.mp4", sub="CSV export",
             text="Trends from stored data: score history, findings by week, alerts per day, device health and scan outcomes. Reports come as PDF, CSV or JSON with a SHA-256.",
             points=["A metric with no data says so", "7 days to a year", "Reports saved in the app's reports folder"]),
        dict(group="Operations", title="Offline explanations", src="security/assistant.mp4", sub="No AI needed",
             text="Summarise a scan in plain words and read a CVSS vector metric by metric, built by fixed rules. An optional local AI model can chat about stored data, with citations.",
             points=["What ran, what was skipped and why", "Every CVSS metric explained", "Local model off by default"]),
        dict(group="Operations", title="Audit log", src="security/audit.mp4", sub="Tamper check",
             text="Every action is logged with a hash of the entry before it. Verifying recomputes the whole chain, so an edited or deleted entry shows up as a break.",
             points=["Who did what, and when", "Details for each entry", "Notifications and data retention settings"]),
        dict(group="Operations", title="Integrations", src="security/integrations.mp4", sub="All off by default",
             text="Every outside service Perimeter could contact, what it is used for and exactly what would leave the computer. Each is off until you switch it on.",
             points=["OSV, NVD, CISA KEV, EPSS, Microsoft, HIBP", "API keys stored on the server", "Outbound data log of every request"]),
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
          ("Behaviour", "Correlates process and system telemetry into behavioural detections."),
          ("Guard", "Keeps case details out of ChatGPT and other AI websites. <a href=\"guard.html\" data-go=\"Sentorin Guard\">See Sentorin Guard</a>.")],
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
    conn_label="Connected", conn_text="Guards the rest. <span class=\"dim\">Scheduler and Detail run on agency servers and workstations. Perimeter watches those machines, so the systems that schedule and staff the department stay patched and watched.</span>",
    next=[("Also in Security", "Guard", "guard.html"), ("What officers carry", "Gear", "gear.html")],
    cta="Scan your first workstation", cta_lead="See the score, the findings and the fixes for a machine like yours.",
)

PRODUCTS["guard"] = dict(
    name="Guard", kind="screen",
    title="Sentorin Guard · Keeps case details out of AI websites",
    desc="Sentorin Guard checks what officers type into ChatGPT and other AI websites, and stops case numbers, dates of birth and other confidential details before they're sent.",
    family=("security", "Security"), point="Safer AI use",
    tagline="Stops case details before they reach an AI website.",
    lead="Officers already use AI to clean up reports and write emails. Guard reads the message on the officer's own computer, and steps in before case details are sent.",
    chips=["Chrome + Edge", "Chief sets the rules", "Supervisor log", "Words never stored"],
    hero=("guard/tour.mp4", "Sentorin Guard tour, recorded in the app", "Demo data"),
    mission="One pasted report can put a victim's name and date of birth on someone else's servers. <span class=\"dim\">Guard catches it first. The chief decides what's blocked and what's only a warning, officers get one plain sentence and two buttons, and supervisors see what was sent past a warning.</span>",
    stats=[("Kinds of detail", "13", "From case numbers to files and screenshots"),
           ("Settings for each", "3", "Off, warn or block"),
           ("AI websites", "13", "Including ChatGPT, Copilot, Gemini and Claude"),
           ("Words stored", "None", "The log holds the kind of detail, never the message")],
    stats_note="Guard is a working prototype. Everything shown here was recorded with made-up people and messages.",
    demo_lead="Seven clips recorded in the real add-on and station. Pick one, or let them play through.",
    demo=[
        dict(group="Officer", title="Blocked before it sends", src="guard/block.mp4", sub="Case number and date of birth",
             text="The officer presses Send and nothing leaves. A pop-up says what was found, and the page waits until the officer removes it or goes back to edit. For anything the chief has blocked, there's no Send anyway button.",
             points=["Works with Enter and with the Send button", "A second check on what the website itself tries to send", "Nothing leaks while the message is being typed"]),
        dict(group="Officer", title="Taken out in one click", src="guard/takeout.mp4", sub="Names become [PERSON 1]",
             text="Guard swaps each detail for a plain stand-in, so the AI can still help with the writing. The officer reads it over and sends it.",
             points=["The same person gets the same stand-in every time", "The rest of the message stays as typed", "Or edit it by hand"]),
        dict(group="Officer", title="A warning", src="guard/warn.mp4", sub="Send anyway, on the record",
             text="Some things are only worth a second look, like a name in a thank you letter. A small bar appears above the message. The officer can keep typing, take the name out or send it anyway, and the bar says up front that a supervisor will see that they did.",
             points=["One sentence and two buttons", "No training needed", "A practice page to try it safely"]),
        dict(group="Supervisor", title="Needs review", src="guard/look.mp4", sub="Who, when and what kind",
             text="Each line is an officer who sent past a warning. The supervisor sees who, when, which website and what kind of detail it was. They don't see the words, so they ask, then mark it reviewed.",
             points=["A short list, not a wall of alerts", "Records who reviewed it and when", "Each person has their own sign-in"]),
        dict(group="Supervisor", title="Activity log and tamper check", src="guard/log.mp4", sub="Every entry chained",
             text="Every block, warning and rule change is written down with a fingerprint of the entry before it. One button checks the whole log, so an edited or deleted entry shows up.",
             points=["Filter by officer", "Download as a spreadsheet", "Rule changes show who made them"]),
        dict(group="Chief", title="Set the rules", src="guard/rules.mp4", sub="Off, warn or block",
             text="Each kind of detail has three settings. Add the department's own rules by typing one example, like an informant number, and Guard catches every number with the same shape.",
             points=["Your own case number format", "Certain words, like an operation name", "Every computer gets changes within a minute"]),
        dict(group="Chief", title="The month on one page", src="guard/month.mp4", sub="How much, and how often",
             text="How much AI the department used, on which websites, what Guard found, and how often a warning was passed. It prints.",
             points=["By kind of detail", "By website and by officer", "Any of the last twelve months"]),
    ],
    roles_title="Built for departments with no IT team", roles_lead="If someone can send an email, they can use this.",
    roles=[("Officers", "Nothing to learn", "It stays out of the way until something is found, then says so in one plain sentence."),
           ("Sergeants", "Know who to talk to", "A short list of who sent past a warning, so a quiet word can do the rest."),
           ("Chief or sheriff", "Your rules, not ours", "You decide what's blocked, what's a warning and what your department's own rules are.")],
    caps_title="Checked on the computer, not in the cloud", caps_lead="Fixed rules do the checking. No AI reads the message, and no message leaves the computer to be checked.",
    caps=[("Case details", "Case, warrant and court file numbers, dates of birth, Social Security and driver's license numbers, state and FBI numbers."),
          ("People and places", "Names, street addresses, phone numbers, email addresses, plates and VINs."),
          ("Files and screenshots", "They can't be read, so the chief decides whether to block them or warn."),
          ("Your own rules", "Number formats and words that only your department would know."),
          ("Works alone", "Keeps checking when the station is off, and sends its notes when it's back."),
          ("Missing computers", "Shows any connected computer that hasn't checked in for a day.")],
    specs=[("Runs in", "Chrome and Edge on a computer"),
           ("Station", "One office computer with Python; its pages open only on that computer"),
           ("Covers", "ChatGPT, Microsoft Copilot, Gemini, Claude, Perplexity, Grok, Meta AI, DeepSeek, Poe, Mistral, NotebookLM and Google AI Studio"),
           ("Doesn't cover", "Phones, desktop AI apps, live voice chats with AI, and browsers without the add-on"),
           ("Link to the station", "Encrypted; only the station can open a note"),
           ("Log", "Officer, time, website, kind of detail and what happened; never the message"),
           ("Status", "Prototype; synthetic data")],
    faq=[("Can an officer get around it?", "Not by pressing Send again. But someone determined could reword the message, or use a phone or a browser without Guard. A department also needs a written rule, and should lock the add-on onto its computers."),
         ("Can the supervisor read the message?", "No. The message never leaves the officer's computer. The supervisor sees who, when, which website and what kind of detail was found."),
         ("Will it catch everything?", "No. It looks for patterns and names, so a description like \"the mayor's son\" gets through. It lowers the risk; it doesn't replace a policy."),
         ("Is it ready for real case information?", "Not yet. It's a prototype tested on made-up data. Security, legal and CJIS reviews come before real use.")],
    conn_label="Connected", conn_text="Part of Security. <span class=\"dim\">Perimeter watches the agency's machines. Guard watches one door on them: what gets typed into an AI website.</span>",
    next=[("Also in Security", "Perimeter", "perimeter.html"), ("What officers carry", "Gear", "gear.html")],
    cta="Try to get a case number past it", cta_lead="Bring your case number format. We'll set the rule together and you can try to beat it.",
)

for key, d in PRODUCTS.items():
    d["title"] = d["title"]
