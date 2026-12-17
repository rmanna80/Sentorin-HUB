/* Home: draws the inverted trident, slides it aside as the four points (families of products) scroll past,
   lights the point you're reading, and runs "Start with your job". */
{
  const POINTS = [
    { id: "operations", x: 136, outer: true, name: "Operations", line: "Scheduler and Detail." },
    { id: "intelligence", x: 310, tx: 296, outer: false, name: "Intelligence", line: "NEXUS." },
    { id: "security", x: 490, tx: 508, outer: false, name: "Security", line: "Perimeter and Guard." },
    { id: "gear", x: 664, outer: true, name: "Gear", line: "Ink and Breakline." },
  ];
  const PRODUCTS = {
    scheduler: ["Scheduler", "scheduler.html"], detail: ["Detail", "detail.html"], nexus: ["NEXUS", "nexus.html"],
    perimeter: ["Perimeter", "perimeter.html"], guard: ["Guard", "guard.html"], gear: ["Gear", "gear.html"],
  };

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
      return `<a class="tine-a" href="#p-${p.id}" data-i="${i}" aria-label="${p.name}: ${p.line}">
        <rect class="hit" x="${p.x - 82}" y="600" width="164" height="450"/>
        <path class="tr-rail" pathLength="1" d="${rail(p)}"/>
        <path class="tr-halo" d="${tip(p.x, b)}"/>
        <path class="tr-tip draw d4" pathLength="1" d="${tip(p.x, b)}"/>
        <text class="tr-name fade f3" x="${p.tx || p.x}" y="${ny}" text-anchor="middle">${p.name.toUpperCase()}</text>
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
    hud.innerHTML = `Point ${i + 1} of 4 · <b>${p.name}</b> · ${p.line.replace(".", "")}`;
  }
  [...stageT, ...inlineT].forEach((t) => {
    const i = +t.dataset.i;
    t.addEventListener("mouseenter", () => { hover = i; light(); });
    t.addEventListener("focus", () => { hover = i; light(); });
    t.addEventListener("mouseleave", () => { hover = -1; light(); });
    t.addEventListener("blur", () => { hover = -1; light(); });
  });

  /* The trident waits on the right beside the headline. The headline fades as you scroll, and only
     then does the trident glide left, in a stretch of scroll of its own, so it never crosses text.
     The first point's chapter arrives after the glide; at the end of the four points the trident stays
     put and fades while the next section slides over it. */
  const holder = document.getElementById("trHolder");
  const svgEl = document.getElementById("trStage");
  const story = document.querySelector(".story-home");
  const heroCopy = document.querySelector(".hero-copy");
  const hudBar = document.querySelector(".stage-hud");
  const chaps = [...document.querySelectorAll(".chap")];
  const firstCard = chaps[0] && chaps[0].querySelector(".chap-card");
  const wide = window.matchMedia("(min-width: 1001px)");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const clamp01 = (v) => Math.max(0, Math.min(1, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeIO = (t) => (1 - Math.cos(Math.PI * t)) / 2;   // gentle at both ends, no sudden rush in the middle
  const GAP = 32, SC_END = 0.88;
  let L = null;          // layout, measured on load and resize
  let spacer = 0;        // extra room given to the glide, in px, above the first chapter
  let d = 0;             // displayed glide progress (0 right, 1 left), eased toward the scroll
  let lastT = 0, queued = false;

  // where the trident's box sits on screen for a glide progress e (0..1) and a scale
  function box(e) {
    const g = L.g, tx = lerp(L.tx0, 0, e), sc = lerp(1, SC_END, e);
    const map = (x, c) => c + (x - c) * sc;
    return { left: map(g.x, g.cx) + tx, right: map(g.x + g.w, g.cx) + tx, top: map(g.y, g.cy), bottom: map(g.y + g.h, g.cy) };
  }
  function measure() {
    if (!holder || !svgEl || !wide.matches) { L = null; return; }
    const vh = window.innerHeight, vw = window.innerWidth;
    holder.style.transform = "none";
    if (heroCopy) { heroCopy.style.opacity = ""; heroCopy.style.transform = ""; }
    // the trident's untransformed box inside the stage (the stage is pinned at the top)
    const hb = holder.getBoundingClientRect(), stTop = holder.parentElement.getBoundingClientRect().top;
    const hTop = hb.top - stTop;
    let h = hb.height, w = h * 800 / 1050;
    if (w > hb.width * 0.92) { w = hb.width * 0.92; h = w * 1050 / 800; }
    const g = { x: hb.left + (hb.width - w) / 2, y: hTop + (hb.height - h) / 2, w, h, cx: hb.left + hb.width / 2, cy: hTop + hb.height / 2 };
    const sY = window.scrollY;
    const cr = heroCopy ? heroCopy.getBoundingClientRect() : { right: 0 };
    // start far enough right to clear the headline
    const tx0 = Math.max(vw * 0.5, cr.right + GAP - g.x);
    L = { vh, vw, g, tx0 };
    // the headline is gone (faded) by f1; the glide may start once the lag margin has passed too
    const f0 = vh * 0.03, f1 = vh * 0.28, lag = vh * 0.08;
    const A = f1 + lag;
    // the glide must be finished before the first chapter's card reaches the trident's bottom edge
    const end = box(1);
    const cardTop0 = firstCard ? firstCard.getBoundingClientRect().top + sY - spacer : vh * 1.2;
    const need = Math.min(Math.max(vh * 0.62, 400), 820);
    const sB0 = cardTop0 - end.bottom - GAP - lag;
    spacer = Math.max(0, Math.round(A + need - sB0));
    if (chaps[0]) chaps[0].style.marginTop = spacer ? spacer + "px" : "";
    const B = Math.min(sB0 + spacer, A + need * 1.25);
    Object.assign(L, { f0, f1, lag, A, B });
  }
  const tAt = (s) => clamp01((s - L.A) / (L.B - L.A));
  function apply(now) {
    queued = false;
    const s = window.scrollY, vh = window.innerHeight;
    if (L) {
      // headline: fades and lifts away before the trident moves
      if (heroCopy) {
        const k = clamp01((s - L.f0) / (L.f1 - L.f0));
        heroCopy.style.opacity = (1 - k).toFixed(3);
        heroCopy.style.transform = k ? `translate3d(0,${(-k * 40).toFixed(1)}px,0)` : "";
        heroCopy.style.pointerEvents = k > 0.9 ? "none" : "";
      }
      // glide: eased toward the scroll position, never more than a short lag behind or ahead of it
      const target = tAt(s);
      const dt = lastT ? Math.min(64, now - lastT) : 16;
      lastT = now;
      d = reduceMotion ? target : d + (target - d) * (1 - Math.exp(-dt / 90));
      d = Math.max(tAt(s - L.lag), Math.min(tAt(s + L.lag), d));
      if (Math.abs(target - d) < 0.0005) d = target;
      const e = easeIO(d);
      // end of the four points: hold still, fade, and let the next section cover it
      const out = story ? Math.max(0, vh - story.getBoundingClientRect().bottom) : 0;
      holder.style.transform = `translate3d(${lerp(L.tx0, 0, e).toFixed(1)}px,${out.toFixed(1)}px,0) scale(${lerp(1, SC_END, e).toFixed(4)})`;
      holder.style.opacity = out ? (1 - clamp01(out / (vh * 0.35))).toFixed(3) : "";
      if (hudBar) {   // its caption stays with it
        hudBar.style.transform = out ? `translate3d(0,${out.toFixed(1)}px,0)` : "";
        hudBar.style.opacity = holder.style.opacity;
      }
      if (d !== target) request(); else lastT = 0;
    }
    let r = -1;
    chaps.forEach((c, i) => {
      const b = c.getBoundingClientRect();
      if (b.top < vh * 0.6 && b.bottom > vh * 0.4) r = i;
    });
    if (r !== reading) { reading = r; light(); }
  }
  // phones have no pinned trident, so scrolling has nothing to update there
  function request() { if (!queued && wide.matches) { queued = true; requestAnimationFrame(apply); } }
  function relayout() {
    measure();
    if (!L) {
      if (holder) { holder.style.transform = ""; holder.style.opacity = ""; }
      if (hudBar) { hudBar.style.transform = ""; hudBar.style.opacity = ""; }
      if (heroCopy) { heroCopy.style.opacity = ""; heroCopy.style.transform = ""; heroCopy.style.pointerEvents = ""; }
      if (chaps[0]) chaps[0].style.marginTop = "";
      spacer = 0;
    } else d = tAt(window.scrollY);
    if (window.SETTLE_HASH) window.SETTLE_HASH();
    request();
  }
  window.addEventListener("scroll", request, { passive: true });
  let rt = null;
  let lastW = window.innerWidth;
  window.addEventListener("resize", () => {
    if (window.innerWidth === lastW && !wide.matches) return;   // a phone's address bar sliding away
    lastW = window.innerWidth;
    clearTimeout(rt); rt = setTimeout(relayout, 120);
  });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(relayout);
  window.addEventListener("load", relayout);
  relayout();

  /* ---------- Find your point ---------- */
  const ROLES = [
    { label: "Chief or command staff", picks: [["detail", "A headcount you can defend, line by line, before every event."], ["scheduler", "Coverage, overtime and minimum staffing for the whole department at a glance."], ["guard", "Decide what officers can't put into ChatGPT, and see how AI is being used."], ["perimeter", "Know the department's own machines are checked and watched."]] },
    { label: "Sergeant or supervisor", picks: [["scheduler", "Fill open shifts from the overtime list, approve swaps, time off and sick calls."], ["detail", "Plan the detail for the next parade or festival on a map, with posts and times."], ["guard", "A short list of who sent past a warning, so a quiet word can do the rest."]] },
    { label: "Detective or crime analyst", picks: [["nexus", "Every photo, statement, recording and spreadsheet in the case, cross-checked, with the source for each finding."], ["guard", "Use AI for the writing without case details going with it."]] },
    { label: "Patrol officer", picks: [["scheduler", "Your shifts, trades and time off on your phone, even with no signal."], ["gear", "Sentorin Ink, a pen you can't lose with a cuff key built in, and Sentorin Breakline, a bracelet that speaks for you."]] },
    { label: "Scheduling or admin", picks: [["scheduler", "Rotations, contract rules, leave balances and payroll hours in one place."], ["detail", "Approved event plans arrive as open shifts with report and release times."]] },
    { label: "IT or records", picks: [["perimeter", "Read-only checks, detections and plain-language fix steps for every machine."], ["guard", "An add-on for Chrome and Edge, with one office computer keeping the log."]] },
    { label: "EMS or first responder", picks: [["gear", "Tap an officer's Breakline bracelet with any NFC phone. Verified responders see the full emergency profile, and every view is logged."]] },
  ];
  const rolesEl = document.getElementById("roles"), picksEl = document.getElementById("picks");
  if (rolesEl && picksEl) {
    rolesEl.innerHTML = ROLES.map((r, i) => `<button type="button" aria-pressed="${i === 0}" data-r="${i}">${r.label}</button>`).join("");
    const render = (i) => {
      [...rolesEl.children].forEach((b, k) => b.setAttribute("aria-pressed", String(k === i)));
      picksEl.innerHTML = ROLES[i].picks.map(([id, why], k) => {
        const [name, href] = PRODUCTS[id];
        return `<a class="pick brk" href="${href}" data-go="Sentorin ${name}" style="animation-delay:${k * 70}ms">
          <svg class="tg" aria-hidden="true"><use href="#tine"/></svg><b>Sentorin ${name}</b><span>${why}</span><span class="arr" aria-hidden="true"></span></a>`;
      }).join("");
    };
    rolesEl.addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) render(+b.dataset.r); });
    render(0);
  }
}
