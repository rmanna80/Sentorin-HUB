/* Ink page: the pen comes apart as you scroll its story, the bracelet flips,
   releases its plate and opens its three levels of access. */
{
  const clamp = (v) => Math.max(0, Math.min(1, v));
  const ease = (p) => (p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2);

  // which step is under the reading line, and how far through it we are
  function locate(steps) {
    const vh = window.innerHeight;
    const line = vh * 0.86;
    let idx = 0;
    steps.forEach((s, i) => { if (s.getBoundingClientRect().top < line) idx = i; });
    const r = steps[idx].getBoundingClientRect();
    return { idx, p: clamp((line - r.top) / (r.height * 0.8)) };
  }
  // part / step chips in the figure's header: show where you are, click to jump there
  function chips(el, steps, names) {
    if (!el) return [];
    el.innerHTML = names.map((n, i) => `<button type="button" data-k="${i}">${n}</button>`).join("");
    el.addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return;
      const r = steps[+b.dataset.k].getBoundingClientRect();
      const fig = el.closest(".fig");
      const below = fig ? fig.getBoundingClientRect().bottom + 8 : window.innerHeight * 0.4;
      const y = window.scrollY + r.top - below;
      window.scrollTo({ top: y, behavior: window.SREDUCE ? "auto" : "smooth" });
    });
    return [...el.children];
  }
  function mark(list, idx) { list.forEach((t, i) => { t.classList.toggle("on", i === idx); t.setAttribute("aria-current", i === idx ? "step" : "false"); }); }

  /* ---------------- pen ---------------- */
  const pen = document.getElementById("penSvg");
  const OFF = { pnCone: [-110, 0], pnGrip: [-65, 0], pnWin: [-25, 0], pnBarrel: [15, 0], pnClip: [40, -62], pnCap: [85, 0],
    pnKeyIn: [160, 0], pnKeyOut: [160, 0], pnRefill: [-40, 92], pnPcb: [-10, -92], pnNfc: [95, 100] };
  const parts = Object.keys(OFF).map((id) => [document.getElementById(id), OFF[id]]);
  const face = document.getElementById("nfcFace");
  const edge = document.getElementById("nfcEdge");
  const labels = [...pen.querySelectorAll(".pn-lbl")];
  const penSteps = [...document.querySelectorAll("#penSteps .pstep")];
  const penTicks = chips(document.getElementById("penParts"), penSteps, ["Pen", "Apart", "Cuff key", "NFC", "Bluetooth", "Ink", "Body", "Whole"]);
  const penHud = document.getElementById("penHudName");
  const bleR = document.getElementById("bleRings"), nfcR = document.getElementById("nfcRings");
  const vOut = document.getElementById("viewOut"), vCut = document.getElementById("viewCut");
  let manualCut = null, penLast = -1;

  function setExplode(e) {
    parts.forEach(([el, [dx, dy]]) => el.setAttribute("transform", `translate(${(dx * e).toFixed(1)} ${(dy * e).toFixed(1)})`));
    const sx = Math.max(0.02, e), sy = 0.4 + 0.6 * e;
    face.setAttribute("transform", `translate(1052 210) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(-1052 -210)`);
    face.style.opacity = clamp(e * 1.6);
    edge.style.opacity = 1 - e;
    labels.forEach((l) => (l.style.opacity = clamp((e - 0.6) / 0.4)));
  }
  function setFocus(f) {
    parts.forEach(([el]) => {
      const pf = +el.dataset.f;
      el.classList.toggle("active", f >= 0 && pf === f);
      el.classList.toggle("dim", f >= 0 && pf !== f);
    });
  }
  function setCut(on) {
    pen.classList.toggle("cut", on);
    vOut.setAttribute("aria-pressed", String(!on));
    vCut.setAttribute("aria-pressed", String(on));
  }
  function penUpdate() {
    const { idx, p } = locate(penSteps);
    const s = penSteps[idx];
    const mode = s.dataset.e;
    const e = mode === "in" ? ease(p) : mode === "out" ? 1 - ease(p) : +mode;
    setExplode(e);
    setFocus(+s.dataset.f);
    if (idx !== penLast) { penLast = idx; manualCut = null; penHud.textContent = s.dataset.name; mark(penTicks, idx); }
    setCut(manualCut !== null ? manualCut : s.dataset.cut === "1");
    bleR.classList.toggle("on", s.dataset.fx === "ble");
    nfcR.classList.toggle("on", s.dataset.fx === "nfc");
  }
  vOut.addEventListener("click", () => { manualCut = false; setCut(false); });
  vCut.addEventListener("click", () => { manualCut = true; setCut(true); });
  const bolt = document.getElementById("boltBtn");
  bolt.addEventListener("click", () => {
    const on = pen.classList.toggle("clicked");
    bolt.textContent = on ? "Retract the point" : "Work the bolt";
  });

  /* ---------------- tap + find demos ---------------- */
  const tapDemo = document.getElementById("tapDemo"), tapBtn = document.getElementById("tapBtn");
  tapBtn.addEventListener("click", () => {
    const on = tapDemo.classList.toggle("tapped");
    tapBtn.textContent = on ? "Reset" : "Tap the pen";
  });
  const findDemo = document.getElementById("findDemo"), findBtn = document.getElementById("findBtn");
  const bars = [...document.querySelectorAll("#meter i")];
  const dist = document.getElementById("dist"), distSub = document.getElementById("distSub"), seen = document.getElementById("seen");
  let findTimer = null;
  findBtn.addEventListener("click", () => {
    clearInterval(findTimer);
    if (findDemo.classList.contains("finding")) {
      findDemo.classList.remove("finding"); bars.forEach((b) => b.classList.remove("on"));
      dist.textContent = "Searching"; distSub.textContent = "Signal strength"; seen.textContent = "12 min ago"; findBtn.textContent = "Find my pen";
      return;
    }
    findDemo.classList.add("finding"); findBtn.textContent = "Reset";
    const steps = [["≈ 12 m", "Far"], ["≈ 8 m", "Getting closer"], ["≈ 5 m", "Closer"], ["≈ 3 m", "Close"], ["≈ 1 m", "Right here"]];
    let k = 0;
    const tick = () => {
      if (k >= steps.length) { clearInterval(findTimer); findDemo.classList.remove("finding"); return; }
      bars.forEach((b, i) => b.classList.toggle("on", i <= k));
      dist.textContent = steps[k][0]; distSub.textContent = steps[k][1]; seen.textContent = "Just now";
      k++;
    };
    tick();
    findTimer = setInterval(tick, window.SREDUCE ? 1 : 650);
  });

  /* ---------------- bracelet ---------------- */
  const NS = "http://www.w3.org/2000/svg";
  // decorative QR-style mark (not a working code), seeded so it never changes
  (function qr() {
    const g = document.getElementById("qr"), n = 21, m = 100 / n;
    let seed = 427;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const finder = (x, y) => (x < 7 && y < 7) || (x >= n - 7 && y < 7) || (x < 7 && y >= n - 7);
    const fOn = (x, y) => {
      const fx = x >= n - 7 ? x - (n - 7) : x, fy = y >= n - 7 ? y - (n - 7) : y;
      return fx === 0 || fx === 6 || fy === 0 || fy === 6 || (fx >= 2 && fx <= 4 && fy >= 2 && fy <= 4);
    };
    let d = "";
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const on = finder(x, y) ? fOn(x, y) : rnd() > 0.52;
      if (on) d += `M${(x * m).toFixed(2)} ${(y * m).toFixed(2)}h${m.toFixed(2)}v${m.toFixed(2)}h-${m.toFixed(2)}Z`;
    }
    const p = document.createElementNS(NS, "path");
    p.setAttribute("d", d); p.setAttribute("fill", "#a9b0b5");
    const bg = document.createElementNS(NS, "rect");
    bg.setAttribute("x", -4); bg.setAttribute("y", -4); bg.setAttribute("width", 108); bg.setAttribute("height", 108); bg.setAttribute("rx", 4); bg.setAttribute("fill", "#16191b");
    g.append(bg, p);
  })();
  // glass cracks around the strike point
  const cracks = [];
  (function crackWeb() {
    const g = document.getElementById("cracks"), cx = 500, cy = 500;
    let seed = 91;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const rays = [];
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 + rnd() * 0.3;
      let x = cx, y = cy, d = `M${cx} ${cy}`;
      const pts = [];
      for (let s = 0; s < 4; s++) {
        const r = 22 + s * 30 + rnd() * 14, j = (rnd() - 0.5) * 0.35;
        x = cx + Math.cos(a + j) * r; y = cy + Math.sin(a + j) * r;
        d += ` L${x.toFixed(1)} ${y.toFixed(1)}`; pts.push([x, y]);
      }
      rays.push(pts); cracks.push(d);
    }
    [0, 1].forEach((ring) => {
      let d = "";
      rays.forEach((pts, i) => { const [x, y] = pts[ring + 1]; d += (i ? " L" : "M") + x.toFixed(1) + " " + y.toFixed(1); });
      cracks.push(d + "Z");
    });
    g.innerHTML = cracks.map((d) => `<path class="br-crack" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" d="${d}"/>`).join("");
  })();
  const crackEls = [...document.querySelectorAll("#cracks path")];
  const brTop = document.getElementById("brTop"), brBot = document.getElementById("brBot");
  const plate = document.getElementById("plateG"), glass = document.getElementById("glass");
  const glowEng = document.getElementById("glowEng"), glowQr = document.getElementById("glowQr"), glowNfc = document.getElementById("glowNfc");
  const brRings = document.getElementById("brRings");
  const phone = document.getElementById("brPhone");
  const lv2 = document.getElementById("lv2"), lv3a = document.getElementById("lv3a"), lv3b = document.getElementById("lv3b");
  const brSteps = [...document.querySelectorAll("#brSteps .pstep")];
  const brTicks = chips(document.getElementById("brParts"), brSteps, ["Top", "Level 1", "Flip", "Pull", "Strike", "Back", "Level 2", "Level 3"]);
  const brHud = document.getElementById("brHudName");
  let brLast = -1;

  function flip(f) {
    const s = Math.cos(Math.PI * f);
    const t = (k) => `translate(0 260) scale(1 ${Math.max(0.001, Math.abs(k)).toFixed(3)}) translate(0 -260)`;
    if (f < 0.5) { brTop.setAttribute("transform", t(s)); brTop.style.opacity = 1; brBot.style.opacity = 0; }
    else { brBot.setAttribute("transform", t(s)); brBot.style.opacity = 1; brTop.style.opacity = 0; }
  }
  function brUpdate() {
    const { idx, p } = locate(brSteps);
    const s = brSteps[idx], b = s.dataset.b, e = ease(p);
    let f = 0, pull = 0, crack = 0;
    if (b === "flip") f = e;
    if (b === "pull") { f = 1; pull = e; }
    if (b === "strike") { f = 1; pull = 1; crack = e; }
    if (b === "back") { f = 1 - e; pull = 1; crack = 1; }
    flip(f);
    plate.setAttribute("transform", `translate(0 ${(150 * pull).toFixed(1)})`);
    glass.setAttribute("opacity", clamp(crack * 3).toFixed(2));
    crackEls.forEach((c, i) => c.setAttribute("stroke-dashoffset", (1 - clamp(crack * 1.4 - i * 0.025)).toFixed(3)));
    glowEng.classList.toggle("on", b === "eng");
    glowQr.classList.toggle("on", b === "l2");
    glowNfc.classList.toggle("on", b === "l2" || b === "l3");
    brRings.classList.toggle("on", b === "l2" || b === "l3");
    phone.classList.toggle("in", b === "l2" || b === "l3");
    phone.parentElement.classList.toggle("phone-in", b === "l2" || b === "l3");
    lv2.classList.toggle("on", b === "l2");
    lv3a.classList.toggle("on", b === "l3" && p < 0.4);
    lv3b.classList.toggle("on", b === "l3" && p >= 0.4);
    if (idx !== brLast) { brLast = idx; brHud.textContent = s.dataset.name; mark(brTicks, idx); }
  }

  let queued = false;
  function frame() { queued = false; penUpdate(); brUpdate(); }
  function request() { if (!queued) { queued = true; requestAnimationFrame(frame); } }
  window.addEventListener("scroll", request, { passive: true });
  window.addEventListener("resize", request);
  frame();
}
