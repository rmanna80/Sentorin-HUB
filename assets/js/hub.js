/* Hub: draws the four tines of the inverted trident, lights the one you point at,
   and fills the target readout. Idle, it sweeps the points one by one. */
{
  const POINTS = [
    { x: 136, outer: true, href: "scheduler.html", name: "Scheduler", code: "Codename Muster", status: "Version 0.6 · pilot",
      line: "Schedules, overtime, leave and notices, on iPhone, Android and the web. Keeps working when the network does not.",
      facts: ["Overtime list by rank, then seniority", "Contract rules checked on every request", "Offline first, syncs on reconnect"] },
    { x: 310, outer: false, href: "detail.html", name: "Detail", code: "Codename 4U", status: "Planner · working build",
      line: "Draw the route or event area. Get the fewest officers, each placed where they watch the most.",
      facts: ["Map-drawn routes and event areas", "A reason on every line of the headcount", "Approved plans go to Scheduler"] },
    { x: 490, outer: false, href: "security.html", name: "Security", code: "Codename Sentinel", status: "Windows + Linux",
      line: "Read-only checks, log watching and vulnerability matching on the agency's own machines.",
      facts: ["Findings kept with their evidence", "Detections grouped into incidents", "Nothing leaves unless you allow it"] },
    { x: 664, outer: true, href: "ink.html", name: "Ink", code: "Pen + bracelet", status: "Hardware rev 0.3 · prototype",
      line: "A pen you can't lose that hands over your card with a tap, and a bracelet that breaks glass and carries an emergency profile.",
      facts: ["Bluetooth locator + NFC card", "Cuff key built into the bolt", "Three levels of emergency access"] },
  ];

  const tip = (x, b) =>
    `M${x - 6} ${b - 34}V${b - 8}L${x - 26} ${b - 30}L${x - 21} ${b + 6}L${x} ${b + 78}L${x + 21} ${b + 6}L${x + 26} ${b - 30}L${x + 6} ${b - 8}V${b - 34}Z`;
  const rail = (p) => p.outer
    ? (p.x < 400
      ? `M400 500V566H230C168 566 ${p.x} 590 ${p.x} 650V940`
      : `M400 500V566H570C632 566 ${p.x} 590 ${p.x} 650V940`)
    : `M400 500V566H${p.x}V970`;

  const g = document.getElementById("tines");
  g.innerHTML = POINTS.map((p, i) => {
    const b = p.outer ? 864 : 894;
    const ny = p.outer ? 994 : 1034;
    return `<a class="tine-a" href="${p.href}" data-go="Sentorin ${p.name}" data-i="${i}" aria-label="Sentorin ${p.name}: ${p.line}">
      <rect class="hit" x="${p.x - 82}" y="600" width="164" height="450"/>
      <path class="tr-rail" pathLength="1" d="${rail(p)}"/>
      <path class="tr-halo" d="${tip(p.x, b)}"/>
      <path class="tr-tip draw d4" pathLength="1" d="${tip(p.x, b)}"/>
      <text class="tr-name fade f3" x="${p.x}" y="${ny}" text-anchor="middle">${p.name.toUpperCase()}</text>
    </a>`;
  }).join("");

  const ro = document.getElementById("readout");
  const standby = ro.innerHTML;
  const tines = [...g.querySelectorAll(".tine-a")];
  let cur = -1, idle = null, touched = false;

  function show(i) {
    cur = i;
    tines.forEach((t, k) => t.classList.toggle("on", k === i));
    if (i < 0) { ro.innerHTML = standby; ro.classList.remove("hot"); return; }
    const p = POINTS[i];
    ro.innerHTML = `<div class="label"><span>Point ${i + 1} of 4</span><span class="code">${p.code}</span></div><h3>Sentorin ${p.name}</h3><p class="chip">${p.status}</p><p>${p.line}</p>
      <ul>${p.facts.map((f) => `<li>${f}</li>`).join("")}</ul>
      <a class="btn btn-sm go" href="${p.href}" data-go="Sentorin ${p.name}">Open ${p.name} <span class="arr"></span></a>`;
  }

  tines.forEach((t) => {
    const i = +t.dataset.i;
    t.addEventListener("mouseenter", () => { touched = true; stopIdle(); show(i); });
    t.addEventListener("focus", () => { touched = true; stopIdle(); show(i); });
  });

  function stopIdle() { clearInterval(idle); idle = null; }
  if (!window.SREDUCE) {
    setTimeout(() => {
      if (touched) return;
      let k = 0;
      show(0);
      idle = setInterval(() => { if (touched) return stopIdle(); k = (k + 1) % POINTS.length; show(k); }, 3200);
    }, 2400);
  }
}
