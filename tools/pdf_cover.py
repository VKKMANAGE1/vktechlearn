"""KDP paperback cover calculator: spine width, full cover size with bleed,
safe area and the barcode clear area — with a live preview.

Numbers follow Amazon KDP's own help pages (checked December 2026):
  * Paperback Submission Guidelines — cover width = bleed + back cover width +
    spine width + front cover width + bleed; cover height = bleed + trim height
    + bleed; spine = page count x paper thickness; content at least 0.25 in from
    the trim edge; spine text only above 79 pages with 0.0625 in clearance.
  * Barcodes — suggested 2 x 1.2 in clear area, minimum 1.4 x 0.8 in, at least
    0.25 in from the spine and trim.
"""

COVER_TOOL = {
    "slug": "cover",
    "name": "KDP Cover Calculator",
    "icon": "📐",
    "cat": "Edit",
    "desc": "Work out the exact full cover size for an Amazon KDP paperback — spine width from the page count and paper type, bleed, safe area and the barcode clear area — with a live preview.",
    "meta": "Free KDP cover size calculator: spine width from page count and paper type, full cover size with bleed, safe area and barcode area, with a live preview.",
    "steps": [
        "Pick your <strong>trim size</strong> — the same one you chose for the interior.",
        "Enter the <strong>final page count</strong> from your interior, and choose the ink and paper.",
        "Read the full cover size, spine width and barcode area, and check the live preview.",
        "Build the cover at exactly that size with 0.125 in bleed on every side, then confirm it in KDP Print Previewer.",
    ],
    "rules": [
        ("KDP formulas: cover width = 0.125 in + back cover + spine + front cover + 0.125 in, and cover height = 0.125 in + trim height + 0.125 in.", False),
        ("Spine = page count × paper thickness: white 0.002252 in, cream 0.0025 in, groundwood 0.00235 in, standard colour 0.002252 in, premium colour 0.002347 in per page.", False),
        ("Keep text and important artwork at least 0.25 in inside the trim line (0.375 in from the file edge); the outer 0.125 in is bleed and gets cut off.", False),
        ("The barcode clear area is 2 × 1.2 in (minimum 1.4 × 0.8 in), at least 0.25 in from the spine and the trim. Leave it free unless you place your own barcode there.", False),
        ("Spine text is only printed above 79 pages, with at least 0.0625 in between the text and the spine edge.", False),
        ("Use the final page count — an odd count is rounded up by one page, and the spine changes with any page you add.", True),
        ("This calculator only measures; it does not build the cover file. Confirm the size in KDP's cover calculator or Print Previewer before publishing.", True),
    ],
    "related": [("kdp", "KDP Margin Check"), ("resize", "Resize & Margins"), ("crop", "Crop PDF")],
    "body": """      <style>
        .kc-preview { padding: .9rem; white-space: normal; max-height: none; overflow: visible; }
        .kc-stage { position: relative; margin: 0 auto; background: #f8fafc; box-shadow: 0 6px 22px rgba(0,0,0,.35); }
        .kc-l { position: absolute; box-sizing: border-box; }
        .kc-cover { background: #f1f5f9; }
        .kc-bleed { background: repeating-linear-gradient(45deg, rgba(0,229,255,.28) 0 4px, rgba(0,229,255,.07) 4px 8px); }
        .kc-trim { border: 1px dashed #0891b2; }
        .kc-spine { background: rgba(245,158,11,.28); border-left: 1px dashed #b45309; border-right: 1px dashed #b45309; }
        .kc-safe { border: 1px dashed rgba(22,163,74,.85); }
        .kc-bar { border: 1px solid #334155; background: #fff; display: flex; align-items: center; justify-content: center; overflow: hidden; }
        .kc-bar span { font: 600 8px/1.1 system-ui, sans-serif; letter-spacing: .04em; color: #475569; text-align: center; padding: 0 2px; }
        .kc-tag { font: 600 9px/1 system-ui, sans-serif; letter-spacing: .08em; color: #64748b; white-space: nowrap; }
        .kc-figs { display: grid; grid-template-columns: repeat(auto-fit, minmax(155px, 1fr)); gap: .5rem; margin-top: .9rem; }
        .kc-fig { background: #0f1726; border: 1px solid var(--line); border-radius: 9px; padding: .5rem .65rem; }
        .kc-fig span { display: block; font-size: .68rem; letter-spacing: .05em; text-transform: uppercase; color: #8ea0b8; }
        .kc-fig b { display: block; color: #dbe6f5; font-size: .95rem; margin-top: .18rem; line-height: 1.35; }
        .kc-fig small { display: block; color: #9fb0c8; font-size: .74rem; margin-top: .1rem; }
        .kc-note { font-size: .82rem; line-height: 1.65; color: #9fb0c8; margin-top: .9rem; }
        .kc-note b { color: #dbe6f5; }
        .kc-note .bad { color: #fca5a5; }
        .kc-note .ok { color: #86efac; }
      </style>
      <div class="row-3">
        <div class="field">
          <label for="kcTrim">Trim size</label>
          <select id="kcTrim"></select>
        </div>
        <div class="field">
          <label for="kcPages">Page count</label>
          <input type="number" id="kcPages" value="120" min="1" max="2000" step="1">
          <div class="hint">The final count from your interior.</div>
        </div>
        <div class="field">
          <label for="kcPaper">Ink &amp; paper</label>
          <select id="kcPaper"></select>
        </div>
      </div>
      <div class="actions"><button class="btn secondary" id="reset" type="button">Reset</button></div>
      <div class="preview kc-preview" id="preview">Loading the preview…</div>
      <div class="kc-figs" id="kcFigs"></div>
      <div class="kc-note" id="kcNote"></div>
""",
    "script": """const trimSel = document.getElementById('kcTrim');
const pagesInput = document.getElementById('kcPages');
const paperSel = document.getElementById('kcPaper');
const previewEl = document.getElementById('preview');
const figsEl = document.getElementById('kcFigs');
const noteEl = document.getElementById('kcNote');

/* KDP cover numbers, from the Paperback Submission Guidelines and Barcodes pages. */
const BLEED = 0.125;
const SAFE = 0.25;
const BAR_W = 2;
const BAR_H = 1.2;
const BAR_MIN_W = 1.4;
const BAR_MIN_H = 0.8;
const BAR_GAP = 0.25;
const SPINE_TEXT_PAGES = 80;
const SPINE_TEXT_GAP = 0.0625;

const TRIMS = [
  { label: '5 × 8 in', w: 5, h: 8, max: 828 },
  { label: '5.06 × 7.81 in', w: 5.06, h: 7.81, max: 828 },
  { label: '5.25 × 8 in', w: 5.25, h: 8, max: 828 },
  { label: '5.5 × 8.5 in', w: 5.5, h: 8.5, max: 828 },
  { label: '6 × 9 in', w: 6, h: 9, max: 828 },
  { label: '6.14 × 9.21 in', w: 6.14, h: 9.21, max: 828 },
  { label: '6.69 × 9.61 in', w: 6.69, h: 9.61, max: 828 },
  { label: '7 × 10 in', w: 7, h: 10, max: 828 },
  { label: '7.44 × 9.69 in', w: 7.44, h: 9.69, max: 828 },
  { label: '7.5 × 9.25 in', w: 7.5, h: 9.25, max: 828 },
  { label: '8 × 10 in', w: 8, h: 10, max: 828 },
  { label: '8.25 × 6 in (landscape)', w: 8.25, h: 6, max: 800 },
  { label: '8.25 × 8.25 in (square)', w: 8.25, h: 8.25, max: 800 },
  { label: '8.5 × 8.5 in (square)', w: 8.5, h: 8.5, max: 590 },
  { label: '8.5 × 11 in (US Letter)', w: 8.5, h: 11, max: 590 },
  { label: '8.27 × 11.69 in (A4)', w: 8.27, h: 11.69, max: 780 }
];

const PAPERS = [
  { label: 'Black & white · white paper', t: 0.002252 },
  { label: 'Black & white · cream paper', t: 0.0025 },
  { label: 'Black & white · groundwood paper', t: 0.00235 },
  { label: 'Standard colour', t: 0.002252 },
  { label: 'Premium colour', t: 0.002347 }
];

TRIMS.forEach((t, i) => {
  const o = document.createElement('option');
  o.value = String(i);
  o.textContent = t.label + ' · ' + Math.round(t.w * 25.4) + ' × ' + Math.round(t.h * 25.4) + ' mm';
  if (t.label === '6 × 9 in') o.selected = true;
  trimSel.appendChild(o);
});
PAPERS.forEach((p, i) => {
  const o = document.createElement('option');
  o.value = String(i);
  o.textContent = p.label + ' · ' + p.t.toFixed(6) + ' in/page';
  paperSel.appendChild(o);
});

const f2 = (v) => v.toFixed(2);
const f3 = (v) => v.toFixed(3);
const mm = (v) => (v * 25.4).toFixed(1);

function metrics() {
  const trim = TRIMS[parseInt(trimSel.value, 10) || 0];
  let pages = parseInt(pagesInput.value, 10);
  if (!isFinite(pages)) pages = 0;
  pages = Math.max(0, Math.min(2000, pages));
  const paper = PAPERS[parseInt(paperSel.value, 10) || 0];
  const spine = pages * paper.t;
  return {
    trim: trim,
    pages: pages,
    paper: paper,
    spine: spine,
    fullW: BLEED * 2 + trim.w * 2 + spine,
    fullH: BLEED * 2 + trim.h
  };
}

function render() {
  const m = metrics();
  const avail = Math.max(240, Math.min(560, (previewEl.clientWidth || 380) - 30));
  const s = Math.min(avail / m.fullW, 360 / m.fullH);
  previewEl.innerHTML = '';
  const stage = document.createElement('div');
  stage.className = 'kc-stage';
  stage.style.width = (m.fullW * s) + 'px';
  stage.style.height = (m.fullH * s) + 'px';
  previewEl.appendChild(stage);

  const add = (cls, x, y, w, h) => {
    const d = document.createElement('div');
    d.className = 'kc-l ' + cls;
    d.style.left = (x * s) + 'px';
    d.style.top = (y * s) + 'px';
    d.style.width = Math.max(0, w * s) + 'px';
    d.style.height = Math.max(0, h * s) + 'px';
    stage.appendChild(d);
    return d;
  };
  const tag = (x, y, text, extra) => {
    const d = add('kc-tag', x, y, 0, 0);
    d.textContent = text;
    if (extra) d.style.cssText += extra;
    return d;
  };

  add('kc-cover', 0, 0, m.fullW, m.fullH);
  add('kc-bleed', 0, 0, m.fullW, BLEED);
  add('kc-bleed', 0, m.fullH - BLEED, m.fullW, BLEED);
  add('kc-bleed', 0, BLEED, BLEED, m.fullH - BLEED * 2);
  add('kc-bleed', m.fullW - BLEED, BLEED, BLEED, m.fullH - BLEED * 2);
  add('kc-trim', BLEED, BLEED, m.fullW - BLEED * 2, m.fullH - BLEED * 2);

  const spineX = BLEED + m.trim.w;
  add('kc-spine', spineX, BLEED, m.spine, m.trim.h);

  add('kc-safe', BLEED + SAFE, BLEED + SAFE, m.fullW - (BLEED + SAFE) * 2, m.fullH - (BLEED + SAFE) * 2);

  const bcX = BLEED + m.trim.w - BAR_GAP - BAR_W;
  const bcY = BLEED + m.trim.h - BAR_GAP - BAR_H;
  const bar = add('kc-bar', bcX, bcY, BAR_W, BAR_H);
  const barText = document.createElement('span');
  barText.textContent = 'BARCODE ' + BAR_W + ' × ' + BAR_H + ' in';
  if (BAR_W * s < 90) barText.textContent = 'BARCODE';
  bar.appendChild(barText);

  tag(BLEED + 0.1, BLEED + 0.1, 'BACK COVER');
  tag(spineX + m.spine + 0.1, BLEED + 0.1, 'FRONT COVER');

  const figs = [
    ['Full cover file', f2(m.fullW) + ' × ' + f2(m.fullH) + ' in', mm(m.fullW) + ' × ' + mm(m.fullH) + ' mm'],
    ['Spine width', f3(m.spine) + ' in', mm(m.spine) + ' mm · ' + m.pages + ' × ' + m.paper.t.toFixed(6) + ' in'],
    ['Front / back cover', f2(m.trim.w) + ' × ' + f2(m.trim.h) + ' in', mm(m.trim.w) + ' × ' + mm(m.trim.h) + ' mm'],
    ['Bleed', f3(BLEED) + ' in on every side', 'The outer strip is trimmed off'],
    ['Safe area', f2(SAFE) + ' in inside the trim', f2(BLEED + SAFE) + ' in from the file edge'],
    ['Barcode clear area', f2(BAR_W) + ' × ' + f2(BAR_H) + ' in', 'Min ' + f2(BAR_MIN_W) + ' × ' + f2(BAR_MIN_H) + ' in · ' + f2(BAR_GAP) + ' in from spine and trim']
  ];
  figsEl.innerHTML = figs.map((f) => '<div class="kc-fig"><span>' + f[0] + '</span><b>' + f[1] +
    '</b><small>' + f[2] + '</small></div>').join('');

  const notes = [];
  let state = 'ok';
  if (m.pages < 24) {
    state = 'bad';
    notes.push('KDP paperbacks need at least <b>24 pages</b>, so this spine is only a rough figure.');
  } else if (m.pages > m.trim.max) {
    state = 'bad';
    notes.push('This trim tops out at <b>' + m.trim.max + ' pages</b>; above that KDP will not accept the book.');
  }
  if (m.pages < SPINE_TEXT_PAGES) {
    notes.push('Spine text: <b>not printed</b> — KDP only adds spine text above 79 pages (' + m.pages + ' pages here), and many authors leave a short spine blank.');
  } else {
    notes.push('Spine text: <b>allowed</b>, with at least ' + f3(SPINE_TEXT_GAP) + ' in (' + mm(SPINE_TEXT_GAP) + ' mm) between the text and each spine edge. Printed spine text also has to fit the spine width.');
  }
  notes.push('Leave the barcode box free unless you place your own barcode there — KDP adds one for free, and a cover with images or text in that spot is rejected.');
  notes.push('Spine width follows the <b>final</b> page count: an odd count is rounded up by one page, and every added page widens the spine by ' + f3(m.paper.t) + ' in.');

  const head = state === 'ok'
    ? '<span class="ok">Ready:</span> <b>' + (m.pages === 1 ? '1 page' : m.pages + ' pages') + '</b>, ' + m.trim.label + ', ' + m.paper.label.toLowerCase() + '.'
    : '<span class="bad">Check the page count:</span> <b>' + m.pages + '</b> pages for ' + m.trim.label + '.';
  noteEl.innerHTML = head + '<br>' + notes.join('<br>');
}

trimSel.addEventListener('change', render);
paperSel.addEventListener('change', render);
pagesInput.addEventListener('input', render);
pagesInput.addEventListener('change', render);
window.addEventListener('resize', render);
render();
""",
}
