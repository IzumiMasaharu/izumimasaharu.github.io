(function () {
    var MIN_SHOW = 2700;
    var MAX_WAIT = 7000;
    var start = Date.now();
    var finished = false;

    var text = document.querySelector("#loadingContainer .text");
    if (text) {
        var chars = Array.from(text.textContent);
        text.setAttribute("aria-label", text.textContent);
        text.textContent = "";
        chars.forEach(function (ch, i) {
            var s = document.createElement("span");
            s.textContent = ch;
            s.style.setProperty("--d", i);
            text.appendChild(s);
        });
        text.classList.add("split");
    }

    function finish() {
        if (finished) return;
        finished = true;
        var container = document.getElementById("loadingContainer");
        var root = document.documentElement;
        if (!container) return;

        container.classList.add("fading");
        setTimeout(function () {
            container.classList.add("done");
            root.classList.remove("is-loading");
            root.classList.add("loaded");
        }, 450);
        setTimeout(function () { container.remove(); }, 450 + 1500);

        if (window.playBgm) window.playBgm();
    }

    window.addEventListener("load", function () {
        setTimeout(finish, Math.max(0, MIN_SHOW - (Date.now() - start)));
    });
    setTimeout(finish, MAX_WAIT);
})();
