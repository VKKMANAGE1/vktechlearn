/* VK Tech Learn — corner chatbot animation, site-wide.
   Plays the "Live chatbot" Lottie animation in the screen's bottom-right corner.
   Loaded from theme.js so every page that already loads theme.js gets it. */
(function () {
  if (window.__vkChatbotFx) return;
  window.__vkChatbotFx = true;
  if (!document || !document.createElement) return;

  var CDN_URL = 'https://cdn.jsdelivr.net/npm/lottie-web@5.12.2/build/player/lottie_light.min.js';
  var HOST_ID = 'chbfx';

  var CSS = `
  .chbfx {
    position: fixed; right: .9rem; bottom: 4.7rem; z-index: 74;
    width: 120px; height: 100px; pointer-events: none;
  }
  .chbfx svg { display: block; width: 100%; height: 100%; overflow: visible; }
  @media (max-width: 640px) {
    .chbfx { right: .55rem; bottom: 4.5rem; width: 96px; height: 80px; }
  }
  @media print { .chbfx { display: none !important; } }
  `;

  function prefersReducedMotion() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function addStyle() {
    if (document.getElementById('chbfx-css')) return;
    var s = document.createElement('style');
    s.id = 'chbfx-css';
    s.textContent = CSS;
    (document.head || document.documentElement).appendChild(s);
  }

  function dataUrl() {
    var tag = document.getElementById('vk-chatbot-js');
    if (tag && tag.dataset && tag.dataset.src) return tag.dataset.src;
    return '/live-chatbot.json';
  }

  function init() {
    if (document.getElementById(HOST_ID)) return;
    if (typeof window.lottie !== 'object' || !window.lottie || typeof window.lottie.loadAnimation !== 'function') return;
    addStyle();
    var host = document.createElement('div');
    host.className = 'chbfx';
    host.id = HOST_ID;
    host.setAttribute('aria-hidden', 'true');
    document.body.appendChild(host);
    try {
      window.lottie.loadAnimation({
        container: host,
        renderer: 'svg',
        loop: true,
        autoplay: !document.hidden,
        path: dataUrl(),
        rendererSettings: { preserveAspectRatio: 'xMidYMid meet' }
      });
    } catch (e) { /* ignore */ }
  }

  function loadLibrary(callback) {
    if (window.lottie && typeof window.lottie.loadAnimation === 'function') {
      callback();
      return;
    }
    var existing = document.querySelector('script[data-vk-lottie-lib]');
    if (existing) {
      if (existing.dataset.loaded === '1') callback();
      else existing.addEventListener('load', callback, { once: true });
      return;
    }
    var script = document.createElement('script');
    script.src = CDN_URL;
    script.async = true;
    script.setAttribute('data-vk-lottie-lib', '1');
    script.addEventListener('load', function () {
      script.dataset.loaded = '1';
      callback();
    }, { once: true });
    script.addEventListener('error', function () {
      // CDN blocked / offline: leave the page as it is, no console noise.
    }, { once: true });
    (document.head || document.documentElement).appendChild(script);
  }

  function start() {
    if (prefersReducedMotion()) return;
    loadLibrary(init);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start, { once: true });
  } else {
    start();
  }
})();
