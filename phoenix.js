/* VK Tech Learn — phoenix companion, site-wide.
   Flies in the screen's bottom-right corner, flaps its wings and drops fire.
   When the visitor uses the search box, it flies up, sits above the box and
   peeks in. On search (Enter / submit) it flies back to the corner.
   The artwork is inline SVG (transparent background). */
(function () {
  if (window.__vkPhoenix) return;
  window.__vkPhoenix = true;
  if (!document || !document.createElement) return;

  var CSS = `
  .phx {
    position: fixed; right: .9rem; bottom: 4.7rem; z-index: 74;
    width: 120px; height: 116px; pointer-events: none;
    transform: translate3d(0, 0, 0);
    transition: transform 1.15s cubic-bezier(.34, .9, .3, 1);
    will-change: transform;
  }
  .phx[hidden] { display: none; }
  .phx-inner {
    position: relative; width: 100%; height: 100%;
    transform-origin: 50% 85%; animation: phxHover 3.6s ease-in-out infinite;
  }
  .phx svg {
    display: block; width: 100%; height: 100%; overflow: visible;
    filter: drop-shadow(0 12px 16px rgba(0, 0, 0, .45));
  }
  .phx-glow { transform-box: fill-box; transform-origin: center; animation: phxGlow 3s ease-in-out infinite; }
  .phx-wing { transform-box: fill-box; }
  .phx-wing-l { transform-origin: 100% 55%; animation: phxFlapL 1.15s ease-in-out infinite; }
  .phx-wing-r { transform-origin: 0% 55%; animation: phxFlapR 1.15s ease-in-out infinite; }
  .phx-head { transform-box: fill-box; transform-origin: 55% 90%; animation: phxHead 3.6s ease-in-out infinite; }
  .phx-eye { transform-box: fill-box; transform-origin: center; animation: phxBlink 5.6s ease-in-out infinite; }
  .phx-eye-r { animation-delay: .14s; }
  .phx-pupil { transition: transform .3s ease; }
  .phx-ember { transform-box: fill-box; transform-origin: center; opacity: 0; }
  .phx-ember-l { animation: phxEmberL 1.7s linear infinite; }
  .phx-ember-r { animation: phxEmberR 1.7s linear infinite; }
  .phx-hide {
    position: absolute; right: -1px; top: 0; width: 20px; height: 20px; padding: 0;
    display: grid; place-items: center; border-radius: 50%; z-index: 2;
    pointer-events: auto; cursor: pointer; font-size: 11px; line-height: 1;
    color: #2a0a06; background: #ffd9b0; border: 1px solid rgba(60, 10, 0, .3);
    opacity: .5; transition: opacity .2s ease, background .2s ease;
  }
  .phx-hide:hover, .phx-hide:focus-visible { opacity: 1; background: #fff; }
  .phx[data-state="peek"] .phx-hide { opacity: 0; pointer-events: none; }
  .phx[data-state="peek"] .phx-inner { animation: phxPeek 1.8s ease-in-out infinite; }
  .phx[data-state="peek"] .phx-head { animation: phxPeekHead 1.8s ease-in-out infinite; }
  .phx[data-state="peek"] .phx-pupil { transform: translate(-1.2px, 1.8px); }
  .phx[data-state="peek"] .phx-wing-l { animation-duration: 1.7s; }
  .phx[data-state="peek"] .phx-wing-r { animation-duration: 1.7s; }

  @keyframes phxHover {
    0%, 100% { transform: translateY(0) rotate(-2deg); }
    50% { transform: translateY(-8px) rotate(2.5deg); }
  }
  @keyframes phxFlapL {
    0%, 100% { transform: rotate(13deg) scaleY(.97); }
    50% { transform: rotate(-24deg) scaleY(1.03); }
  }
  @keyframes phxFlapR {
    0%, 100% { transform: rotate(-13deg) scaleY(.97); }
    50% { transform: rotate(24deg) scaleY(1.03); }
  }
  @keyframes phxHead {
    0%, 100% { transform: rotate(-1.5deg); }
    50% { transform: rotate(2deg); }
  }
  @keyframes phxBlink {
    0%, 90%, 100% { transform: scaleY(1); }
    94% { transform: scaleY(.1); }
  }
  @keyframes phxGlow {
    0%, 100% { opacity: .3; transform: scale(.94); }
    50% { opacity: .55; transform: scale(1.06); }
  }
  @keyframes phxEmberL {
    0% { opacity: 0; transform: translate(0, 0) scale(.5); }
    14% { opacity: 1; }
    100% { opacity: 0; transform: translate(-16px, -34px) scale(.1); }
  }
  @keyframes phxEmberR {
    0% { opacity: 0; transform: translate(0, 0) scale(.5); }
    14% { opacity: 1; }
    100% { opacity: 0; transform: translate(16px, -34px) scale(.1); }
  }
  @keyframes phxPeek {
    0%, 100% { transform: translateY(0) rotate(5deg); }
    50% { transform: translateY(5px) rotate(9deg); }
  }
  @keyframes phxPeekHead {
    0%, 100% { transform: rotate(5deg); }
    50% { transform: rotate(11deg); }
  }
  @media (max-width: 640px) {
    .phx { right: .55rem; bottom: 4.5rem; width: 96px; height: 92px; }
  }
  @media (prefers-reduced-motion: reduce) {
    .phx { transition: none; }
    .phx-inner, .phx * { animation: none !important; }
  }
  `;

  var SVG = `
  <svg viewBox="0 0 120 118" aria-hidden="true" focusable="false">
    <defs>
      <radialGradient id="phxBodyG" cx="38%" cy="22%" r="86%">
        <stop offset="0" stop-color="#ff8a3d"></stop>
        <stop offset=".5" stop-color="#ea3524"></stop>
        <stop offset="1" stop-color="#9e0f1c"></stop>
      </radialGradient>
      <linearGradient id="phxWingG" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#ffc94d"></stop>
        <stop offset=".55" stop-color="#ff9a17"></stop>
        <stop offset="1" stop-color="#f04a1d"></stop>
      </linearGradient>
      <radialGradient id="phxGlowG" cx="50%" cy="50%" r="50%">
        <stop offset="0" stop-color="#ff7b00" stop-opacity=".55"></stop>
        <stop offset="1" stop-color="#ff2d00" stop-opacity="0"></stop>
      </radialGradient>
    </defs>

    <ellipse class="phx-glow" cx="60" cy="72" rx="47" ry="40" fill="url(#phxGlowG)"></ellipse>

    <g>
      <path d="M58 84 C54 96 44 105 30 111 C42 100 47 92 51 84 Z" fill="#a30f1c"></path>
      <path d="M60 86 C58 100 52 109 44 116 C55 106 58 97 61 88 Z" fill="#d81b1b"></path>
      <path d="M62 84 C66 96 76 105 90 111 C78 100 73 92 69 84 Z" fill="#a30f1c"></path>
      <path d="M60 86 C63 100 68 109 76 116 C65 106 63 97 60 88 Z" fill="#d81b1b"></path>
    </g>

    <g stroke="#f6a52b" stroke-width="3.4" stroke-linecap="round" fill="none">
      <path d="M55 91 C54 97 53 102 52 107"></path>
      <path d="M65 91 C66 97 67 102 68 107"></path>
    </g>
    <g stroke="#f6a52b" stroke-width="2.6" stroke-linecap="round" fill="none">
      <path d="M52 107 L46 110 M52 107 L52 113 M52 107 L58 110"></path>
      <path d="M68 107 L62 110 M68 107 L68 113 M68 107 L74 110"></path>
    </g>

    <g class="phx-wing phx-wing-l">
      <ellipse cx="46" cy="70" rx="8" ry="13" fill="#c81a1a" transform="rotate(14 46 70)"></ellipse>
      <path d="M47 63 C38 49 23 40 7 41 C17 49 29 57 42 69 Z" fill="url(#phxWingG)"></path>
      <path d="M47 70 C36 61 20 56 7 58 C19 64 31 71 43 79 Z" fill="#ff9a17"></path>
      <path d="M48 77 C38 73 26 75 13 85 C26 81 37 82 47 85 Z" fill="#f04a1d"></path>
    </g>
    <g class="phx-wing phx-wing-r">
      <ellipse cx="74" cy="70" rx="8" ry="13" fill="#c81a1a" transform="rotate(-14 74 70)"></ellipse>
      <path d="M73 63 C82 49 97 40 113 41 C103 49 91 57 78 69 Z" fill="url(#phxWingG)"></path>
      <path d="M73 70 C84 61 100 56 113 58 C101 64 89 71 77 79 Z" fill="#ff9a17"></path>
      <path d="M72 77 C82 73 94 75 107 85 C94 81 83 82 73 85 Z" fill="#f04a1d"></path>
    </g>

    <circle class="phx-ember phx-ember-l" cx="5" cy="36" r="3" fill="#ffd166" style="animation-delay:-.35s"></circle>
    <circle class="phx-ember phx-ember-r" cx="115" cy="36" r="3" fill="#ffd166" style="animation-delay:-.7s"></circle>

    <path d="M60 54 C70 54 77 64 75 76 C73 88 67 94 60 94 C53 94 47 88 45 76 C43 64 50 54 60 54 Z" fill="url(#phxBodyG)"></path>
    <ellipse cx="60" cy="79" rx="10.5" ry="12" fill="#ff8a3d" opacity=".32"></ellipse>

    <g class="phx-head">
      <path d="M44 44 C39 45 35 49 33 55 C39 51 43 49 46 47 Z" fill="#ff9f1c"></path>
      <path d="M76 44 C81 45 85 49 87 55 C81 51 77 49 74 47 Z" fill="#ff9f1c"></path>
      <path d="M60 28 C56 21 58 13 64 7 C62 15 66 19 68 24 C69 27 66 29 62 29 Z" fill="#ff6a00"></path>
      <path d="M52 30 C47 26 46 19 50 14 C50 20 53 23 56 26 Z" fill="#ffb703"></path>
      <path d="M68 30 C73 26 74 19 70 14 C70 20 67 23 64 26 Z" fill="#ffb703"></path>
      <circle cx="60" cy="43" r="16.5" fill="url(#phxBodyG)"></circle>
      <path d="M48.5 36.5 L58.5 39.5 M71.5 36.5 L61.5 39.5" stroke="#7a0d16" stroke-width="2.4" stroke-linecap="round" fill="none"></path>
      <g class="phx-eye">
        <ellipse cx="53.5" cy="42.5" rx="4.6" ry="5.1" fill="#fff6ec"></ellipse>
        <circle class="phx-pupil" cx="54.3" cy="43" r="2.4" fill="#3a0b0b"></circle>
        <circle cx="55.2" cy="41.6" r=".85" fill="#ffffff"></circle>
      </g>
      <g class="phx-eye phx-eye-r">
        <ellipse cx="66.5" cy="42.5" rx="4.6" ry="5.1" fill="#fff6ec"></ellipse>
        <circle class="phx-pupil" cx="65.7" cy="43" r="2.4" fill="#3a0b0b"></circle>
        <circle cx="66.6" cy="41.6" r=".85" fill="#ffffff"></circle>
      </g>
      <path d="M53 48.5 L67 48.5 L60 58 Z" fill="#ffb703"></path>
      <path d="M56.5 52.5 L63.5 52.5 L60 58.5 Z" fill="#e9800c"></path>
    </g>

    <circle class="phx-ember phx-ember-l" cx="7" cy="41" r="2.5" fill="#ffb703" style="animation-delay:-.2s"></circle>
    <circle class="phx-ember phx-ember-l" cx="14" cy="52" r="1.9" fill="#ff7b00" style="animation-delay:-.85s"></circle>
    <circle class="phx-ember phx-ember-l" cx="13" cy="84" r="2.1" fill="#ff9a17" style="animation-delay:-1.35s"></circle>
    <circle class="phx-ember phx-ember-r" cx="113" cy="41" r="2.5" fill="#ffb703" style="animation-delay:-.5s"></circle>
    <circle class="phx-ember phx-ember-r" cx="106" cy="52" r="1.9" fill="#ff7b00" style="animation-delay:-1.1s"></circle>
    <circle class="phx-ember phx-ember-r" cx="107" cy="84" r="2.1" fill="#ff9a17" style="animation-delay:-1.55s"></circle>
  </svg>`;

  var el = null;
  var input = null;
  var results = null;
  var tx = 0, ty = 0, sc = 1;
  var idleTimer = 0;
  var raf = 0;

  function style() {
    if (document.getElementById("phx-css")) return;
    var s = document.createElement("style");
    s.id = "phx-css";
    s.textContent = CSS;
    (document.head || document.documentElement).appendChild(s);
  }

  function apply() {
    el.style.transform = "translate3d(" + tx + "px," + ty + "px,0) scale(" + sc + ")";
  }

  function baseRect() {
    var cs = window.getComputedStyle(el);
    var w = el.offsetWidth, h = el.offsetHeight;
    var right = parseFloat(cs.right) || 0;
    var bottom = parseFloat(cs.bottom) || 0;
    return {
      left: window.innerWidth - right - w,
      top: window.innerHeight - bottom - h,
      width: w,
      height: h
    };
  }

  function searchInput() {
    var list = ["#site-search-input", ".ss-input", "#tool-search", ".tool-search"];
    for (var i = 0; i < list.length; i++) {
      var node = document.querySelector(list[i]);
      if (node && node.offsetParent !== null) return node;
    }
    return null;
  }

  function place() {
    if (!input) return;
    var r = input.getBoundingClientRect();
    if (!r.width) return;
    var b = baseRect();
    sc = window.innerWidth < 640 ? .82 : .9;
    var w = b.width * sc, h = b.height * sc;
    var cx = r.left + r.width * 0.72;
    var cy = r.top + 6 - h * 0.5;
    cx = Math.min(Math.max(cx, b.width * sc / 2 + 6), window.innerWidth - b.width * sc / 2 - 6);
    cy = Math.max(cy, h / 2 + 6);
    tx = cx - (b.left + b.width / 2);
    ty = cy - (b.top + b.height / 2);
    apply();
  }

  var retries = 0;
  function settle() {
    if (el.dataset.state !== "peek" || retries > 5) return;
    retries += 1;
    place();
    window.setTimeout(settle, 90);
  }

  var wanderTimer = 0;
  var flightTimer = 0;

  function stopWander() {
    window.clearTimeout(wanderTimer);
    window.clearTimeout(flightTimer);
  }

  /* Short flights around the corner every few seconds, so the phoenix never
     stands still. Skipped while it is perched over the search box. */
  function wander() {
    window.clearTimeout(wanderTimer);
    wanderTimer = window.setTimeout(function () {
      if (document.hidden || !el || el.hidden || el.dataset.state !== "idle") {
        wander();
        return;
      }
      var path = [[-10, -28], [-38, -14], [-20, 8], [0, 0]];
      var i = 0;
      (function step() {
        if (el.dataset.state !== "idle") {
          tx = 0; ty = 0; sc = 1; apply();
          return;
        }
        var p = path[i];
        i += 1;
        tx = p[0]; ty = p[1]; sc = 1;
        apply();
        if (i < path.length) flightTimer = window.setTimeout(step, 1400);
        else wander();
      })();
    }, 6500 + Math.random() * 5000);
  }

  function peek() {
    window.clearTimeout(idleTimer);
    if (!input) return;
    if (el.dataset.state === "peek") { place(); return; }
    stopWander();
    el.dataset.state = "peek";
    place();
    retries = 0;
    settle();
  }

  function idle() {
    window.clearTimeout(idleTimer);
    stopWander();
    el.dataset.state = "idle";
    tx = 0; ty = 0; sc = 1;
    apply();
    wander();
  }

  function schedule() {
    if (raf) return;
    raf = window.requestAnimationFrame(function () {
      raf = 0;
      if (el.dataset.state === "peek") place();
    });
  }

  function hideForVisit() {
    el.hidden = true;
    try { sessionStorage.setItem("vk-phoenix-off", "1"); } catch (e) {}
  }

  function wire() {
    var hide = el.querySelector(".phx-hide");
    if (hide) hide.addEventListener("click", function (e) {
      e.preventDefault();
      e.stopPropagation();
      hideForVisit();
    });

    input = searchInput();
    if (!input) return;
    results = document.getElementById("site-search-results");

    input.addEventListener("focus", peek);
    input.addEventListener("click", peek);
    input.addEventListener("input", peek);

    input.addEventListener("blur", function () {
      window.clearTimeout(idleTimer);
      idleTimer = window.setTimeout(function () {
        var active = document.activeElement;
        if (active && (active === input || (results && results.contains(active)))) return;
        idle();
      }, 900);
    });

    input.addEventListener("keydown", function (e) {
      if (e.key === "Enter") idle();
      else if (e.key === "Escape") idle();
    });

    var form = input.closest ? input.closest("form") : null;
    if (form) form.addEventListener("submit", idle);

    document.addEventListener("click", function (e) {
      var a = e.target && e.target.closest ? e.target.closest(".site-search-results a, .site-search-results button") : null;
      if (a) idle();
    });

    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
  }

  function mount() {
    if (el || document.getElementById("phx")) return;
    style();
    var off = false;
    try { off = sessionStorage.getItem("vk-phoenix-off") === "1"; } catch (e) {}
    if (off) return;

    el = document.createElement("div");
    el.className = "phx";
    el.id = "phx";
    el.dataset.state = "idle";
    el.innerHTML = '<button class="phx-hide" type="button" aria-label="Hide phoenix / फ़ीनिक्स छिपाएँ">✕</button>' +
      '<div class="phx-inner">' + SVG + '</div>';
    document.body.appendChild(el);
    apply();
    wire();
    wander();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
