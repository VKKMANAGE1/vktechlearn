/* VKTechLearn AI Assistant — floating robot launcher + chat window, site-wide.
 * Uses the uploaded "Live chatbot" Lottie animation as the launcher button.
 * Answers come from the website knowledge base through the Cloudflare Worker
 * endpoint /api/site-chat (see ai-worker/worker.js). No API key lives here.
 */
(function () {
  if (window.__vkChatbotFx) return;
  window.__vkChatbotFx = true;
  if (!document || !document.createElement) return;

  var API_BASE = 'https://site-d28594350583452e987524c38e89b7a9.freebuff.page';
  var SITE = 'https://vktechlearn.online';
  var LOTTIE_CDN = 'https://cdn.jsdelivr.net/npm/lottie-web@5.12.2/build/player/lottie_light.min.js';
  var ANIM_URL = '/assets/animations/live-chatbot.json';
  var STORE_KEY = 'vkbot-chat-v1';
  var LAUNCHER_ID = 'vkbot-launcher';
  var PANEL_ID = 'vkbot-panel';
  var MAX_HISTORY = 10;

  var WELCOME = 'Namaste! \uD83D\uDC4B\n\nWelcome to VKTechLearn!\n\nMain aapka AI Assistant hoon. Aap mujhse Hindi, English ya kisi bhi language mein sawal pooch sakte hain.\n\nAaj main aapki kya madad kar sakta hoon?';
  var START_CHIPS = [
    'Explore VKTechLearn',
    'Find Technology Tutorials',
    'Explore AI Articles',
    'Find Useful Tools',
    'Help me understand an article'
  ];
  var FOLLOW_CHIPS = [
    'Related articles dikhao',
    'Aur detail me samjhao',
    'Hindi me batao',
    'Kaunse free tools available hain?'
  ];

  var CSS = `
  .vkbot-launcher{position:fixed;right:.9rem;bottom:4.4rem;z-index:9990;display:flex;align-items:center;gap:.5rem;pointer-events:none;}
  .vkbot-launcher[hidden]{display:none!important;}
  .vkbot-launch{pointer-events:auto;position:relative;width:120px;height:100px;padding:0;border:0;background:transparent;cursor:pointer;display:grid;place-items:center;transition:transform .2s ease;filter:drop-shadow(0 0 10px rgba(0,229,255,.38)) drop-shadow(0 8px 14px rgba(0,0,0,.35));}
  .vkbot-launch:hover{transform:translateY(-3px) scale(1.06);filter:drop-shadow(0 0 16px rgba(0,229,255,.6)) drop-shadow(0 10px 16px rgba(0,0,0,.4));}
  .vkbot-launch:active{transform:scale(.97);}
  .vkbot-launch:focus-visible{outline:2px solid #00e5ff;outline-offset:4px;border-radius:22px;}
  .vkbot-launch-glow{position:absolute;inset:14%;border-radius:50%;background:radial-gradient(circle,rgba(0,229,255,.32),rgba(0,229,255,0) 70%);animation:vkbotPulse 2.8s ease-in-out infinite;pointer-events:none;}
  .vkbot-lottie{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;}
  .vkbot-lottie svg{width:100%;height:100%;display:block;overflow:visible;filter:none!important;}
  .vkbot-fallback{display:none;font-size:2.4rem;line-height:1;}
  .vkbot-launch.is-fallback .vkbot-fallback{display:block;}
  .vkbot-launch.is-fallback .vkbot-lottie{display:none;}
  .vkbot-tip{pointer-events:none;position:absolute;right:calc(100% + .25rem);top:50%;transform:translateY(-50%);white-space:nowrap;background:rgba(9,16,31,.94);color:#dbe6f5;border:1px solid rgba(0,229,255,.35);border-radius:10px;padding:.5rem .7rem;font:600 .78rem/1.2 Inter,Mukta,"Segoe UI",system-ui,sans-serif;box-shadow:0 10px 24px -12px rgba(0,0,0,.6);opacity:0;transition:opacity .2s ease;}
  .vkbot-tip small{display:block;font-weight:500;color:#8fa9c9;margin-top:.15rem;}
  .vkbot-launcher:hover .vkbot-tip,.vkbot-launch:focus-visible + .vkbot-tip{opacity:1;}
  .vkbot-tip b{color:#7ff3ff;}
  @keyframes vkbotPulse{0%,100%{opacity:.55;transform:scale(.92);}50%{opacity:1;transform:scale(1.08);}}


  /* ---- chat window: WhatsApp-style bubbles on the site's dark/light theme ---- */
  .vkbot-panel{position:fixed;right:1rem;bottom:1rem;z-index:9995;width:380px;height:550px;max-width:calc(100vw - 1.5rem);max-height:calc(100vh - 1.5rem);display:flex;flex-direction:column;overflow:hidden;border-radius:18px;background:#0b141a;color:#e9edef;border:1px solid rgba(0,229,255,.2);box-shadow:0 32px 70px -22px rgba(0,0,0,.85),0 0 0 1px rgba(255,255,255,.04),0 0 40px -16px rgba(0,168,132,.45);font-family:Inter,Mukta,"Segoe UI",system-ui,sans-serif;font-size:.88rem;line-height:1.5;transform-origin:bottom right;opacity:0;transform:translateY(18px) scale(.96);transition:opacity .22s ease,transform .22s cubic-bezier(.2,.9,.3,1);}
  .vkbot-panel[hidden]{display:none!important;}
  .vkbot-panel.is-open{opacity:1;transform:none;}
  .vkbot-head{display:flex;align-items:center;gap:.55rem;padding:.6rem .7rem;background:#1f2c34;color:#fff;flex:0 0 auto;border-bottom:1px solid rgba(255,255,255,.06);}
  .vkbot-avatar{width:38px;height:38px;flex:0 0 38px;border-radius:50%;background:#0b141a;border:1px solid rgba(0,168,132,.75);overflow:hidden;display:grid;place-items:center;}
  .vkbot-avatar .vkbot-lottie{position:static;width:100%;height:100%;}
  .vkbot-avatar .vkbot-fallback{display:block;font-size:1.2rem;}
  .vkbot-head-txt{min-width:0;flex:1 1 auto;}
  .vkbot-head-title{font-weight:700;font-size:.92rem;letter-spacing:.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
  .vkbot-head-status{display:flex;align-items:center;gap:.32rem;font-size:.7rem;color:#aebac1;}
  .vkbot-dot{width:7px;height:7px;border-radius:50%;background:#25d366;box-shadow:0 0 6px rgba(37,211,102,.8);animation:vkbotBlinkDot 2s ease-in-out infinite;}
  @keyframes vkbotBlinkDot{50%{opacity:.55;}}
  .vkbot-head-btn{flex:0 0 auto;width:30px;height:30px;border-radius:50%;border:0;background:transparent;color:#aebac1;font-size:.95rem;line-height:1;display:grid;place-items:center;cursor:pointer;transition:background .15s ease,color .15s ease;}
  .vkbot-head-btn:hover{background:rgba(255,255,255,.1);color:#fff;}
  .vkbot-head-btn:focus-visible{outline:2px solid #25d366;outline-offset:2px;}

  .vkbot-body{flex:1 1 auto;overflow-y:auto;overflow-x:hidden;padding:.8rem .75rem .55rem;display:flex;flex-direction:column;gap:.65rem;scroll-behavior:smooth;background-color:#0b141a;background-image:radial-gradient(rgba(255,255,255,.03) 1px,transparent 1px),radial-gradient(120% 70% at 100% 0%,rgba(0,168,132,.1),transparent 60%);background-size:18px 18px,100% 100%;scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.18) transparent;}
  .vkbot-body::-webkit-scrollbar{width:6px;}
  .vkbot-body::-webkit-scrollbar-thumb{background:rgba(255,255,255,.16);border-radius:99px;}
  #vkbot-msgs{display:flex;flex-direction:column;gap:.5rem;}
  .vkbot-msg{display:flex;gap:.4rem;max-width:100%;}
  .vkbot-msg.user{justify-content:flex-end;}
  .vkbot-bubble{position:relative;max-width:86%;padding:.45rem .65rem .3rem;border-radius:10px;word-wrap:break-word;overflow-wrap:anywhere;box-shadow:0 1px 1px rgba(0,0,0,.18);}
  .vkbot-msg.assistant .vkbot-bubble{background:#202c33;border-top-left-radius:2px;color:#e9edef;}
  .vkbot-msg.user .vkbot-bubble{background:#005c4b;border-top-right-radius:2px;color:#e9edef;white-space:pre-wrap;}
  .vkbot-bubble p{margin:.3rem 0;}
  .vkbot-bubble p:first-child{margin-top:0;}
  .vkbot-bubble p:last-child{margin-bottom:0;}
  .vkbot-bubble h1,.vkbot-bubble h2,.vkbot-bubble h3,.vkbot-bubble h4{margin:.55rem 0 .25rem;font-size:.93rem;color:#7ff3ff;line-height:1.3;}
  .vkbot-bubble ul,.vkbot-bubble ol{margin:.3rem 0;padding-left:1.15rem;}
  .vkbot-bubble li{margin:.15rem 0;}
  .vkbot-bubble a{color:#53bdeb;text-decoration:none;}
  .vkbot-bubble a:hover{text-decoration:underline;text-underline-offset:2px;}
  .vkbot-bubble code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.8em;background:rgba(0,0,0,.3);color:#a5f3fc;padding:.08em .35em;border-radius:5px;}
  .vkbot-bubble pre{position:relative;margin:.45rem 0;padding:.6rem .65rem;background:#0b141a;border:1px solid rgba(255,255,255,.08);border-radius:8px;overflow-x:auto;}
  .vkbot-bubble pre code{background:none;padding:0;color:#e2e8f0;}
  .vkbot-bubble blockquote{margin:.4rem 0;padding:.3rem .6rem;border-left:3px solid #00a884;background:rgba(0,168,132,.1);color:#c3d0d6;}
  .vkbot-bubble table{border-collapse:collapse;width:100%;margin:.45rem 0;font-size:.78rem;display:block;overflow-x:auto;}
  .vkbot-bubble th,.vkbot-bubble td{border:1px solid rgba(255,255,255,.12);padding:.28rem .45rem;text-align:left;vertical-align:top;min-width:72px;}
  .vkbot-bubble th{background:rgba(0,168,132,.16);color:#d8f7ec;}
  .vkbot-time{display:block;text-align:right;font-size:.62rem;line-height:1;margin-top:.22rem;color:rgba(233,237,239,.5);letter-spacing:.02em;white-space:nowrap;}
  .vkbot-msg.user .vkbot-time{color:rgba(233,237,239,.68);}
  .vkbot-typing{display:inline-flex;gap:.25rem;align-items:center;padding:.2rem 0;}
  .vkbot-typing i{width:6px;height:6px;border-radius:50%;background:#8696a0;display:inline-block;animation:vkbotTyping 1.1s infinite ease-in-out;}
  .vkbot-typing i:nth-child(2){animation-delay:.15s;}
  .vkbot-typing i:nth-child(3){animation-delay:.3s;}
  @keyframes vkbotTyping{0%,60%,100%{transform:translateY(0);opacity:.45;}30%{transform:translateY(-4px);opacity:1;}}
  .vkbot-src{margin:.45rem 0 .1rem;padding:.4rem .5rem;border-radius:8px;background:rgba(0,0,0,.22);}
  .vkbot-src-t{font-size:.64rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#8696a0;margin-bottom:.2rem;}
  .vkbot-src a{display:block;font-size:.76rem;line-height:1.4;margin:.18rem 0;color:#53bdeb;text-decoration:none;}
  .vkbot-src a:before{content:"\\2197  ";font-size:.72rem;color:#8696a0;}
  .vkbot-src a:hover{text-decoration:underline;text-underline-offset:2px;}
  .vkbot-actions{display:flex;gap:.3rem;margin-top:.35rem;flex-wrap:wrap;align-items:center;}
  .vkbot-act{border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.05);color:#aebac1;border-radius:999px;font:600 .68rem/1 Inter,Mukta,system-ui,sans-serif;padding:.34rem .58rem;cursor:pointer;display:inline-flex;align-items:center;gap:.25rem;transition:background .15s ease,color .15s ease;}
  .vkbot-act:hover{background:rgba(255,255,255,.12);color:#fff;}
  .vkbot-act:focus-visible{outline:2px solid #25d366;outline-offset:2px;}
  .vkbot-fbnote{align-self:center;font-size:.7rem;font-weight:600;color:#7fe0b0;padding:.25rem .1rem;}
  .vkbot-fbnote.is-err{color:#fca5a5;}
  .vkbot-err{color:#fecaca;background:rgba(220,38,38,.18);border:1px solid rgba(248,113,113,.35);border-radius:8px;padding:.45rem .55rem;margin-top:.3rem;font-size:.8rem;}

  .vkbot-chips{flex:0 0 auto;display:flex;gap:.4rem;flex-wrap:wrap;padding:.5rem .7rem;background:#111b21;border-top:1px solid rgba(255,255,255,.05);}
  .vkbot-chip{border:1px solid rgba(0,168,132,.5);background:rgba(0,168,132,.12);color:#d6f5ea;border-radius:999px;font:600 .73rem/1.2 Inter,Mukta,system-ui,sans-serif;padding:.42rem .75rem;cursor:pointer;transition:background .15s ease,border-color .15s ease,transform .15s ease;}
  .vkbot-chip:hover{background:rgba(0,168,132,.24);border-color:#25d366;transform:translateY(-1px);}
  .vkbot-chip:focus-visible{outline:2px solid #25d366;outline-offset:2px;}
  .vkbot-foot{flex:0 0 auto;display:flex;align-items:flex-end;gap:.45rem;padding:.5rem .6rem .65rem;background:#1f2c34;}
  .vkbot-input{flex:1 1 auto;resize:none;min-height:40px;max-height:112px;height:40px;padding:.58rem .85rem;border-radius:22px;border:1px solid transparent;background:#2a3942;color:#e9edef;font:500 .86rem/1.4 Inter,Mukta,"Segoe UI",system-ui,sans-serif;outline:none;}
  .vkbot-input:focus{border-color:rgba(37,211,102,.55);box-shadow:none;}
  .vkbot-input::placeholder{color:#8696a0;}
  .vkbot-send{flex:0 0 auto;width:42px;height:42px;border-radius:50%;border:0;background:#00a884;color:#fff;font-size:1.05rem;display:grid;place-items:center;cursor:pointer;box-shadow:0 4px 12px -6px rgba(0,168,132,.9);transition:transform .15s ease,background .15s ease;}
  .vkbot-send:hover{background:#06cf9c;}
  .vkbot-send:active{transform:scale(.94);}
  .vkbot-send:disabled{opacity:.5;cursor:not-allowed;}
  .vkbot-send:focus-visible{outline:2px solid #25d366;outline-offset:2px;}
  .vkbot-foot-note{display:none;}

  /* ---- day theme: WhatsApp light palette ---- */
  html[data-theme="day"] .vkbot-panel{background:#efeae2;color:#111b21;border-color:rgba(20,40,70,.16);box-shadow:0 30px 64px -24px rgba(20,40,70,.45),0 0 0 1px rgba(255,255,255,.6);}
  html[data-theme="day"] .vkbot-head{background:#008069;color:#fff;border-bottom-color:rgba(255,255,255,.12);}
  html[data-theme="day"] .vkbot-avatar{background:#efeae2;border-color:rgba(255,255,255,.65);}
  html[data-theme="day"] .vkbot-head-status{color:rgba(255,255,255,.85);}
  html[data-theme="day"] .vkbot-head-btn{color:rgba(255,255,255,.9);}
  html[data-theme="day"] .vkbot-head-btn:hover{background:rgba(255,255,255,.18);color:#fff;}
  html[data-theme="day"] .vkbot-body{background-color:#efeae2;background-image:radial-gradient(rgba(0,0,0,.035) 1px,transparent 1px),radial-gradient(120% 70% at 100% 0%,rgba(0,128,105,.08),transparent 60%);background-size:18px 18px,100% 100%;scrollbar-color:rgba(20,40,70,.25) transparent;}
  html[data-theme="day"] .vkbot-body::-webkit-scrollbar-thumb{background:rgba(20,40,70,.22);}
  html[data-theme="day"] .vkbot-msg.assistant .vkbot-bubble{background:#ffffff;color:#111b21;box-shadow:0 1px 1px rgba(20,40,70,.12);}
  html[data-theme="day"] .vkbot-msg.user .vkbot-bubble{background:#d9fdd3;color:#111b21;}
  html[data-theme="day"] .vkbot-time{color:rgba(17,27,33,.45);}
  html[data-theme="day"] .vkbot-msg.user .vkbot-time{color:rgba(17,27,33,.5);}
  html[data-theme="day"] .vkbot-bubble h1,html[data-theme="day"] .vkbot-bubble h2,html[data-theme="day"] .vkbot-bubble h3,html[data-theme="day"] .vkbot-bubble h4{color:#0e5f73;}
  html[data-theme="day"] .vkbot-bubble a,html[data-theme="day"] .vkbot-src a{color:#027eb5;}
  html[data-theme="day"] .vkbot-bubble code{background:rgba(0,0,0,.06);color:#0d3f4a;}
  html[data-theme="day"] .vkbot-bubble pre{background:#f4f1ea;border-color:rgba(20,40,70,.12);}
  html[data-theme="day"] .vkbot-bubble pre code{color:#16233a;}
  html[data-theme="day"] .vkbot-bubble blockquote{background:rgba(0,128,105,.07);color:#25384f;border-left-color:#008069;}
  html[data-theme="day"] .vkbot-bubble th,html[data-theme="day"] .vkbot-bubble td{border-color:rgba(20,40,70,.16);}
  html[data-theme="day"] .vkbot-bubble th{background:rgba(0,128,105,.1);color:#0d3f4a;}
  html[data-theme="day"] .vkbot-typing i{background:#008069;}
  html[data-theme="day"] .vkbot-src{background:rgba(0,0,0,.045);}
  html[data-theme="day"] .vkbot-src-t{color:#667781;}
  html[data-theme="day"] .vkbot-act{border-color:rgba(0,128,105,.28);background:rgba(0,128,105,.06);color:#075e54;}
  html[data-theme="day"] .vkbot-act:hover{background:rgba(0,128,105,.15);color:#043b34;}
  html[data-theme="day"] .vkbot-fbnote{color:#0e7a4f;}
  html[data-theme="day"] .vkbot-fbnote.is-err{color:#b91c1c;}
  html[data-theme="day"] .vkbot-chips{background:#f0f2f5;border-top-color:rgba(20,40,70,.08);}
  html[data-theme="day"] .vkbot-chip{border-color:rgba(0,128,105,.35);background:rgba(0,128,105,.07);color:#075e54;}
  html[data-theme="day"] .vkbot-chip:hover{background:rgba(0,128,105,.16);border-color:#008069;color:#043b34;}
  html[data-theme="day"] .vkbot-foot{background:#f0f2f5;}
  html[data-theme="day"] .vkbot-input{background:#ffffff;color:#111b21;border-color:rgba(20,40,70,.1);}
  html[data-theme="day"] .vkbot-input::placeholder{color:#667781;}
  html[data-theme="day"] .vkbot-input:focus{border-color:rgba(0,128,105,.5);}
  html[data-theme="day"] .vkbot-send{background:#008069;}
  html[data-theme="day"] .vkbot-send:hover{background:#017561;}
  html[data-theme="day"] .vkbot-tip{background:#ffffff;color:#16233a;border-color:rgba(0,119,143,.35);}
  html[data-theme="day"] .vkbot-tip small{color:#55688a;}
  html[data-theme="day"] .vkbot-tip b{color:#00778f;}

  @media (max-width:640px){
    .vkbot-launcher{right:.55rem;bottom:4.2rem;}
    .vkbot-launch{width:96px;height:80px;}
    .vkbot-tip{display:none;}
    .vkbot-panel{right:.5rem;left:.5rem;bottom:.5rem;width:auto;height:min(82vh,600px);max-width:none;max-height:calc(100vh - 1rem);border-radius:16px;}
    .vkbot-bubble{max-width:92%;}
    .vkbot-input{font-size:16px;}
    .vkbot-head{gap:.4rem;padding:.55rem .6rem;}
    .vkbot-head-title{font-size:.86rem;}
    .vkbot-head-status{font-size:.65rem;}
    .vkbot-avatar{width:36px;height:36px;flex:0 0 36px;}
  }
  @media print{.vkbot-launcher,.vkbot-panel{display:none!important;}}
  @media (prefers-reduced-motion:reduce){
    .vkbot-launch,.vkbot-panel,.vkbot-tip{transition:none!important;}
    .vkbot-launch-glow,.vkbot-dot,.vkbot-typing i{animation:none!important;}
    .vkbot-body{scroll-behavior:auto;}
  }

  `;

  var state = {
    open: false,
    busy: false,
    messages: [],
    chips: START_CHIPS.slice(),
    lottieReady: false
  };
  var els = {};

  function prefersReduced() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function addStyle() {
    if (document.getElementById('vkbot-css')) return;
    var s = document.createElement('style');
    s.id = 'vkbot-css';
    s.textContent = CSS;
    (document.head || document.documentElement).appendChild(s);
  }

  function esc(text) {
    return String(text == null ? '' : text)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  /* ---------- small markdown renderer (safe: input is escaped first) ---------- */
  function inlineMd(text) {
    var held = [];
    var keep = function (html) { held.push(html); return '\u0001' + (held.length - 1) + '\u0001'; };
    var out = String(text);
    out = out.replace(/`([^`\n]+)`/g, function (m, c) { return keep('<code>' + c + '</code>'); });
    out = out.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, function (m, label, url) {
      return keep('<a href="' + url + '" target="_blank" rel="noopener">' + label + '</a>');
    });
    out = out.replace(/(^|[\s(])(https?:\/\/[^\s<)]+)/g, function (m, pre, url) {
      return pre + keep('<a href="' + url + '" target="_blank" rel="noopener">' + url + '</a>');
    });
    out = out.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
    out = out.replace(/(^|[^*])\*([^*\n]+)\*(?!\*)/g, '$1<em>$2</em>');
    out = out.replace(/\u0001(\d+)\u0001/g, function (m, i) { return held[Number(i)] || ''; });
    return out;
  }

  function mdToHtml(src) {
    var text = esc(src);
    var blocks = [];
    text = text.replace(/```([\w#+.-]*)\n([\s\S]*?)```/g, function (m, lang, code) {
      blocks.push('<pre><code>' + code.replace(/\n$/, '') + '</code></pre>');
      return '\u0002B' + (blocks.length - 1) + '\u0002';
    });
    var lines = text.split('\n');
    var html = [];
    var i = 0;
    var para = [];
    function flushPara() {
      if (para.length) { html.push('<p>' + inlineMd(para.join('<br>')) + '</p>'); para = []; }
    }
    while (i < lines.length) {
      var line = lines[i];
      var t = line.trim();
      var bm = /^\u0002B(\d+)\u0002$/.exec(t);
      if (bm) { flushPara(); html.push(blocks[Number(bm[1])]); i++; continue; }
      if (!t) { flushPara(); i++; continue; }
      var hm = /^(#{1,4})\s+(.*)$/.exec(t);
      if (hm) { flushPara(); html.push('<h3>' + inlineMd(hm[2].replace(/^#+\s*/, '')) + '</h3>'); i++; continue; }
      if (/^(-{3,}|\*{3,}|_{3,})$/.test(t)) { flushPara(); html.push('<hr>'); i++; continue; }
      if (/^&gt;\s?/.test(t)) {
        flushPara();
        var q = [];
        while (i < lines.length && /^\s*&gt;\s?/.test(lines[i])) { q.push(lines[i].trim().replace(/^&gt;\s?/, '')); i++; }
        html.push('<blockquote>' + inlineMd(q.join('<br>')) + '</blockquote>');
        continue;
      }
      // table
      if (t.charAt(0) === '|' && i + 1 < lines.length && /^\s*\|?[\s:|-]+\|?\s*$/.test(lines[i + 1]) && lines[i + 1].indexOf('-') !== -1) {
        flushPara();
        var splitRow = function (row) {
          return row.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(function (c) { return c.trim(); });
        };
        var head = splitRow(lines[i]);
        i += 2;
        var rows = [];
        while (i < lines.length && lines[i].trim().charAt(0) === '|') { rows.push(splitRow(lines[i])); i++; }
        var tbl = '<table><thead><tr>' + head.map(function (c) { return '<th>' + inlineMd(c) + '</th>'; }).join('') + '</tr></thead><tbody>';
        tbl += rows.map(function (r) { return '<tr>' + r.map(function (c) { return '<td>' + inlineMd(c) + '</td>'; }).join('') + '</tr>'; }).join('');
        html.push(tbl + '</tbody></table>');
        continue;
      }
      // lists
      if (/^\s*([-*+]|\d+\.)\s+/.test(line)) {
        flushPara();
        var ordered = /^\s*\d+\.\s+/.test(line);
        var items = [];
        while (i < lines.length && /^\s*([-*+]|\d+\.)\s+/.test(lines[i])) {
          items.push('<li>' + inlineMd(lines[i].trim().replace(/^([-*+]|\d+\.)\s+/, '')) + '</li>');
          i++;
        }
        html.push((ordered ? '<ol>' : '<ul>') + items.join('') + (ordered ? '</ol>' : '</ul>'));
        continue;
      }
      para.push(line);
      i++;
    }
    flushPara();
    return html.join('');
  }

  /* ---------------------------- message rendering ---------------------------- */
  function fullUrl(u) {
    if (/^https?:\/\//i.test(u)) return u;
    return SITE + (u.charAt(0) === '/' ? u : '/' + u);
  }

  function appendTime(msg, bubble) {
    if (!msg || !msg.t || !bubble) return;
    if (msg.pending && !msg.content) return;
    var d = new Date(msg.t);
    var hh = d.getHours();
    var mm = d.getMinutes();
    var t = document.createElement('span');
    t.className = 'vkbot-time';
    t.textContent = (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm;
    bubble.appendChild(t);
  }

  function buildBubble(msg, index) {
    var row = document.createElement('div');
    row.className = 'vkbot-msg ' + msg.role;
    row.dataset.index = String(index);
    var bubble = document.createElement('div');
    bubble.className = 'vkbot-bubble';
    row.appendChild(bubble);
    return { row: row, bubble: bubble };
  }

  function renderMsgContent(msg, bubble, index) {
    if (msg.role === 'user') {
      bubble.textContent = msg.content;
      return;
    }
    if (msg.pending && !msg.content) {
      bubble.innerHTML = '<span class="vkbot-typing" aria-label="AI is typing"><i></i><i></i><i></i></span>';
      return;
    }
    var html = mdToHtml(msg.content || '');
    if (msg.error) {
      html += '<div class="vkbot-err">' + esc(msg.error) + '</div>';
    }
    bubble.innerHTML = html || (msg.pending ? '<span class="vkbot-typing"><i></i><i></i><i></i></span>' : '');
    if (msg.sources && msg.sources.length) {
      var src = document.createElement('div');
      src.className = 'vkbot-src';
      var title = document.createElement('div');
      title.className = 'vkbot-src-t';
      title.textContent = 'Sources';
      src.appendChild(title);
      msg.sources.slice(0, 6).forEach(function (s) {
        var a = document.createElement('a');
        a.href = fullUrl(s.u);
        a.target = '_blank';
        a.rel = 'noopener';
        a.textContent = s.t || s.u;
        src.appendChild(a);
      });
      bubble.appendChild(src);
    }
    var isWelcome = index === 0 && msg.role === 'assistant' && msg.content === WELCOME;
    if (!msg.pending && !isWelcome && (msg.error || msg.content)) {
      var acts = document.createElement('div');
      acts.className = 'vkbot-actions';
      if (msg.content && !msg.error) {
        var copy = document.createElement('button');
        copy.type = 'button';
        copy.className = 'vkbot-act';
        copy.textContent = '\u2398 Copy';
        copy.addEventListener('click', function () {
          var text = msg.content;
          var done = function () { copy.textContent = '\u2713 Copied'; setTimeout(function () { copy.textContent = '\u2398 Copy'; }, 1400); };
          if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, function () {});
          else {
            var ta = document.createElement('textarea');
            ta.value = text; document.body.appendChild(ta); ta.select();
            try { document.execCommand('copy'); } catch (e) {}
            document.body.removeChild(ta); done();
          }
        });
        acts.appendChild(copy);
      }
      if (msg.role === 'assistant' && msg.content && !msg.error) {
        if (msg.feedback === 1 || msg.feedback === -1) {
          var note = document.createElement('span');
          note.className = 'vkbot-fbnote';
          note.textContent = msg.feedback === 1 ? '\u2713 Thanks! Feedback saved.' : '\u2713 Thanks! Isse search behtar karenge.';
          acts.appendChild(note);
        } else {
          [['\uD83D\uDC4D Helpful', 1], ['\uD83D\uDC4E Not helpful', -1]].forEach(function (pair) {
            var fb = document.createElement('button');
            fb.type = 'button';
            fb.className = 'vkbot-act vkbot-fb';
            fb.textContent = pair[0];
            fb.setAttribute('aria-label', pair[1] === 1 ? 'Mark this answer helpful' : 'Mark this answer not helpful');
            fb.addEventListener('click', function () { sendFeedback(msg, pair[1]); });
            acts.appendChild(fb);
          });
        }
        if (msg.feedbackError) {
          var ferr = document.createElement('span');
          ferr.className = 'vkbot-fbnote is-err';
          ferr.textContent = 'Feedback save nahi hua. Dobara try karein.';
          acts.appendChild(ferr);
        }
      }
      var isLast = index === state.messages.length - 1;
      if (isLast && !state.busy) {
        var regen = document.createElement('button');
        regen.type = 'button';
        regen.className = 'vkbot-act';
        regen.textContent = '\u21bb Regenerate';
        regen.addEventListener('click', function () { regenerate(); });
        acts.appendChild(regen);
      }
      if (msg.error) {
        var retry = document.createElement('button');
        retry.type = 'button';
        retry.className = 'vkbot-act';
        retry.textContent = '\u21bb Retry';
        retry.addEventListener('click', function () { regenerate(); });
        acts.appendChild(retry);
      }
      bubble.appendChild(acts);
    }
  }

  function sendFeedback(msg, rating) {
    if (!msg || msg.feedback || msg._sending) return;
    var idx = state.messages.indexOf(msg);
    var question = '';
    for (var i = idx - 1; i >= 0; i--) {
      if (state.messages[i].role === 'user') { question = state.messages[i].content; break; }
    }
    if (!question) return;
    msg._sending = true;
    msg.feedbackError = false;
    msg.feedback = rating;
    renderMessages();
    save();
    fetch(API_BASE + '/api/site-chat-feedback', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        rating: rating,
        question: question,
        answer: String(msg.content || '').slice(0, 2000),
        sources: (msg.sources || []).map(function (s) { return fullUrl(s.u); }),
        page: location.href
      })
    }).then(function (res) {
      msg._sending = false;
      if (!res.ok) throw new Error('save failed');
    }).catch(function () {
      msg._sending = false;
      msg.feedback = null;
      msg.feedbackError = true;
      renderMessages();
      save();
    });
  }

  var renderQueued = false;
  function renderMessages() {
    if (!els.msgs) return;
    els.msgs.innerHTML = '';
    state.messages.forEach(function (msg, index) {
      var parts = buildBubble(msg, index);
      els.msgs.appendChild(parts.row);
      renderMsgContent(msg, parts.bubble, index);
      appendTime(msg, parts.bubble);
    });
    scrollDown();
  }

  function updateLastMessage() {
    if (renderQueued) return;
    renderQueued = true;
    var run = function () {
      renderQueued = false;
      var last = state.messages.length - 1;
      var row = els.msgs && els.msgs.querySelector('.vkbot-msg[data-index="' + last + '"]');
      if (!row) { renderMessages(); return; }
      var lb = row.querySelector('.vkbot-bubble');
      renderMsgContent(state.messages[last], lb, last);
      appendTime(state.messages[last], lb);
      scrollDown();
    };
    if (window.requestAnimationFrame) window.requestAnimationFrame(run); else setTimeout(run, 50);
  }

  function scrollDown() {
    if (els.body) els.body.scrollTop = els.body.scrollHeight;
  }

  function renderChips() {
    if (!els.chips) return;
    els.chips.innerHTML = '';
    var list = state.chips || [];
    if (state.busy || !list.length) { els.chips.style.display = 'none'; return; }
    els.chips.style.display = 'flex';
    list.slice(0, 6).forEach(function (label) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'vkbot-chip';
      b.textContent = label;
      b.addEventListener('click', function () { sendMessage(label); });
      els.chips.appendChild(b);
    });
  }

  /* ------------------------------- chat logic ------------------------------- */
  // Chat lives in memory only: a page refresh starts a fresh conversation.
  function save() {}

  function resetChat() {
    state.messages = [{ role: 'assistant', content: WELCOME, t: Date.now() }];
    state.chips = START_CHIPS.slice();
    state.busy = false;
    save();
    renderMessages();
    renderChips();
  }

  function apiMessages() {
    return state.messages
      .filter(function (m, i) { return !(i === 0 && m.role === 'assistant' && m.content === WELCOME); })
      .filter(function (m) { return m.content && !m.error; })
      .slice(-MAX_HISTORY)
      .map(function (m) { return { role: m.role, content: m.content }; });
  }

  function regenerate() {
    if (state.busy) return;
    var last = state.messages[state.messages.length - 1];
    if (last && last.role === 'assistant') {
      state.messages.pop();
      if (state.messages.length && state.messages[state.messages.length - 1].role === 'user') {
        var question = state.messages.pop().content;
        renderMessages();
        ask(question);
      } else {
        renderMessages();
      }
    }
  }

  function sendMessage(text) {
    var q = String(text || '').trim();
    if (!q || state.busy) return;
    ask(q);
  }

  function ask(question) {
    var now = Date.now();
    state.messages.push({ role: 'user', content: question, t: now });
    state.chips = [];
    state.busy = true;
    var answer = { role: 'assistant', content: '', sources: null, pending: true, t: now };
    state.messages.push(answer);
    els.input.value = '';
    autoGrow();
    renderMessages();
    renderChips();
    save();
    streamAnswer(answer);
  }

  function streamAnswer(answer) {
    var payload = { messages: apiMessages(), page: location.href };
    fetch(API_BASE + '/api/site-chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    }).then(function (res) {
      if (!res.ok) {
        return res.json().catch(function () { return {}; }).then(function (data) {
          throw new Error(data.error || ('Server error ' + res.status));
        });
      }
      if (!res.body || !res.body.getReader) {
        return res.text().then(function (text) { handleSseText(text, answer); });
      }
      var reader = res.body.getReader();
      var decoder = new TextDecoder();
      var buffer = '';
      var pump = function () {
        return reader.read().then(function (chunk) {
          if (chunk.done) { finishAnswer(answer); return; }
          buffer += decoder.decode(chunk.value, { stream: true });
          var parts = buffer.split('\n\n');
          buffer = parts.pop() || '';
          parts.forEach(function (part) { handleFrame(part, answer); });
          return pump();
        });
      };
      return pump();
    }).catch(function (error) {
      answer.pending = false;
      answer.error = (error && error.message ? error.message : 'Connection failed') + ' — internet check karein ya thodi der baad Retry karein.';
      state.busy = false;
      updateLastMessage();
      renderChips();
    });
  }

  function handleFrame(part, answer) {
    part.split('\n').forEach(function (line) {
      var t = line.trim();
      if (t.indexOf('data:') !== 0) return;
      var data = t.slice(5).trim();
      if (!data || data === '[DONE]') return;
      var frame;
      try { frame = JSON.parse(data); } catch (e) { return; }
      if (frame.sources) answer.sources = frame.sources;
      if (frame.delta) { answer.content += frame.delta; answer.pending = false; updateLastMessage(); }
      if (frame.error) { answer.error = String(frame.error); answer.pending = false; }
    });
  }

  function handleSseText(text, answer) {
    text.split('\n\n').forEach(function (part) { handleFrame(part, answer); });
    finishAnswer(answer);
  }

  function finishAnswer(answer) {
    if (!state.busy) return;
    answer.pending = false;
    state.busy = false;
    if (!answer.content && !answer.error) {
      answer.error = 'Koi jawab nahi mila. Retry karein.';
    }
    if (answer.content && !answer.error) {
      state.chips = FOLLOW_CHIPS.slice();
    }
    updateLastMessage();
    renderChips();
    save();
  }

  /* ------------------------------ open / close ------------------------------ */
  function openChat() {
    if (state.open) return;
    state.open = true;
    els.panel.hidden = false;
    els.launcher.hidden = true;
    els.btn.setAttribute('aria-expanded', 'true');
    if (window.requestAnimationFrame) requestAnimationFrame(function () { els.panel.classList.add('is-open'); });
    else els.panel.classList.add('is-open');
    renderMessages();
    renderChips();
    setTimeout(function () { try { els.input.focus({ preventScroll: true }); } catch (e) { els.input.focus(); } }, 180);
  }

  function closeChat() {
    if (!state.open) return;
    state.open = false;
    els.panel.classList.remove('is-open');
    els.btn.setAttribute('aria-expanded', 'false');
    var done = function () {
      if (state.open) return;
      els.panel.hidden = true;
      els.launcher.hidden = false;
    };
    if (prefersReduced()) done(); else setTimeout(done, 200);
  }

  function autoGrow() {
    var ta = els.input;
    if (!ta) return;
    ta.style.height = '38px';
    ta.style.height = Math.min(ta.scrollHeight, 112) + 'px';
  }

  function buildUi() {
    addStyle();
    // Launcher (robot animation is the button)
    var launcher = document.createElement('div');
    launcher.className = 'vkbot-launcher';
    launcher.id = LAUNCHER_ID;
    launcher.innerHTML =
      '<button class="vkbot-launch" id="vkbot-btn" type="button" aria-label="Open VKTechLearn AI Assistant chat" aria-haspopup="dialog" aria-expanded="false" title="Chat with VKTechLearn AI">' +
        '<span class="vkbot-launch-glow" aria-hidden="true"></span>' +
        '<span class="vkbot-lottie" id="vkbot-launch-lottie" aria-hidden="true"></span>' +
        '<span class="vkbot-fallback" aria-hidden="true">\uD83E\uDD16</span>' +
      '</button>' +
      '<span class="vkbot-tip" id="vkbot-tip" role="tooltip"><b>Chat with VKTechLearn AI</b><small>Namaste! Ask me anything.</small></span>';
    var panel = document.createElement('section');
    panel.className = 'vkbot-panel';
    panel.id = PANEL_ID;
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-label', 'VKTechLearn AI Assistant');
    panel.setAttribute('aria-modal', 'false');
    panel.hidden = true;
    panel.innerHTML =
      '<div class="vkbot-head">' +
        '<div class="vkbot-avatar" aria-hidden="true"><span class="vkbot-lottie" id="vkbot-head-lottie"></span><span class="vkbot-fallback">\uD83E\uDD16</span></div>' +
        '<div class="vkbot-head-txt">' +
          '<div class="vkbot-head-title">VKTechLearn AI Assistant</div>' +
          '<div class="vkbot-head-status"><span class="vkbot-dot" aria-hidden="true"></span><span>Online \u2022 Hindi, English &amp; more</span></div>' +
        '</div>' +
        '<button type="button" class="vkbot-head-btn" id="vkbot-clear" title="Clear chat" aria-label="Clear chat">\u21ba</button>' +
        '<button type="button" class="vkbot-head-btn" id="vkbot-min" title="Minimize" aria-label="Minimize chat">\u2013</button>' +
        '<button type="button" class="vkbot-head-btn" id="vkbot-close" title="Close" aria-label="Close chat">\u2715</button>' +
      '</div>' +
      '<div class="vkbot-body" id="vkbot-body"><div id="vkbot-msgs" aria-live="polite"></div></div>' +
      '<div class="vkbot-chips" id="vkbot-chips"></div>' +
      '<div class="vkbot-foot">' +
        '<textarea class="vkbot-input" id="vkbot-input" rows="1" placeholder="Apna sawal likhein… (Hindi / English)" aria-label="Type your question"></textarea>' +
        '<button type="button" class="vkbot-send" id="vkbot-send" aria-label="Send message" title="Send">\u27A4</button>' +
      '</div>';
    document.body.appendChild(launcher);
    document.body.appendChild(panel);

    els.launcher = launcher;
    els.btn = document.getElementById('vkbot-btn');
    els.tip = document.getElementById('vkbot-tip');
    els.panel = panel;
    els.body = document.getElementById('vkbot-body');
    els.msgs = document.getElementById('vkbot-msgs');
    els.chips = document.getElementById('vkbot-chips');
    els.input = document.getElementById('vkbot-input');
    els.send = document.getElementById('vkbot-send');

    els.btn.addEventListener('click', function (e) { e.preventDefault(); openChat(); });
    els.btn.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openChat(); }
    });
    document.getElementById('vkbot-close').addEventListener('click', closeChat);
    document.getElementById('vkbot-min').addEventListener('click', closeChat);
    document.getElementById('vkbot-clear').addEventListener('click', function () { if (!state.busy) resetChat(); });
    els.send.addEventListener('click', function () { sendMessage(els.input.value); });
    els.input.addEventListener('input', autoGrow);
    els.input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        sendMessage(els.input.value);
      }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && state.open) closeChat();
    });
    document.addEventListener('pointerdown', function (e) {
      if (!state.open) return;
      var t = e.target;
      if (els.panel.contains(t) || els.launcher.contains(t)) return;
      closeChat();
    }, true);
  }

  function mountLottie(containerId, extra) {
    var box = document.getElementById(containerId);
    if (!box || !window.lottie || typeof window.lottie.loadAnimation !== 'function') return;
    try {
      var reduced = prefersReduced();
      var anim = window.lottie.loadAnimation({
        container: box,
        renderer: 'svg',
        loop: true,
        autoplay: !reduced,
        path: ANIM_URL,
        rendererSettings: { preserveAspectRatio: 'xMidYMid meet' }
      });
      anim.addEventListener('DOMLoaded', function () {
        if (reduced) { try { anim.goToAndStop(30, true); } catch (e) {} }
      });
      if (extra && extra.onReady) anim.addEventListener('DOMLoaded', extra.onReady);
    } catch (e) {}
  }

  function startLottie() {
    var mounted = false;
    var run = function () {
      if (mounted) return;
      mounted = true;
      if (typeof window.lottie !== 'object' || !window.lottie) {
        els.btn.classList.add('is-fallback');
        return;
      }
      mountLottie('vkbot-launch-lottie');
      mountLottie('vkbot-head-lottie');
      state.lottieReady = true;
    };
    var loadLib = function () {
      if (typeof window.lottie === 'object' && window.lottie) { run(); return; }
      var existing = document.querySelector('script[data-vk-lottie-lib]');
      if (existing) {
        if (existing.dataset.loaded === '1') run();
        else existing.addEventListener('load', run, { once: true });
        return;
      }
      var script = document.createElement('script');
      script.src = LOTTIE_CDN;
      script.async = true;
      script.setAttribute('data-vk-lottie-lib', '1');
      script.addEventListener('load', function () { script.dataset.loaded = '1'; run(); }, { once: true });
      script.addEventListener('error', function () { els.btn.classList.add('is-fallback'); }, { once: true });
      (document.head || document.documentElement).appendChild(script);
    };
    if (window.requestIdleCallback) {
      window.requestIdleCallback(loadLib, { timeout: 1500 });
    } else {
      setTimeout(loadLib, 300);
    }
  }

  function init() {
    if (document.getElementById(PANEL_ID)) return;
    buildUi();
    try { sessionStorage.removeItem(STORE_KEY); } catch (e) {}
    resetChat();
    startLottie();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
