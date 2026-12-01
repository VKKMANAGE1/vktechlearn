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

  apply(theme());
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
