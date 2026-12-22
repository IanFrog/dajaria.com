/* Local times in Cork and Hefei, and the current section in the navigation. The page works without it. */
(function () {
  "use strict";
  var times = document.querySelectorAll(".time[data-tz]");
  function tick() {
    var now = new Date();
    times.forEach(function (el) {
      try {
        el.textContent = new Intl.DateTimeFormat("en-GB", { timeZone: el.dataset.tz, hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).format(now);
      } catch (e) { el.textContent = ""; }
    });
  }
  tick();
  setTimeout(function () { tick(); setInterval(tick, 60000); }, 60050 - (Date.now() % 60000));

  if (!("IntersectionObserver" in window)) return;
  var links = {};
  document.querySelectorAll('.nav a[href^="#"]').forEach(function (a) { links[a.hash.slice(1)] = a; });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      var a = links[e.target.id];
      if (a) { if (e.isIntersecting) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); }
    });
  }, { rootMargin: "-45% 0px -54% 0px" });
  document.querySelectorAll("main section[id]").forEach(function (s) { io.observe(s); });
})();
