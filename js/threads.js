(function () {
    var canvas = document.querySelector(".threads");
    if (!canvas) return;
    var gl = canvas.getContext("webgl", { premultipliedAlpha: true, antialias: false, alpha: true });
    if (!gl) return;

    var vs = "attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}";
    var fs = [
        "precision highp float;",
        "uniform vec2 uRes;uniform float uTime;uniform vec2 uMouse;uniform float uDpr;uniform vec3 uCol[5];",
        "float curve(float x,float i){",
        "  float t=uTime;",
        "  float y=0.2+0.11*sin(x*2.6+t*0.32+i*1.25)+0.05*sin(x*6.3-t*0.47+i*2.1)+(i-2.)*0.028*sin(x*1.7+t*0.21);",
        "  float k=exp(-pow((x-uMouse.x)*3.2,2.));",
        "  return mix(y,uMouse.y,k*0.22);",
        "}",
        "void main(){",
        "  vec2 f=gl_FragCoord.xy;",
        "  float x=f.x/uRes.x;",
        "  float aspect=uRes.x/uRes.y;",
        "  vec4 acc=vec4(0.);",
        "  for(int n=0;n<5;n++){",
        "    float i=float(n);",
        "    float e=0.002;",
        "    float y=curve(x,i);",
        "    float s=(curve(x+e,i)-curve(x-e,i))/(2.*e)/aspect;",
        "    float d=abs(f.y/uRes.y-y)*uRes.y/sqrt(1.+s*s);",
        "    float w=(0.9+0.35*sin(x*9.+i+uTime*0.6))*uDpr;",
        "    float core=1.-smoothstep(w-0.8*uDpr,w+0.8*uDpr,d);",
        "    float glow=exp(-d/(16.*uDpr))*0.22;",
        "    float fade=smoothstep(0.,0.12,x)*smoothstep(1.,0.88,x);",
        "    float a=clamp(core*0.9+glow,0.,1.)*fade;",
        "    acc.rgb=acc.rgb*(1.-a)+uCol[n]*a;",
        "    acc.a=acc.a*(1.-a)+a;",
        "  }",
        "  gl_FragColor=acc;",
        "}"
    ].join("\n");

    function compile(type, src) {
        var s = gl.createShader(type);
        gl.shaderSource(s, src);
        gl.compileShader(s);
        return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null;
    }
    var v = compile(gl.VERTEX_SHADER, vs);
    var f = compile(gl.FRAGMENT_SHADER, fs);
    if (!v || !f) return;
    var prog = gl.createProgram();
    gl.attachShader(prog, v);
    gl.attachShader(prog, f);
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
    gl.useProgram(prog);

    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var loc = gl.getAttribLocation(prog, "p");
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

    var uRes = gl.getUniformLocation(prog, "uRes");
    var uTime = gl.getUniformLocation(prog, "uTime");
    var uMouse = gl.getUniformLocation(prog, "uMouse");
    var uDpr = gl.getUniformLocation(prog, "uDpr");
    gl.uniform3fv(gl.getUniformLocation(prog, "uCol"), new Float32Array([
        0.467, 0.733, 0.867,
        1.000, 0.533, 0.600,
        0.467, 0.867, 0.467,
        1.000, 0.867, 0.533,
        0.467, 0.467, 0.667
    ]));

    var dpr = 1;
    function resize() {
        dpr = Math.min(window.devicePixelRatio || 1, 1.5);
        var w = Math.round(canvas.clientWidth * dpr);
        var h = Math.round(canvas.clientHeight * dpr);
        if (canvas.width !== w || canvas.height !== h) {
            canvas.width = w;
            canvas.height = h;
            gl.viewport(0, 0, w, h);
        }
    }

    var mouse = { x: 0.7, y: 0.2 }, target = { x: 0.7, y: 0.2 };
    window.addEventListener("pointermove", function (e) {
        var r = canvas.getBoundingClientRect();
        target.x = (e.clientX - r.left) / r.width;
        target.y = Math.min(0.4, Math.max(0.05, 1 - (e.clientY - r.top) / r.height));
    }, { passive: true });

    var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var visible = true, running = false, t0 = performance.now();

    function draw(now) {
        resize();
        mouse.x += (target.x - mouse.x) * 0.05;
        mouse.y += (target.y - mouse.y) * 0.05;
        gl.uniform2f(uRes, canvas.width, canvas.height);
        gl.uniform1f(uTime, still ? 8.0 : (now - t0) / 1000);
        gl.uniform2f(uMouse, mouse.x, mouse.y);
        gl.uniform1f(uDpr, dpr);
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
    }

    function loop(now) {
        if (!visible || document.hidden) { running = false; return; }
        draw(now);
        requestAnimationFrame(loop);
    }
    function start() {
        if (still) { draw(performance.now()); return; }
        if (!running && visible && !document.hidden) { running = true; requestAnimationFrame(loop); }
    }

    if ("IntersectionObserver" in window) {
        new IntersectionObserver(function (e) { visible = e[0].isIntersecting; start(); }).observe(canvas);
    }
    document.addEventListener("visibilitychange", start);
    window.addEventListener("resize", function () { if (still) draw(performance.now()); });
    start();
})();
