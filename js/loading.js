(function () {
    var BASE = new URL("../", document.currentScript.src).href;
    var MIN_SHOW = 2700;
    var container = document.getElementById("loadingContainer");
    var bar = container && container.querySelector(".loadBar");
    var introStart = 0;
    var pageReady = false;
    var finished = false;

    var text = document.querySelector("#loadingContainer .text");
    var line = text ? text.textContent : "";
    if (text) {
        var chars = Array.from(line);
        text.setAttribute("aria-label", line);
        text.textContent = "";
        chars.forEach(function (ch, i) {
            var s = document.createElement("span");
            s.textContent = ch;
            s.style.setProperty("--d", i);
            text.appendChild(s);
        });
        text.classList.add("split");
    }

    // 资源加载完成或失败都算结束，失败时不阻塞页面展示
    function settle(promise) {
        return promise.then(function () {}, function () {});
    }

    function loadImage(src) {
        return new Promise(function (resolve) {
            var img = new Image();
            img.onload = img.onerror = resolve;
            img.src = src;
        });
    }

    function waitImage(img) {
        if (img.complete) return Promise.resolve();
        return new Promise(function (resolve) {
            img.addEventListener("load", resolve, { once: true });
            img.addEventListener("error", resolve, { once: true });
        });
    }

    function setProgress(p) {
        if (bar) bar.style.setProperty("--p", p);
    }

    function fontLoad(spec, sample) {
        return document.fonts ? settle(document.fonts.load(spec, sample)) : Promise.resolve();
    }

    // 开场素材：旋转图标和台词字体
    var introAssets = Promise.all([
        loadImage(BASE + "src/images/loading_icon.png"),
        fontLoad("1em Matisse", line)
    ]);

    // 页面资源：所有图片（懒加载的也提前加载）、字体、window load
    var images = Array.prototype.slice.call(document.images);
    images.forEach(function (img) {
        if (img.loading === "lazy") img.loading = "eager";
    });
    var total = images.length + 1;
    var done = 0;
    function tick() {
        done++;
        setProgress(Math.min(done / total, 1) * 0.92);
    }
    var pageAssets = Promise.all(images.map(function (img) {
        return waitImage(img).then(tick);
    }).concat([
        new Promise(function (resolve) {
            if (document.readyState === "complete") resolve();
            else window.addEventListener("load", resolve, { once: true });
        }).then(tick),
        document.fonts ? settle(document.fonts.ready) : Promise.resolve()
    ]));

    introAssets.then(function () {
        if (!container) return;
        introStart = Date.now();
        container.classList.add("ready");
        return pageAssets;
    }).then(function () {
        pageReady = true;
        setProgress(1);
        setTimeout(finish, Math.max(0, MIN_SHOW - (Date.now() - introStart)));
    });

    function finish() {
        if (finished || !pageReady) return;
        finished = true;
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
})();
