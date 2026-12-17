/* DAJARIA — the only script on the site.
   1. Office clocks and local times (with the date: Hefei is often a day ahead).
   2. Marks the navigation link of the section in view.
   Without JavaScript the clocks show no hands and the page works fully. */
(function () {
  "use strict";

  /* ---------- 1. Clocks ---------- */
  if (window.Intl && Intl.DateTimeFormat) {
    var fmt = {};
    var get = function (tz) {
      if (!fmt[tz]) {
        fmt[tz] = {
          time: new Intl.DateTimeFormat("en-GB", { timeZone: tz, hour: "2-digit", minute: "2-digit", hourCycle: "h23" }),
          date: new Intl.DateTimeFormat("en-GB", { timeZone: tz, weekday: "short", day: "numeric", month: "short" })
        };
      }
      return fmt[tz];
    };
    var hm = function (f, now) {
      var p = f.formatToParts(now), h = 0, m = 0;
      for (var i = 0; i < p.length; i++) {
        if (p[i].type === "hour") h = +p[i].value;
        if (p[i].type === "minute") m = +p[i].value;
      }
      return { h: h, m: m };
    };
    var clocks = document.querySelectorAll(".clock[data-tz]");
    var labels = document.querySelectorAll(".localtime[data-tz]");

    var tick = function () {
      var now = new Date(), i, f, t;
      for (i = 0; i < clocks.length; i++) {
        try {
          t = hm(get(clocks[i].getAttribute("data-tz")).time, now);
          clocks[i].querySelector(".clock__h").setAttribute("transform", "rotate(" + ((t.h % 12) * 30 + t.m * 0.5) + " 40 40)");
          clocks[i].querySelector(".clock__m").setAttribute("transform", "rotate(" + (t.m * 6) + " 40 40)");
          clocks[i].classList.add("is-live");
        } catch (e) { /* unknown time zone: the clock keeps no hands */ }
      }
      for (i = 0; i < labels.length; i++) {
        try {
          f = get(labels[i].getAttribute("data-tz"));
          labels[i].textContent = f.time.format(now) + " · " + f.date.format(now);
        } catch (e) { labels[i].textContent = ""; }
      }
    };
    tick();
    setTimeout(function () { tick(); setInterval(tick, 60000); }, 60000 - (Date.now() % 60000) + 50);
  }

  /* ---------- 2. Current section in the navigation ---------- */
  if ("IntersectionObserver" in window) {
    var links = document.querySelectorAll('.nav a[href^="#"]');
    var byId = {};
    for (var j = 0; j < links.length; j++) byId[links[j].getAttribute("href").slice(1)] = links[j];
    var current = null;
    var setCurrent = function (id) {
      if (current === id) return;
      if (current && byId[current]) byId[current].removeAttribute("aria-current");
      current = id;
      if (id && byId[id]) byId[id].setAttribute("aria-current", "true");
    };
    var io = new IntersectionObserver(function (entries) {
      for (var k = 0; k < entries.length; k++) {
        if (entries[k].isIntersecting) setCurrent(entries[k].target.id in byId ? entries[k].target.id : null);
      }
    }, { rootMargin: "-45% 0px -50% 0px" });
    var sections = document.querySelectorAll("main section[id]");
    for (var s = 0; s < sections.length; s++) io.observe(sections[s]);
  }
})();
