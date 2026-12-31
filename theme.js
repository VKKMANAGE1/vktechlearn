/* Site-wide day / night theme.
   Night (dark) is the default. The choice is saved in localStorage under
   "vk-theme" and is applied on every page before the first paint, so a page
   opened after the homepage loads in the same theme. */
(function () {
  var KEY = "vk-theme";
  var root = document.documentElement;

  function saved() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }

  function theme() {
    return saved() === "day" ? "day" : "night";
  }

  function apply(name) {
    var day = name === "day";
    if (day) { root.setAttribute("data-theme", "day"); }
    else { root.removeAttribute("data-theme"); }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) { meta.setAttribute("content", day ? "#f4f7fb" : "#05060d"); }
    var label = document.getElementById("theme-label");
    if (label) { label.textContent = day ? "Day" : "Night"; }
    var button = document.getElementById("theme-toggle");
    if (button) {
      button.setAttribute("aria-label", day ? "Switch to night theme" : "Switch to day theme");
      button.setAttribute("aria-pressed", day ? "true" : "false");
    }
  }

  function mount() {
    if (!document.getElementById("theme-toggle") && document.body) {
      var button = document.createElement("button");
      button.type = "button";
      button.id = "theme-toggle";
      button.className = "theme-toggle";
      button.title = "Day / night theme";
      button.innerHTML = '<span class="t-icon t-sun" aria-hidden="true">\u2600\uFE0F</span>' +
        '<span class="t-icon t-moon" aria-hidden="true">\uD83C\uDF19</span>' +
        '<span id="theme-label"></span>';
      button.addEventListener("click", function () {
        var next = root.getAttribute("data-theme") === "day" ? "night" : "day";
        try { localStorage.setItem(KEY, next); } catch (e) { /* storage blocked */ }
        apply(next);
      });
      var host = document.querySelector(".post-head .wrap") || document.querySelector(".topbar") || document.querySelector("header .wrap") || document.body;
      host.appendChild(button);
    }
    apply(root.getAttribute("data-theme") === "day" ? "day" : theme());
  }

  /* Site-wide corner chatbot animation (see chatbot-fx.js). Loaded from this
     file so every page that already loads theme.js gets it without extra tags. */
  try {
    var self = document.currentScript;
    var base = self && self.src ? self.src.replace(/theme\.js(\?.*)?$/, "") : "";
    if (!document.getElementById("vk-chatbot-js")) {
      var fx = document.createElement("script");
      fx.id = "vk-chatbot-js";
      fx.src = "/chatbot-fx.js?v=4";
      fx.dataset.src = "/assets/animations/live-chatbot.json";
      fx.defer = true;
      (document.head || document.documentElement).appendChild(fx);
    }
  } catch (e) { /* ignore */ }

  /* Author name: every mention links to the profile page. */
  (function () {
    var NAME = "V\u00efn\u00e2\u00fd K\u00fashw\u00e2h\u00e5";
    var HREF = "/profile.html";
    function link() {
      if (/\/profile\.html$/.test(location.pathname)) return;
      var anchors = document.querySelectorAll("a");
      for (var i = 0; i < anchors.length; i++) {
        if (anchors[i].textContent.trim() === NAME) {
          anchors[i].setAttribute("href", HREF);
          anchors[i].removeAttribute("target");
        }
      }
      if (!document.body) return;
      var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
      var nodes = [];
      while (walker.nextNode()) {
        var n = walker.currentNode;
        if (n.nodeValue.indexOf(NAME) === -1) continue;
        var tag = n.parentNode && n.parentNode.nodeName;
        if (tag === "SCRIPT" || tag === "STYLE" || tag === "TEXTAREA" || tag === "CODE" || tag === "PRE" || tag === "A") continue;
        nodes.push(n);
      }
      for (var j = 0; j < nodes.length; j++) {
        var node = nodes[j], text = node.nodeValue, frag = document.createDocumentFragment();
        var idx = 0, pos;
        while ((pos = text.indexOf(NAME, idx)) !== -1) {
          if (pos > idx) frag.appendChild(document.createTextNode(text.slice(idx, pos)));
          var a = document.createElement("a");
          a.setAttribute("href", HREF);
          a.textContent = NAME;
          frag.appendChild(a);
          idx = pos + NAME.length;
        }
        if (idx < text.length) frag.appendChild(document.createTextNode(text.slice(idx)));
        node.parentNode.replaceChild(frag, node);
      }
    }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", link);
    else link();
  })();

  apply(theme());
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
