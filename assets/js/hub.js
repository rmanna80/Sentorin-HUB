/* Home: draws the inverted trident, slides it aside as the four points scroll past,
   lights the point you're reading, and runs "Find your point". */
{
  const POINTS = [
    { id: "scheduler", x: 136, outer: true, href: "scheduler.html", name: "Scheduler", line: "Schedules, overtime and leave. Works offline." },
    { id: "detail", x: 310, outer: false, href: "detail.html", name: "Detail", line: "Event staffing, with a reason for every post." },
    { id: "security", x: 490, outer: false, href: "security.html", name: "Security", line: "Checks and detection for your own machines." },
    { id: "ink", x: 664, outer: true, href: "ink.html", name: "Ink", line: "The pen and the emergency bracelet." },
  ];

  const tip = (x, b) =>
    `M${x - 6} ${b - 34}V${b - 8}L${x - 26} ${b - 30}L${x - 21} ${b + 6}L${x} ${b + 78}L${x + 21} ${b + 6}L${x + 26} ${b - 30}L${x + 6} ${b - 8}V${b - 34}Z`;
  const rail = (p) => p.outer
    ? (p.x < 400 ? `M400 500V566H230C168 566 ${p.x} 590 ${p.x} 650V940` : `M400 500V566H570C632 566 ${p.x} 590 ${p.x} 650V940`)
    : `M400 500V566H${p.x}V970`;

  const BODY = `
    <g class="fade f1" aria-hidden="true">
      <path class="tr-fine" d="M400 0V1050M30 566H770" stroke-dasharray="2 7"/>
      <circle class="tr-fine" cx="400" cy="566" r="330" stroke-dasharray="2 9"/>
      <circle class="tr-fine" cx="400" cy="566" r="190" stroke-dasharray="1 6"/>
    </g>
    <g aria-hidden="true">
      <path class="tr-metal draw" pathLength="1" d="M384 62V36L400 14L416 36V62Z"/>
      <path class="tr-metal draw" pathLength="1" d="M364 62H436V76H364Z"/>
      <path class="tr-metal draw" pathLength="1" d="M368 76H432V472H368Z"/>
      <path class="tr-fine fade f1" d="M368 88H432M368 96H432M368 104H432M368 444H432M368 452H432M368 460H432"/>
      <text class="tr-word fade f1" transform="translate(400 274) rotate(90)" text-anchor="middle" dominant-baseline="central">Sentorin</text>
      <path class="tr-metal draw d2" pathLength="1" d="M358 472H442V500H358Z"/>
      <path class="tr-metal draw d2" pathLength="1" d="M390 500H410V540H390Z"/>
      <path class="tr-metal draw d2" pathLength="1" d="M130 850V650C130 586 164 560 230 560H570C636 560 670 586 670 650V850H658V650C658 594 628 572 570 572H230C172 572 142 594 142 650V850Z"/>
      <path class="tr-metal draw d3" pathLength="1" d="M304 572H316V862H304Z"/>
      <path class="tr-metal draw d3" pathLength="1" d="M484 572H496V862H484Z"/>
      <path class="tr-metal draw d2" pathLength="1" d="M368 548L400 530L432 548V584L400 602L368 584Z"/>
      <circle class="tr-fine fade f2" cx="400" cy="566" r="9"/>
    </g>`;

  function draw(svg) {
    if (!svg) return [];
    svg.innerHTML = BODY + POINTS.map((p, i) => {
      const b = p.outer ? 864 : 894, ny = p.outer ? 994 : 1034;
      return `<a class="tine-a" href="${p.href}" data-go="Sentorin ${p.name}" data-i="${i}" aria-label="Sentorin ${p.name}: ${p.line}">
        <rect class="hit" x="${p.x - 82}" y="600" width="164" height="450"/>
        <path class="tr-rail" pathLength="1" d="${rail(p)}"/>
        <path class="tr-halo" d="${tip(p.x, b)}"/>
        <path class="tr-tip draw d4" pathLength="1" d="${tip(p.x, b)}"/>
        <text class="tr-name fade f3" x="${p.x}" y="${ny}" text-anchor="middle">${p.name.toUpperCase()}</text>
      </a>`;
    }).join("");
    return [...svg.querySelectorAll(".tine-a")];
  }

  const stageT = draw(document.getElementById("trStage"));
  const inlineT = draw(document.getElementById("trInline"));
  const hud = document.getElementById("hudL");
  const hudDefault = hud ? hud.innerHTML : "";
  let hover = -1, reading = -1;

  function light() {
    const i = hover >= 0 ? hover : reading;
    [stageT, inlineT].forEach((list) => list.forEach((t, k) => t.classList.toggle("on", k === i)));
    if (!hud) return;
    if (i < 0) { hud.innerHTML = hudDefault; return; }
    const p = POINTS[i];
    hud.innerHTML = `Point ${i + 1} of 4 · <b>${p.name}</b>`;
  }
  [...stageT, ...inlineT].forEach((t) => {
    const i = +t.dataset.i;
    t.addEventListener("mouseenter", () => { hover = i; light(); });
    t.addEventListener("focus", () => { hover = i; light(); });
    t.addEventListener("mouseleave", () => { hover = -1; light(); });
    t.addEventListener("blur", () => { hover = -1; light(); });
  });

  /* the trident starts on the right beside the headline, then slides left and
     stays while the four chapters scroll past on the right */
  const holder = document.getElementById("trHolder");
  const chaps = [...document.querySelectorAll(".chap")];
  const wide = window.matchMedia("(min-width: 1001px)");
  const lerp = (a, b, t) => a + (b - a) * t;
  let queued = false;
  function frame() {
    queued = false;
    const vh = window.innerHeight;
    if (holder && wide.matches) {
      const t = Math.max(0, Math.min(1, window.scrollY / (vh * 0.75)));
      const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      holder.style.transform = `translateX(${lerp(50, 0, e).toFixed(2)}vw) scale(${lerp(1, 0.88, e).toFixed(3)})`;
    }
    let r = -1;
    chaps.forEach((c, i) => {
      const b = c.getBoundingClientRect();
      if (b.top < vh * 0.6 && b.bottom > vh * 0.4) r = i;
    });
    if (r !== reading) { reading = r; light(); }
  }
  const request = () => { if (!queued) { queued = true; requestAnimationFrame(frame); } };
  window.addEventListener("scroll", request, { passive: true });
  window.addEventListener("resize", request);
  frame();

  /* ---------- Find your point ---------- */
  const ROLES = [
    { label: "Chief or command staff", picks: [["detail", "A headcount you can defend, line by line, before every event."], ["scheduler", "Coverage, overtime and minimum staffing for the whole department at a glance."], ["security", "Know the department's own machines are checked and watched."]] },
    { label: "Sergeant or supervisor", picks: [["scheduler", "Fill open shifts from the overtime list, approve swaps, time off and sick calls."], ["detail", "Plan the detail for the next parade or festival on a map, with posts and times."]] },
    { label: "Patrol officer", picks: [["scheduler", "Your shifts, trades and time off on your phone, even with no signal."], ["ink", "A pen you can't lose, a cuff key on you, and a bracelet that speaks for you."]] },
    { label: "Scheduling or admin", picks: [["scheduler", "Rotations, contract rules, leave balances and payroll hours in one place."], ["detail", "Approved event plans arrive as open shifts with report and release times."]] },
    { label: "IT or records", picks: [["security", "Read-only checks, detections and plain-language fix steps for every machine."], ["scheduler", "Each agency's records walled off by the database itself."]] },
    { label: "EMS or first responder", picks: [["ink", "Scan an officer's bracelet. Verified responders see the full emergency profile, and every view is logged."]] },
  ];
  const rolesEl = document.getElementById("roles"), picksEl = document.getElementById("picks");
  if (rolesEl && picksEl) {
    rolesEl.innerHTML = ROLES.map((r, i) => `<button type="button" aria-pressed="${i === 0}" data-r="${i}">${r.label}</button>`).join("");
    const byId = Object.fromEntries(POINTS.map((p) => [p.id, p]));
    const render = (i) => {
      [...rolesEl.children].forEach((b, k) => b.setAttribute("aria-pressed", String(k === i)));
      picksEl.innerHTML = ROLES[i].picks.map(([id, why], k) => {
        const p = byId[id];
        return `<a class="pick brk" href="${p.href}" data-go="Sentorin ${p.name}" style="animation-delay:${k * 70}ms">
          <svg class="tg" aria-hidden="true"><use href="#tine"/></svg><b>Sentorin ${p.name}</b><span>${why}</span><span class="arr" aria-hidden="true"></span></a>`;
      }).join("");
    };
    rolesEl.addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) render(+b.dataset.r); });
    render(0);
  }
}
