/* Sentorin shared behaviour: Zulu clock, blackout page transitions, nav height,
   briefing form, and a small step-player used by every product demo. */
(function () {
  const root = document.documentElement;
  root.classList.add("js");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  window.SREDUCE = reduce;

  // Zulu (UTC) clock in the class bar
  const clocks = document.querySelectorAll("[data-zulu]");
  const pad = (n) => String(n).padStart(2, "0");
  function tick() {
    const d = new Date();
    const t = pad(d.getUTCHours()) + ":" + pad(d.getUTCMinutes()) + ":" + pad(d.getUTCSeconds()) + "Z";
    clocks.forEach((c) => (c.textContent = t));
  }
  if (clocks.length) { tick(); setInterval(tick, 1000); }

  // Sticky offset for pinned figures = live nav height
  const nav = document.querySelector(".nav");
  function navh() { if (nav) root.style.setProperty("--navh", nav.offsetHeight + "px"); }
  navh();
  window.addEventListener("resize", navh);

  // Blackout transition between pages
  const bo = document.createElement("div");
  bo.className = "blackout";
  bo.setAttribute("aria-hidden", "true");
  bo.innerHTML = '<div class="bo-box">Accessing<b></b><div class="bo-bar"><i></i></div></div>';
  document.body.appendChild(bo);
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-go]");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    const href = a.getAttribute("href");
    if (!href || href.startsWith("#")) return;
    const here = location.pathname.split("/").pop() || "index.html";
    const there = href.split("#")[0] || here;
    if (there === here) return; // same page: let the anchor scroll
    if (reduce) return;
    e.preventDefault();
    bo.querySelector("b").textContent = a.dataset.go;
    bo.classList.add("on");
    setTimeout(() => { location.href = href; }, 520);
  });
  window.addEventListener("pageshow", () => bo.classList.remove("on"));

  // Footer year
  document.querySelectorAll("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));

  // Briefing form (hub page)
  const form = document.getElementById("brief-form");
  if (form) {
    const cfg = window.SENTORIN || {};
    const out = document.getElementById("brief-out");
    const phone = document.getElementById("brief-phone");
    if (phone && cfg.contactPhone) phone.textContent = "Or call " + cfg.contactPhone + ".";
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const f = new FormData(form);
      const pts = f.getAll("points");
      const body =
        "Agency: " + (f.get("agency") || "") + "\n" +
        "Name: " + (f.get("name") || "") + "\n" +
        "Email: " + (f.get("email") || "") + "\n" +
        "Points of interest: " + (pts.length ? pts.join(", ") : "Not sure yet") + "\n\n" +
        (f.get("msg") || "");
      const subject = "Sentorin briefing request: " + (f.get("agency") || "agency");
      if (cfg.contactEmail) {
        out.querySelector("p").textContent = "Your email app should open with the request filled in. If it doesn't, copy it below and send it to " + cfg.contactEmail + ".";
        location.href = "mailto:" + cfg.contactEmail + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
      } else {
        out.querySelector("p").textContent = "Your request is ready. Copy it and send it to the Sentorin team.";
      }
      out.querySelector("pre").textContent = "Subject: " + subject + "\n\n" + body;
      out.classList.add("show");
    });
    const copy = document.getElementById("brief-copy");
    copy && copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(out.querySelector("pre").textContent); copy.textContent = "Copied"; }
      catch (err) { copy.textContent = "Select the text to copy"; }
    });
  }

  /* App recordings: load and play only while on screen. With reduced motion they
     stay on their poster frame and show controls instead. */
  const vids = document.querySelectorAll("video[data-auto]");
  if (reduce) {
    vids.forEach((v) => { v.removeAttribute("loop"); v.controls = true; });
  } else if ("IntersectionObserver" in window) {
    const vio = new IntersectionObserver((ents) => {
      ents.forEach((en) => {
        const v = en.target;
        if (en.isIntersecting) { if (v.preload === "none") v.preload = "auto"; const p = v.play(); p && p.catch(() => {}); }
        else v.pause();
      });
    }, { threshold: 0.2 });
    vids.forEach((v) => vio.observe(v));
  } else {
    vids.forEach((v) => { v.autoplay = true; v.preload = "auto"; });
  }
})();
