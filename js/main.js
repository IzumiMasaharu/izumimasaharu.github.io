(function () {
    var topbar = document.querySelector(".topbar");
    function onScroll() { topbar.classList.toggle("scrolled", window.scrollY > 8); }
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    var links = document.querySelectorAll(".nav a");
    var sections = [];
    links.forEach(function (a) {
        var s = document.querySelector(a.getAttribute("href"));
        if (s) sections.push({ link: a, el: s });
    });
    function markActive() {
        var y = window.scrollY + window.innerHeight * 0.35;
        var current = null;
        sections.forEach(function (s) { if (s.el.offsetTop <= y) current = s; });
        links.forEach(function (a) { a.removeAttribute("aria-current"); });
        if (current) current.link.setAttribute("aria-current", "true");
    }
    window.addEventListener("scroll", markActive, { passive: true });
    window.addEventListener("resize", markActive);
    markActive();

    var reveals = document.querySelectorAll(".reveal");
    if ("IntersectionObserver" in window) {
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (e) {
                if (!e.isIntersecting) return;
                e.target.classList.add("in");
                io.unobserve(e.target);
            });
        }, { rootMargin: "0px 0px -8% 0px" });
        reveals.forEach(function (el, i) {
            el.style.transitionDelay = (i % 3) * 0.07 + "s";
            io.observe(el);
        });
    } else {
        reveals.forEach(function (el) { el.classList.add("in"); });
    }
})();
