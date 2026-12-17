/* Ink page. Two pinned scenes: the pen comes apart and the bracelet goes to work as you scroll,
   and each step's description sits right beside the part it is about, joined by a leader line. */
{
  const clamp = (v) => Math.max(0, Math.min(1, v));
  const ease = (p) => (1 - Math.cos(Math.PI * clamp(p))) / 2;
  const NS = "http://www.w3.org/2000/svg";
  // write to the page only when a value really changed; rewriting the same one still costs a redraw
  const was = new WeakMap();
  const put = (el, key, val, write) => {
    let m = was.get(el);
    if (!m) was.set(el, (m = {}));
    if (m[key] !== val) { m[key] = val; write(el, val); }
  };
  const attr = (el, name, val) => put(el, name, val, (e, v) => e.setAttribute(name, v));
  const style = (el, name, val) => put(el, "style." + name, String(val), (e, v) => { e.style[name] = v; });
  const cls = (el, name, on) => put(el, "class." + name, !!on, (e, v) => e.classList.toggle(name, v));

  /* ---------- placing a description card beside a part ---------- */
  const area = (a, b) => Math.max(0, Math.min(a.r, b.r) - Math.max(a.l, b.l)) * Math.max(0, Math.min(a.b, b.b) - Math.max(a.t, b.t));
  const rel = (r, f) => ({ l: r.left - f.left, t: r.top - f.top, r: r.right - f.left, b: r.bottom - f.top });
  const union = (list) => list.reduce((u, r) => (u ? { l: Math.min(u.l, r.l), t: Math.min(u.t, r.t), r: Math.max(u.r, r.r), b: Math.max(u.b, r.b) } : { ...r }), null);
  // try spots above, below and to either side of the part; keep clear of the drawing and the frame
  function place(fw, fh, cw, ch, anchor, obstacles, pad) {
    const gap = 26, cx = (anchor.l + anchor.r) / 2, cy = (anchor.t + anchor.b) / 2;
    const all = union(obstacles.map((o) => o.r)) || anchor;
    const xs = [cx - cw / 2, cx - cw * 0.15, cx - cw * 0.85, anchor.l, anchor.r - cw];
    const ys = [cy - ch / 2, anchor.t, anchor.b - ch];
    const cands = [];
    xs.forEach((x) => {
      cands.push([x, anchor.b + gap], [x, anchor.t - gap - ch], [x, all.b + gap], [x, all.t - gap - ch]);
    });
    ys.forEach((y) => { cands.push([anchor.r + gap, y], [anchor.l - gap - cw, y]); });
    let best = null;
    cands.forEach(([x0, y0]) => {
      const x = Math.max(pad, Math.min(fw - cw - pad, x0)), y = Math.max(pad, Math.min(fh - ch - pad, y0));
      const c = { l: x, t: y, r: x + cw, b: y + ch };
      let score = area(c, anchor) * 40;
      obstacles.forEach((o) => { score += area(c, o.r) * o.w; });
      const dx = Math.max(anchor.l - c.r, 0, c.l - anchor.r), dy = Math.max(anchor.t - c.b, 0, c.t - anchor.b);
      score += Math.hypot(dx, dy) * 40 + Math.abs(x - x0) * 4 + Math.abs(y - y0) * 4;
      if (!best || score < best.score) best = { x, y, score, c };
    });
    return best;
  }
  function leader(svg, anchor, c, show) {
    const path = svg.querySelector("path"), dot = svg.querySelector("circle");
    svg.classList.toggle("on", !!show);
    if (!show) return;
    const acx = (anchor.l + anchor.r) / 2, acy = (anchor.t + anchor.b) / 2;
    const px = Math.max(c.l, Math.min(c.r, acx)), py = Math.max(c.t, Math.min(c.b, acy));
    // start on the part's edge facing the card
    const ax = Math.max(anchor.l, Math.min(anchor.r, px)), ay = Math.max(anchor.t, Math.min(anchor.b, py));
    const sx = c.t >= anchor.b ? ax : c.b <= anchor.t ? ax : (c.l >= anchor.r ? anchor.r : c.r <= anchor.l ? anchor.l : acx);
    const sy = c.t >= anchor.b ? anchor.b + 4 : c.b <= anchor.t ? anchor.t - 4 : ay;
    const ex = Math.max(c.l, Math.min(c.r, sx)), ey = c.t >= anchor.b ? c.t : c.b <= anchor.t ? c.b : Math.max(c.t, Math.min(c.b, sy));
    path.setAttribute("d", `M${sx.toFixed(1)} ${sy.toFixed(1)}L${ex.toFixed(1)} ${ey.toFixed(1)}`);
    dot.setAttribute("cx", sx.toFixed(1)); dot.setAttribute("cy", sy.toFixed(1));
  }

  /* ---------- a pinned scene: scroll position -> step and progress ---------- */
  function Scene(root, render, fit) {
    const pin = root.querySelector(".scene-pin"), fig = root.querySelector(".scene-fig");
    const cards = [...root.querySelectorAll(".sc-card")];
    const lead = root.querySelector(".sc-lead"), nameEl = root.querySelector(".sc-name");
    const rail = root.querySelector(".scene-rail");
    const lens = cards.map((c) => +(c.dataset.len || 0.8));
    rail.innerHTML = cards.map((c, i) => `<button type="button" data-k="${i}" aria-label="${c.dataset.name}"><i></i><span>${c.dataset.short || c.dataset.name}</span></button>`).join("");
    const btns = [...rail.children];
    let g = null, active = -1, lastU = null, placedAt = 0, best = null, late = 0;
    function measure() {
      const vh = window.innerHeight;
      root.style.height = "";
      const starts = [];
      lens.reduce((acc, l) => { starts.push(acc); return acc + l * vh; }, 0);
      const total = lens.reduce((a, l) => a + l, 0) * vh;
      root.style.height = pin.offsetHeight + total + "px";
      const stick = parseFloat(getComputedStyle(pin).top) || 0;
      g = { vh, total, starts, s0: root.getBoundingClientRect().top + window.scrollY - stick };
      if (fit) fit(fig, Math.max(...cards.map((c) => c.offsetHeight)));
      lastU = null;
    }
    function locate() {
      const u = window.scrollY - g.s0;
      let i = 0;
      g.starts.forEach((s, k) => { if (u >= s) i = k; });
      return { i, p: clamp((u - g.starts[i]) / (lens[i] * g.vh)), u };
    }
    rail.addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return;
      const k = +b.dataset.k, at = cards[k].dataset.jump ? +cards[k].dataset.jump : 0.35;
      window.SCROLL(g.s0 + g.starts[k] + lens[k] * g.vh * at);
    });
    function update() {
      if (!g) return;
      const { i, p, u } = locate();
      // nothing to draw when the scene is off screen or hasn't moved
      if (lastU !== null && (u === lastU || (u < -g.vh && lastU < -g.vh) || (u > g.total + g.vh && lastU > g.total + g.vh))) { lastU = u; return; }
      lastU = u;
      root.classList.toggle("started", u > g.vh * 0.08);
      const card = cards[i];
      const out = render(card.dataset, p, i);
      const fresh = i !== active;
      if (fresh) {
        cards.forEach((c, k) => c.classList.toggle("on", k === i));
        if (nameEl) nameEl.textContent = card.dataset.name;
        btns.forEach((b, k) => { b.classList.toggle("on", k === i); b.setAttribute("aria-current", k === i ? "step" : "false"); });
        card.classList.add("snap");   // a new card appears where it belongs, without sliding in from the last one
        active = i;
      }
      btns.forEach((b, k) => { style(b.firstChild, "transform", `scaleX(${(k < i ? 1 : k > i ? 0 : p).toFixed(2)})`); });
      // phones: the card sits under the drawing, so a few placements a second are plenty (it glides between them)
      const now = performance.now();
      if (window.STOUCH && !fresh && best && now - placedAt < 140) { clearTimeout(late); late = setTimeout(() => { lastU = null; request(); }, 160); return; }
      placedAt = now;
      const at = out.where();
      const f = fig.getBoundingClientRect();
      const anchor = rel(at.anchor, f);
      const obstacles = at.obstacles.map((o) => ({ r: rel(o.r, f), w: o.w }));
      const narrow = f.width < 700;
      const cw = card.offsetWidth, ch = card.offsetHeight;
      best = place(f.width, f.height, cw, ch, anchor, obstacles, narrow ? 4 : 8);
      card.style.transform = `translate3d(${best.x.toFixed(1)}px,${best.y.toFixed(1)}px,0)`;
      if (card.classList.contains("snap")) requestAnimationFrame(() => card.classList.remove("snap"));
      leader(lead, anchor, best.c, out.lead !== false);
    }
    return { measure, update };
  }

  const rects = (els) => els.filter(Boolean).map((el) => el.getBoundingClientRect()).filter((r) => r.width || r.height);
  const box = (els) => { const r = rects(els); if (!r.length) return null; const u = union(r.map((x) => ({ l: x.left, t: x.top, r: x.right, b: x.bottom }))); return { left: u.l, top: u.t, right: u.r, bottom: u.b, width: u.r - u.l, height: u.b - u.t }; };

  /* ---------------- pen ---------------- */
  const pen = document.getElementById("penSvg");
  const OFF = { pnCone: [-110, 0], pnGrip: [-65, 0], pnWin: [-25, 0], pnBarrel: [15, 0], pnClip: [40, -62], pnCap: [85, 0],
    pnKeyIn: [160, 0], pnKeyOut: [160, 0], pnRefill: [-40, 92], pnPcb: [-10, -92], pnNfc: [95, 100] };
  const parts = Object.keys(OFF).map((id) => [document.getElementById(id), OFF[id]]);
  const face = document.getElementById("nfcFace");
  const edge = document.getElementById("nfcEdge");
  const labels = [...pen.querySelectorAll(".pn-lbl")];
  const bleR = document.getElementById("bleRings"), nfcR = document.getElementById("nfcRings");
  const vOut = document.getElementById("viewOut"), vCut = document.getElementById("viewCut");
  let manualCut = null, penStep = -1;

  function setExplode(e) {
    parts.forEach(([el, [dx, dy]]) => attr(el, "transform", `translate(${(dx * e).toFixed(1)} ${(dy * e).toFixed(1)})`));
    const sx = Math.max(0.02, e), sy = 0.4 + 0.6 * e;
    attr(face, "transform", `translate(1052 210) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(-1052 -210)`);
    style(face, "opacity", clamp(e * 1.6).toFixed(2));
    style(edge, "opacity", (1 - e).toFixed(2));
    labels.forEach((l) => style(l, "opacity", clamp((e - 0.6) / 0.4).toFixed(2)));
  }
  function setFocus(f) {
    parts.forEach(([el]) => {
      const pf = +el.dataset.f;
      cls(el, "active", f >= 0 && pf === f);
      cls(el, "dim", f >= 0 && pf !== f);
    });
  }
  let cutNow = null;
  function setCut(on) {
    if (on === cutNow) return;
    cutNow = on;
    pen.classList.toggle("cut", on);
    vOut.setAttribute("aria-pressed", String(!on));
    vCut.setAttribute("aria-pressed", String(on));
  }
  const penScene = Scene(document.getElementById("penScene"), (ds, p, i) => {
    const e = ds.e === "in" ? ease(p) : ds.e === "out" ? 1 - ease(p) : +ds.e;
    const f = +ds.f;
    setExplode(e);
    setFocus(f);
    if (i !== penStep) { penStep = i; manualCut = null; }
    setCut(manualCut !== null ? manualCut : ds.cut === "1");
    bleR.classList.toggle("on", ds.fx === "ble");
    nfcR.classList.toggle("on", ds.fx === "nfc");
    const focus = f >= 0 ? parts.filter(([el]) => +el.dataset.f === f).map(([el]) => el) : parts.map(([el]) => el);
    return { lead: f >= 0, where: () => ({ anchor: box(focus), obstacles: parts.map(([el]) => ({ r: el.getBoundingClientRect(), w: f < 0 ? 12 : +el.dataset.f === f ? 40 : 3 })) }) };
  }, (fig, cardH) => penFit(fig, cardH));
  vOut.addEventListener("click", () => { manualCut = false; setCut(false); });
  function penFit(fig, cardH) {
    const fh = fig.clientHeight, fw = fig.clientWidth, free = cardH + 34;
    const set = (l, t, w, h, cw) => {
      Object.assign(pen.style, { left: l, top: t, width: w, height: h });
      fig.style.setProperty("--cardw", cw);
    };
    if (fw < 700) {                       // phones: the pen across the top, its card underneath
      set("0", (fh * 0.03).toFixed(0) + "px", "100%", (fh * 0.3).toFixed(0) + "px", "");
      return;
    }
    // the parts, taken apart, fill about 70% of the drawing's height
    const h = Math.min(fh * 0.58, (fh - 2 * free) / 0.7);
    if (h >= fh * 0.4) {                  // tall enough: the pen in the middle, cards above or below it
      set("0", ((fh - h) / 2).toFixed(0) + "px", "100%", h.toFixed(0) + "px", "");
      return;
    }
    // short screens: the pen on the left, cards in the space to its right
    const cw = Math.min(460, fw * 0.38), pw = fw - cw - 70;
    set("0", (fh * 0.05).toFixed(0) + "px", pw.toFixed(0) + "px", (fh * 0.9).toFixed(0) + "px", cw.toFixed(0) + "px");
  }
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
  const SX = 874, SY = 293;            // where the bead meets the glass
  const cracks = [];
  (function crackWeb() {
    let seed = 91;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const rays = [];
    for (let i = 0; i < 13; i++) {
      const a = (i / 13) * Math.PI * 2 + rnd() * 0.3;
      let d = `M${SX} ${SY}`;
      const pts = [];
      for (let s = 0; s < 5; s++) {
        const r = 16 + s * 30 + rnd() * 14, j = (rnd() - 0.5) * 0.35;
        const x = SX + Math.cos(a + j) * r, y = SY + Math.sin(a + j) * r;
        d += ` L${x.toFixed(1)} ${y.toFixed(1)}`; pts.push([x, y]);
      }
      rays.push(pts); cracks.push(d);
    }
    [0, 2].forEach((ring) => {
      let d = "";
      rays.forEach((pts, i) => { const [x, y] = pts[ring + 1]; d += (i ? " L" : "M") + x.toFixed(1) + " " + y.toFixed(1); });
      cracks.push(d + "Z");
    });
    document.getElementById("cracks").innerHTML = cracks.map((d) => `<path class="br-crack" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" d="${d}"/>`).join("");
  })();
  const crackEls = [...document.querySelectorAll("#cracks path")];
  const glass = document.getElementById("glass"), jab = document.getElementById("brJab");
  const bead = document.getElementById("brBead"), capsule = document.getElementById("brCap");
  const cordEl = document.getElementById("brCord");
  const beadCore = bead.querySelector(".br-bead"), capCore = capsule.querySelector(".br-tube");
  const brRings = document.getElementById("brRings");
  const phone = document.getElementById("brPhone");
  const lv2 = document.getElementById("lv2"), lv3a = document.getElementById("lv3a"), lv3b = document.getElementById("lv3b");
  // the cord as a chain of small boxes, so a card can sit inside the loop without "touching" it
  const cordPaths = [...cordEl.querySelectorAll("path.br-cord")];
  function cordBoxes() {
    const out = [];
    cordPaths.forEach((p) => {
      const len = p.getTotalLength(), m = p.getScreenCTM();
      for (let d = 0; d <= len; d += 28) {
        const q = p.getPointAtLength(d), x = m.a * q.x + m.c * q.y + m.e, y = m.b * q.x + m.d * q.y + m.f;
        out.push({ left: x - 10, top: y - 10, right: x + 10, bottom: y + 10 });
      }
    });
    return out;
  }
  const brScene = Scene(document.getElementById("brScene"), (ds, p) => {
    const b = ds.b;
    const strike = b === "strike";
    // the strike: a short jab toward the window, then the cracks run out from the bead
    const hit = strike ? clamp(p / 0.3) : 0;
    const jabX = strike ? (p < 0.3 ? 22 * ease(hit) : 22 * (1 - ease((p - 0.3) / 0.4))) : 0;
    attr(jab, "transform", `translate(${jabX.toFixed(1)} 0)`);
    const crack = strike ? clamp((p - 0.25) / 0.6) : 0;
    attr(glass, "opacity", strike ? clamp(p * 4).toFixed(2) : "0");
    crackEls.forEach((c, i) => attr(c, "stroke-dashoffset", (1 - clamp(crack * 1.4 - i * 0.025)).toFixed(2)));
    bead.classList.toggle("on", b === "breaker" || strike);
    capsule.classList.toggle("on", b === "nfc" || b === "l1" || b === "l2" || b === "l3");
    brRings.classList.toggle("on", b === "l2" || b === "l3");
    const ph = b === "l2" || b === "l3";
    phone.classList.toggle("in", ph);
    lv2.classList.toggle("on", b === "l2");
    lv3a.classList.toggle("on", b === "l3" && p < 0.4);
    lv3b.classList.toggle("on", b === "l3" && p >= 0.4);
    const where = () => {
    const anchorEl = b === "breaker" ? [beadCore] : strike ? [beadCore, glass] : b === "top" ? [cordEl, beadCore, capCore] : [capCore];
    const obstacles = cordBoxes().map((r) => ({ r, w: 6 }));
    [beadCore, capCore].forEach((el) => obstacles.push({ r: el.getBoundingClientRect(), w: 30 }));
    if (strike) obstacles.push({ r: glass.getBoundingClientRect(), w: 4 });
    if (ph) obstacles.push({ r: phone.getBoundingClientRect(), w: 60 });
    let anchor = box(anchorEl);
    if (b === "top") {   // the overview card sits in the open middle of the loop
      const c = box([cordEl]), mx = (c.left + c.right) / 2, my = (c.top + c.bottom) / 2;
      anchor = { left: mx - 20, top: my - 20, right: mx + 20, bottom: my + 20 };
    }
    return { anchor, obstacles };
    };
    return { where, lead: b !== "top" };
  });

  const scenes = [penScene, brScene];
  let queued = false;
  function frame() { queued = false; scenes.forEach((s) => s.update()); }
  function request() { if (!queued) { queued = true; requestAnimationFrame(frame); } }
  function relayout() { scenes.forEach((s) => s.measure()); request(); if (window.SETTLE_HASH) window.SETTLE_HASH(); }
  window.addEventListener("scroll", request, { passive: true });
  let rt = null;
  // On a phone the address bar sliding away counts as a resize. Laying the scenes out again for that made the page jump.
  let lastW = window.innerWidth, lastH = window.innerHeight;
  window.addEventListener("resize", () => {
    const w = window.innerWidth, h = window.innerHeight;
    if (window.STOUCH && w === lastW && Math.abs(h - lastH) < 160) return;
    lastW = w; lastH = h;
    clearTimeout(rt); rt = setTimeout(relayout, 120);
  });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(relayout);
  window.addEventListener("load", relayout);
  relayout();
}
