(function () {
    var userPaused = false;
    var waiting = false;
    var music = document.getElementById("bgm");
    var disc = document.getElementById("musicIcon");

    function setState(playing) {
        disc.setAttribute("aria-pressed", playing ? "false" : "true");
        var labelPlay = disc.dataset.labelPlay || "Play BGM";
        var labelPause = disc.dataset.labelPause || "Pause BGM";
        disc.setAttribute("aria-label", playing ? labelPause : labelPlay);
    }

    function tryPlay() {
        return music.play().then(function () { setState(true); });
    }

    function onFirstGesture(e) {
        if (!waiting || disc.contains(e.target)) return;
        waiting = false;
        document.removeEventListener("pointerdown", onFirstGesture, true);
        if (!userPaused) tryPlay().catch(function () {});
    }

    window.playBgm = function () {
        tryPlay().catch(function () {
            setState(false);
            waiting = true;
            document.addEventListener("pointerdown", onFirstGesture, true);
        });
    };

    disc.addEventListener("click", function () {
        waiting = false;
        if (music.paused) {
            userPaused = false;
            tryPlay().catch(function () {});
        } else {
            userPaused = true;
            music.pause();
            setState(false);
        }
    });
})();
