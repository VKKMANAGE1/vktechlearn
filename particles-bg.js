/* VK Tech Learn — global interactive particle network background.
 * Library: particles.js v2.0.0 (loaded once from CDN).
 * Config matches the CPWD e-Nirmit style; particle count is lowered on
 * small screens / low-end devices to keep the page smooth.
 */
(function () {
  'use strict';

  if (window.__vkParticlesBg) return;
  window.__vkParticlesBg = true;

  var CDN_URL = 'https://cdn.jsdelivr.net/particles.js/2.0.0/particles.min.js';
  var CONTAINER_ID = 'particles-js';

  function prefersReducedMotion() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function ensureContainer() {
    var el = document.getElementById(CONTAINER_ID);
    if (!el) {
      el = document.createElement('div');
      el.id = CONTAINER_ID;
      el.setAttribute('aria-hidden', 'true');
      if (document.body) document.body.insertBefore(el, document.body.firstChild);
    }
    return el;
  }

  function buildConfig() {
    var width = window.innerWidth || document.documentElement.clientWidth || 1024;
    var isMobile = width < 768;
    var lowPower = (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2) ||
      (navigator.deviceMemory && navigator.deviceMemory <= 2);
    var count = isMobile ? (lowPower ? 30 : 55) : (lowPower ? 45 : 80);

    return {
      "particles": {
        "number": {
          "value": count,
          "density": {
            "enable": true,
            "value_area": 980
          }
        },
        "color": {
          "value": "#b0b0b0"
        },
        "shape": {
          "type": "circle",
          "stroke": {
            "width": 1.8,
            "color": "#b0b0b0"
          }
        },
        "opacity": {
          "value": 0.7,
          "random": false
        },
        "size": {
          "value": 3,
          "random": true
        },
        "line_linked": {
          "enable": true,
          "distance": 150,
          "color": "#ffffff",
          "opacity": 0.4,
          "width": 1
        },
        "move": {
          "enable": true,
          "speed": 3,
          "direction": "none",
          "random": false,
          "straight": false,
          "out_mode": "out",
          "bounce": true,
          "attract": {
            "enable": false
          }
        }
      },
      "interactivity": {
        "detect_on": "window",
        "events": {
          "onhover": {
            "enable": true,
            "mode": "grab"
          },
          "onclick": {
            "enable": false,
            "mode": "push"
          },
          "resize": true
        },
        "modes": {
          "grab": {
            "distance": 240,
            "line_linked": {
              "opacity": 1
            }
          }
        }
      },
      // Draw at CSS pixels (not 2x). Fewer pixels to repaint each frame = smoother scroll.
      "retina_detect": false
    };
  }

  function init() {
    var el = ensureContainer();
    if (!el || typeof window.particlesJS !== 'function') return;
    // Never create a second canvas / second instance.
    if (el.querySelector('canvas')) return;
    if (window.pJSDom && window.pJSDom.length) return;
    window.particlesJS(CONTAINER_ID, buildConfig());
  }

  function loadLibrary(callback) {
    if (typeof window.particlesJS === 'function') {
      callback();
      return;
    }
    var existing = document.querySelector('script[data-vk-particles-lib]');
    if (existing) {
      if (existing.dataset.loaded === '1') callback();
      else existing.addEventListener('load', callback, { once: true });
      return;
    }
    var script = document.createElement('script');
    script.src = CDN_URL;
    script.async = true;
    script.setAttribute('data-vk-particles-lib', '1');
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
