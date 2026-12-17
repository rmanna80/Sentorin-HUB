/* Sentorin shared behaviour: header and menus, page transition, video controls and
   lightbox, reveal on scroll, section nav, demo player, back to top, contact form. */
(function () {
  const root = document.documentElement;
  root.classList.add("js");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  window.SREDUCE = reduce;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* A phone or tablet. Scrolling there belongs to the browser: no smooth-scroll library (it listens to every
     touch, which makes the page wait for it), smaller videos, and no work while nothing has changed. */
  const touch = !window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  window.STOUCH = touch;
  const small = window.matchMedia("(max-width: 700px)").matches;
  const clip = (src) => (small ? src.replace(/(-sm)?\.mp4$/, "-sm.mp4") : src);
  const full = (src) => src.replace(/-sm\.mp4$/, ".mp4");

  /* ---------- smooth scrolling: wheel and trackpad glide (Lenis); touch scrolling stays native ---------- */
  const lenis = !reduce && !touch && window.Lenis ? new window.Lenis({ lerp: 0.085, smoothWheel: true, autoRaf: true }) : null;
  if (lenis) root.classList.add("lenis-on");
  const anchorOffset = () => (parseFloat(getComputedStyle(root).getPropertyValue("--hdr")) || 72) + 60;
  // scroll to a y position or an element (landing below the header, like the CSS scroll-padding)
  window.SCROLL = (to, opt) => {
    const y = typeof to === "number" ? to : to.getBoundingClientRect().top + window.scrollY - anchorOffset();
    if (lenis) lenis.scrollTo(y, Object.assign({ duration: 1.1 }, opt || {}));
    else window.scrollTo({ top: y, behavior: reduce ? "auto" : "smooth" });
  };
  window.SCROLL_LOCK = (on) => { if (lenis) on ? lenis.stop() : lenis.start(); };
  // Arriving at page.html#section: the Gear scenes and the home trident make the page taller as they
  // set up, which pushes the section away from where the browser first scrolled. Land on it again
  // once the page has its real height, unless the visitor has already started scrolling.
  let userMoved = false;
  ["wheel", "touchstart", "keydown", "mousedown"].forEach((t) => window.addEventListener(t, () => { userMoved = true; }, { passive: true, once: true }));
  window.SETTLE_HASH = () => {
    if (userMoved || !location.hash) return;
    let el = null;
    try { el = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) { return; }
    if (!el) return;
    const y = Math.max(0, el.getBoundingClientRect().top + window.scrollY - anchorOffset());
    if (Math.abs(window.scrollY - y) < 2) return;
    if (lenis) lenis.scrollTo(y, { immediate: true, force: true }); else window.scrollTo(0, y);
  };
  window.addEventListener("load", () => { window.SETTLE_HASH(); setTimeout(window.SETTLE_HASH, 400); });
  if (lenis) {
    document.addEventListener("click", (e) => {
      const a = e.target.closest('a[href*="#"]');
      if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
      const url = new URL(a.getAttribute("href"), location.href);
      if (url.pathname !== location.pathname || url.search !== location.search || !url.hash) return;
      const el = document.getElementById(decodeURIComponent(url.hash.slice(1)));
      if (!el) return;
      e.preventDefault();
      history.pushState(null, "", url.hash);
      window.SCROLL(el);
    });
  }

  /* ---------- header: solid once scrolled, Products menu, phone menu ---------- */
  const hdr = $(".hdr");
  const solidAlways = document.body.hasAttribute("data-solid");
  const setSolid = (y) => { if (hdr) hdr.classList.toggle("solid", solidAlways || y > 24); };
  setSolid(window.scrollY);

  const pBtn = $("#prodBtn"), mega = $("#mega");
  let megaTimer = null, hoverOpened = 0;
  function setMega(open) {
    if (!pBtn || !mega) return;
    clearTimeout(megaTimer);
    pBtn.setAttribute("aria-expanded", String(open));
    mega.classList.toggle("open", open);
  }
  if (pBtn && mega) {
    pBtn.addEventListener("click", () => {
      const open = pBtn.getAttribute("aria-expanded") === "true";
      setMega(!open || Date.now() - hoverOpened < 700);
    });
    const canHover = window.matchMedia("(hover: hover)").matches;
    if (canHover) {
      [pBtn, mega].forEach((el) => {
        el.addEventListener("mouseenter", () => { if (pBtn.getAttribute("aria-expanded") !== "true") hoverOpened = Date.now(); setMega(true); });
        el.addEventListener("mouseleave", () => { megaTimer = setTimeout(() => setMega(false), 220); });
      });
    }
    document.addEventListener("click", (e) => { if (!e.target.closest("#mega, #prodBtn")) setMega(false); });
  }
  const mBtn = $("#menuBtn"), drawer = $("#drawer");
  function setDrawer(open) {
    if (!mBtn || !drawer) return;
    mBtn.setAttribute("aria-expanded", String(open));
    mBtn.querySelector("span").textContent = open ? "Close" : "Menu";
    drawer.classList.toggle("open", open);
    drawer.setAttribute("aria-hidden", String(!open));
    hdr.classList.toggle("menu-open", open);
    document.body.classList.toggle("locked", open);
    window.SCROLL_LOCK(open);
    if (open) { const f = drawer.querySelector("a"); f && f.focus(); }
  }
  if (mBtn && drawer) {
    mBtn.addEventListener("click", () => setDrawer(mBtn.getAttribute("aria-expanded") !== "true"));
    drawer.addEventListener("click", (e) => { if (e.target.closest("a")) setDrawer(false); });
  }
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    if (mega && mega.classList.contains("open")) { setMega(false); pBtn.focus(); }
    if (drawer && drawer.classList.contains("open")) { setDrawer(false); mBtn.focus(); }
  });

  /* ---------- blackout transition between pages ---------- */
  const bo = document.createElement("div");
  bo.className = "blackout";
  bo.setAttribute("aria-hidden", "true");
  bo.innerHTML = '<div class="bo-box">Accessing<b></b><div class="bo-bar"><i></i></div></div>';
  document.body.appendChild(bo);
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-go]");
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    const href = a.getAttribute("href");
    if (!href || href.startsWith("#") || a.target === "_blank") return;
    const here = location.pathname.split("/").pop() || "index.html";
    const there = href.split("#")[0] || here;
    if (there === here || reduce) return;
    e.preventDefault();
    bo.querySelector("b").textContent = a.dataset.go;
    bo.classList.add("on");
    setTimeout(() => { location.href = href; }, 330);
  });
  window.addEventListener("pageshow", () => bo.classList.remove("on"));

  /* ---------- small things: clock, year, back to top, progress ---------- */
  const clocks = $$("[data-zulu]");
  const pad = (n) => String(n).padStart(2, "0");
  function tick() {
    const d = new Date();
    const t = pad(d.getUTCHours()) + ":" + pad(d.getUTCMinutes()) + ":" + pad(d.getUTCSeconds()) + "Z";
    clocks.forEach((c) => (c.textContent = t));
  }
  if (clocks.length) { tick(); setInterval(tick, 1000); }
  $$("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));

  const top = document.createElement("button");
  top.className = "totop"; top.type = "button"; top.setAttribute("aria-label", "Back to top");
  top.innerHTML = "<i></i>";
  document.body.appendChild(top);
  top.addEventListener("click", () => window.SCROLL(0));
  // The progress line: the browser can move it by itself where it supports scroll timelines; otherwise we do, but not on phones.
  const native = window.CSS && CSS.supports("animation-timeline: scroll()") && !reduce;
  const line = document.body.hasAttribute("data-progress") && (native || !touch) ? document.createElement("div") : null;
  if (line) { line.className = "progress" + (native ? " native" : ""); document.body.appendChild(line); }
  const bar = native ? null : line;
  // one pass per frame, and the page's height is only read again when it could have changed
  let max = 0, queued = false;
  const readMax = () => { max = document.documentElement.scrollHeight - window.innerHeight; };
  function onFrame() {
    queued = false;
    const y = window.scrollY;
    setSolid(y);
    top.classList.toggle("show", y > window.innerHeight * 1.2);
    if (bar) bar.style.transform = `scaleX(${max > 0 ? Math.min(1, y / max).toFixed(4) : 0})`;
  }
  const onScroll = () => { if (!queued) { queued = true; requestAnimationFrame(onFrame); } };
  if (bar) {
    readMax();
    if ("ResizeObserver" in window) new ResizeObserver(() => { readMax(); onScroll(); }).observe(document.body);
    else window.addEventListener("load", readMax);
  }
  onFrame();
  window.addEventListener("scroll", onScroll, { passive: true });

  /* ---------- reveal on scroll ---------- */
  const rv = $$(".rv");
  if (reduce || !("IntersectionObserver" in window)) rv.forEach((el) => el.classList.add("in"));
  else {
    const rio = new IntersectionObserver((ents) => ents.forEach((en) => {
      if (en.isIntersecting) { en.target.classList.add("in"); rio.unobserve(en.target); }
    }), { rootMargin: "0px 0px -8% 0px" });
    rv.forEach((el) => rio.observe(el));
  }

  /* ---------- app footage: play on screen, pause button, expand to lightbox ---------- */
  const ICON_PAUSE = '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="3" y="2" width="3.5" height="12"/><rect x="9.5" y="2" width="3.5" height="12"/></svg>';
  const ICON_PLAY = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2l10 6-10 6z"/></svg>';
  const ICON_EXPAND = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 1h5v2H3v3H1zM10 1h5v5h-2V3h-3zM1 10h2v3h3v2H1zM13 10h2v5h-5v-2h3z"/></svg>';
  const userPaused = new WeakSet();
  const vids = $$("video[data-auto]");
  function syncBtn(v) { const b = v._pp; if (!b) return; const on = !v.paused; b.innerHTML = on ? ICON_PAUSE : ICON_PLAY; b.setAttribute("aria-label", on ? "Pause video" : "Play video"); }
  vids.forEach((v) => {
    const frame = v.closest(".screen, .handset, .shot");
    if (frame && !frame.querySelector(".vctl")) {
      const c = document.createElement("div");
      c.className = "vctl";
      c.innerHTML = '<button type="button" class="pp"></button><button type="button" class="ex" aria-label="Watch larger">' + ICON_EXPAND + "</button>";
      let host = frame;
      if (frame.classList.contains("screen")) {      // keep the buttons on the picture, clear of the caption
        host = document.createElement("div");
        host.className = "vbox";
        v.parentNode.insertBefore(host, v);
        host.appendChild(v);
      }
      host.appendChild(c);
      v._pp = c.querySelector(".pp");
      v._pp.addEventListener("click", () => {
        if (v.paused) { userPaused.delete(v); v.play().catch(() => {}); } else { userPaused.add(v); v.pause(); }
      });
      c.querySelector(".ex").addEventListener("click", () => openLightbox(v));
      ["play", "pause"].forEach((ev) => v.addEventListener(ev, () => syncBtn(v)));
      syncBtn(v);
    }
  });
  if (reduce) vids.forEach((v) => v.removeAttribute("loop"));
  else if ("IntersectionObserver" in window) {
    const vio = new IntersectionObserver((ents) => ents.forEach((en) => {
      const v = en.target;
      if (en.isIntersecting && !userPaused.has(v)) { if (v.preload === "none") v.preload = "auto"; const p = v.play(); p && p.catch(() => {}); }
      else if (!en.isIntersecting) v.pause();
    }), { threshold: small ? 0.4 : 0.25 });
    vids.forEach((v) => vio.observe(v));
  }

  /* ---------- tours: the caption follows the chapter, and a segmented bar jumps between them ---------- */
  $$("video[data-chapters]").forEach((v) => {
    let ch;
    try { ch = JSON.parse(v.dataset.chapters); } catch (e) { return; }
    if (!ch || !ch.length) return;
    const frame = v.closest(".screen, .handset");
    if (!frame) return;
    const capEl = frame.classList.contains("handset") ? frame.nextElementSibling : $(".cap", frame);
    const rec = capEl && $(".rec", capEl);
    frame.classList.add("has-ch");
    const bar = document.createElement("div");
    bar.className = "chaps";
    const pad = (n) => String(n).padStart(2, "0");
    const btns = ch.map((c, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.title = c.label;
      b.setAttribute("aria-label", "Chapter " + (i + 1) + ": " + c.label);
      b.appendChild(document.createElement("i"));
      b.addEventListener("click", () => { v.currentTime = c.t + 0.05; userPaused.delete(v); const p = v.play(); p && p.catch(() => {}); });
      bar.appendChild(b);
      return b;
    });
    if (capEl) capEl.insertAdjacentElement("afterend", bar); else frame.appendChild(bar);
    let cur = -1;
    function upd() {
      const t = v.currentTime, d = v.duration || ch[ch.length - 1].t + 10;
      let k = 0;
      ch.forEach((c, i) => { if (t >= c.t - 0.01) k = i; });
      btns.forEach((b, i) => {
        const s = ch[i].t, e = i + 1 < ch.length ? ch[i + 1].t : d;
        const p = t >= e ? 100 : t <= s ? 0 : 100 * (t - s) / Math.max(e - s, 0.01);
        b.firstChild.style.transform = `scaleX(${(p / 100).toFixed(3)})`;   // a transform, so the page is never laid out again for it
        b.classList.toggle("on", i === k);
      });
      if (k !== cur) { cur = k; if (rec) rec.textContent = pad(k + 1) + " / " + pad(ch.length) + " · " + ch[k].label; }
    }
    v.addEventListener("timeupdate", upd);
    v.addEventListener("seeked", upd);
    upd();
  });

  let lb = null;
  function openLightbox(v) {
    if (!lb) {
      lb = document.createElement("dialog");
      lb.className = "lightbox";
      lb.innerHTML = '<div class="lb-bar"><span></span><button type="button">Close</button></div><video controls playsinline></video>';
      document.body.appendChild(lb);
      lb.querySelector("button").addEventListener("click", () => lb.close());
      lb.addEventListener("click", (e) => { if (e.target === lb) lb.close(); });
      lb.addEventListener("close", () => { const lv = lb.querySelector("video"); lv.pause(); lv.removeAttribute("src"); lv.load(); window.SCROLL_LOCK(false); });
    }
    const lv = lb.querySelector("video");
    const src = full(v.currentSrc || (v.querySelector("source") || {}).src || "");
    lb.classList.toggle("tall", !!v.closest(".handset"));
    lb.querySelector("span").textContent = v.getAttribute("aria-label") || "Recorded in the app";
    lv.src = src; lv.currentTime = 0;
    if (lb.showModal) lb.showModal(); else lb.setAttribute("open", "");
    window.SCROLL_LOCK(true);
    lv.play().catch(() => {});
  }

  /* ---------- sticky section nav: highlight the section in view ---------- */
  const subLinks = $$(".subnav-in a[href^='#']");
  if (subLinks.length && "IntersectionObserver" in window) {
    const map = new Map(subLinks.map((a) => [a.getAttribute("href").slice(1), a]));
    const sio = new IntersectionObserver((ents) => ents.forEach((en) => {
      if (en.isIntersecting) { subLinks.forEach((a) => a.classList.remove("on")); const a = map.get(en.target.id); a && a.classList.add("on"); }
    }), { rootMargin: "-40% 0px -55% 0px" });
    map.forEach((_, id) => { const s = document.getElementById(id); s && sio.observe(s); });
  }

  /* ---------- demo player: tabs switch the clip, next clip plays when one ends ---------- */
  $$(".player").forEach((pl) => {
    const tabs = $$(".p-tab", pl);
    const v = $(".p-media video", pl);
    const cap = $(".p-media .cap .rec", pl);
    const sub = $(".p-media .cap .sub", pl);
    let i = 0, auto = true;
    function show(k, play) {
      i = k;
      tabs.forEach((t, n) => { t.classList.toggle("on", n === k); t.querySelector(".t").setAttribute("aria-expanded", String(n === k)); t.style.setProperty("--p", "0"); });
      const t = tabs[k];
      v.poster = t.dataset.poster;
      v.src = clip(t.dataset.src);
      v.setAttribute("aria-label", t.dataset.label);
      if (cap) cap.textContent = t.dataset.label;
      if (sub) sub.textContent = t.dataset.sub || "";
      if (play && !reduce) v.play().catch(() => {});
    }
    tabs.forEach((t, n) => t.querySelector(".t").addEventListener("click", () => { auto = true; show(n, true); }));
    v.removeAttribute("loop");
    v.addEventListener("timeupdate", () => { if (v.duration) tabs[i].style.setProperty("--p", (v.currentTime / v.duration).toFixed(3)); });
    v.addEventListener("ended", () => { if (auto) show((i + 1) % tabs.length, true); });
    show(0, false);
  });

  /* ---------- contact form ---------- */
  const form = $("#brief-form");
  if (form) {
    const cfg = window.SENTORIN || {};
    const out = $("#brief-out");
    $$("[data-contact-email]").forEach((el) => { if (cfg.contactEmail) { el.textContent = cfg.contactEmail; el.href = "mailto:" + cfg.contactEmail; el.closest("[hidden]") && el.closest("[hidden]").removeAttribute("hidden"); } });
    $$("[data-contact-phone]").forEach((el) => { if (cfg.contactPhone) { el.textContent = cfg.contactPhone; el.href = "tel:" + cfg.contactPhone.replace(/[^\d+]/g, ""); el.closest("[hidden]") && el.closest("[hidden]").removeAttribute("hidden"); } });
    const want = new URLSearchParams(location.search).get("point");
    if (want) $$("input[name=points]", form).forEach((c) => { if (c.value.toLowerCase() === want.toLowerCase()) c.checked = true; });
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      let ok = true;
      $$("[data-req]", form).forEach((inp) => {
        const field = inp.closest(".field");
        const bad = !inp.value.trim() || (inp.type === "email" && !/^\S+@\S+\.\S+$/.test(inp.value.trim()));
        field.classList.toggle("bad", bad);
        if (bad && ok) { inp.focus(); ok = false; }
      });
      if (!ok) return;
      const f = new FormData(form);
      const pts = f.getAll("points");
      const body =
        "Agency: " + f.get("agency") + "\n" +
        "Name and rank: " + (f.get("name") || "") + "\n" +
        "Role: " + (f.get("role") || "") + "\n" +
        "Sworn officers: " + (f.get("size") || "") + "\n" +
        "Email: " + f.get("email") + "\n" +
        "Phone: " + (f.get("phone") || "") + "\n" +
        "Interested in: " + (pts.length ? pts.join(", ") : "Not sure yet") + "\n" +
        "Timeline: " + (f.get("when") || "") + "\n\n" + (f.get("msg") || "");
      const subject = "Sentorin briefing request: " + f.get("agency");
      const pre = out.querySelector("pre"), note = out.querySelector("p"), copyBtn = $("#brief-copy");
      const submitBtn = form.querySelector("button[type=submit]");
      pre.textContent = "Subject: " + subject + "\n\n" + body;
      const show = (msg, withCopy) => {
        note.textContent = msg;
        pre.hidden = !withCopy;
        if (copyBtn) copyBtn.hidden = !withCopy;
        out.classList.add("show");
        out.scrollIntoView({ block: "nearest", behavior: reduce ? "auto" : "smooth" });
      };
      const fallback = (lead) => {
        if (cfg.contactEmail) {
          show(lead + "Your email app should open with the request filled in. If it doesn't, copy the request below and send it to " + cfg.contactEmail + ".", true);
          location.href = "mailto:" + cfg.contactEmail + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
        } else {
          show(lead + "Copy your request below and send it to the Sentorin team.", true);
        }
      };
      if (!cfg.formKey) { fallback(""); return; }
      // send it straight to the Sentorin inbox (Web3Forms)
      const label = submitBtn.innerHTML;
      submitBtn.disabled = true;
      submitBtn.textContent = "Sending…";
      const payload = {
        access_key: cfg.formKey, subject, from_name: "Sentorin website",
        agency: f.get("agency"), name: f.get("name") || "", role: f.get("role") || "", sworn_officers: f.get("size") || "",
        email: f.get("email"), phone: f.get("phone") || "", points_of_interest: pts.length ? pts.join(", ") : "Not sure yet",
        timeline: f.get("when") || "", message: f.get("msg") || "", page: location.href, botcheck: f.get("botcheck") ? true : "",
      };
      fetch("https://api.web3forms.com/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(payload),
      })
        .then((r) => r.json().then((j) => ({ ok: r.ok && j.success !== false, j })))
        .then(({ ok, j }) => {
          if (!ok) throw new Error(j && j.message);
          form.reset();
          show("Request sent. Thank you. We'll reply to " + payload.email + ".", false);
        })
        .catch(() => fallback("We couldn't send that just now. "))
        .finally(() => { submitBtn.disabled = false; submitBtn.innerHTML = label; });
    });
    const copy = $("#brief-copy");
    copy && copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(out.querySelector("pre").textContent); copy.textContent = "Copied"; }
      catch (err) { copy.textContent = "Select the text above to copy"; }
    });
  }
})();
