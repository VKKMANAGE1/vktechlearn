"""KDP paper-book tool: check a paperback interior against Amazon KDP's rules
and rebuild it at KDP-safe margins.

Numbers follow KDP's own help pages (checked December 2026):
  * Paperback Submission Guidelines  — page size/bleed, 7 pt minimum text,
    24-page minimum, single pages, bleed = 0.125 in wider / 0.25 in taller.
  * Set Trim Size, Bleed, and Margins — inside (gutter) and outside margins
    by page count, and the standard trim-size list.
"""

KDP_TOOL = {
    "slug": "kdp",
    "name": "KDP Margin Check",
    "icon": "📚",
    "cat": "Edit",
    "desc": "Check a paperback interior against Amazon KDP's rules — trim size, gutter, outside margins, page count and text size — then rebuild it at KDP-safe margins.",
    "meta": "Check a paperback interior against Amazon KDP rules: trim size, gutter, outside margins, page count and text size. Rebuild it at KDP-safe margins free.",
    "steps": [
        "Choose your <strong>interior</strong> PDF — the manuscript pages, not the cover.",
        "Pick the trim size, ink/paper and bleed. Auto-detect matches your page size to the nearest KDP trim.",
        "Press <strong>Check KDP rules</strong> to compare trim, gutter, outside margins, page count and text size with KDP's own numbers.",
        "Press <strong>Build KDP-ready PDF</strong> to get margins that pass, then confirm the file in KDP Print Previewer.",
    ],
    "rules": [
        ("The numbers come from Amazon KDP: outside margins 0.25 in (no bleed) or 0.375 in (with bleed), inside gutter 0.375–0.875 in by page count, 24-page minimum, 7 pt minimum text. KDP can change them, so confirm in Print Previewer before publishing.", False),
        ("Odd pages are treated as right-hand pages, so their gutter is on the left — KDP's left-to-right pagination.", False),
        ("With bleed the page must be 0.125 in wider and 0.25 in taller than the trim size; the extra width goes on the outer edge of each page.", False),
        ("Margins are measured from the visible ink on each page; blank pages are skipped and long books are sampled (~36 pages) to keep the check quick.", False),
        ("Build KDP-ready PDF rebuilds every page at the exact trim size, scales content down (never up) and centres it in the safe area — text and images stay vector.", True),
        ("Links, form fields and annotations are not carried into the rebuilt file. Always open the result in KDP Print Previewer before you publish.", True),
        ("Maximum file size is 50 MB.", False),
    ],
    "related": [("resize", "Resize & Margins"), ("crop", "Crop PDF"), ("info", "PDF Information")],
    "body": """      <style>
        .kdp-preview { white-space: normal; padding: .9rem; text-align: center; }
        .kdp-bar { display: flex; align-items: center; gap: .5rem; flex-wrap: wrap; margin: .9rem 0 .55rem; font-size: .8rem; color: #9fb0c8; }
        .kdp-bar button { background: #131c2f; color: #dbe6f5; border: 1px solid var(--line); border-radius: 8px; padding: .18rem .55rem; cursor: pointer; font: inherit; line-height: 1.4; }
        .kdp-bar button:disabled { opacity: .35; cursor: default; }
        .kdp-bar #kdpSizes { margin-left: auto; color: #7f8ea8; }
        .kdp-stage { position: relative; margin: 0 auto; }
        .kdp-stage canvas { position: absolute; display: block; }
        .kdp-layer { position: absolute; inset: 0; pointer-events: none; }
        .kdp-trim { position: absolute; box-sizing: border-box; border: 1px dashed #00e5ff; }
        .kdp-gutter { position: absolute; box-sizing: border-box; background: rgba(245,158,11,.16); border-right: 1px solid rgba(245,158,11,.45); }
        .kdp-gutter.right { border-right: 0; border-left: 1px solid rgba(245,158,11,.45); }
        .kdp-safe { position: absolute; box-sizing: border-box; border: 1px dashed rgba(34,197,94,.75); }
        .kdp-bleed { position: absolute; box-sizing: border-box; background: repeating-linear-gradient(45deg, rgba(0,229,255,.2) 0 5px, transparent 5px 10px); }
        .kdp-ink { position: absolute; box-sizing: border-box; border: 1px solid rgba(148,163,184,.45); }
        .kdp-ink.bad { border-color: rgba(248,113,113,.8); }
        .kdp-sum { font-size: .8rem; color: #9fb0c8; line-height: 1.7; margin-top: .6rem; }
        .kdp-sum b { color: #dbe6f5; }
        .kdp-report { list-style: none; margin: .9rem 0 0; padding: 0; display: grid; gap: .4rem; font-size: .85rem; }
        .kdp-report li { display: flex; gap: .5rem; align-items: flex-start; padding: .5rem .65rem; border-radius: 8px; background: #0f1726; border: 1px solid var(--line); line-height: 1.55; }
        .kdp-report li .mk { flex: none; }
        .kdp-report b { color: #dbe6f5; }
        .kdp-report li.kdp-ok { border-color: rgba(34,197,94,.32); }
        .kdp-report li.kdp-warn { border-color: rgba(245,158,11,.4); }
        .kdp-report li.kdp-bad { border-color: rgba(244,63,94,.45); }
        .kdp-report li.kdp-info { border-color: rgba(0,229,255,.28); }
      </style>
      <div class="field">
        <label for="file">Choose the interior PDF</label>
        <input type="file" id="file" accept="application/pdf">
        <div class="hint">The manuscript pages only — not the cover. Up to 50 MB.</div>
      </div>
      <div class="row-3">
        <div class="field">
          <label for="trim">Trim size</label>
          <select id="trim">
            <option value="auto">Auto-detect from the PDF</option>
          </select>
        </div>
        <div class="field">
          <label for="ink">Ink &amp; paper</label>
          <select id="ink">
            <option value="white">Black ink · white paper</option>
            <option value="cream">Black ink · cream paper</option>
            <option value="groundwood">Black ink · groundwood paper</option>
            <option value="standard">Standard colour</option>
            <option value="premium">Premium colour</option>
          </select>
        </div>
        <div class="field">
          <label for="bleed">Bleed</label>
          <select id="bleed">
            <option value="no">No bleed</option>
            <option value="yes">Bleed (0.125 in)</option>
          </select>
        </div>
      </div>
      <div class="kdp-sum" id="kdpNeed">Choose a PDF to see its KDP requirements.</div>
      <div class="actions">
        <button class="btn" id="run" type="button">Check KDP rules</button>
        <button class="btn secondary" id="fix" type="button">Build KDP-ready PDF</button>
        <button class="btn secondary" id="reset" type="button">Reset</button>
      </div>
      <div class="kdp-bar">
        <button type="button" id="kdpPrev" disabled aria-label="Previous page">◀</button>
        <span id="kdpPage">Page —</span>
        <button type="button" id="kdpNext" disabled aria-label="Next page">▶</button>
        <span id="kdpSizes"></span>
      </div>
      <div class="preview kdp-preview" id="preview">No file selected yet.</div>
      <div class="kdp-sum" id="kdpDims">The amber strip is the gutter, the green dashed box is the KDP safe area, the grey box is where your ink actually is.</div>
      <ul class="kdp-report" id="kdpReport"></ul>
""",
    "script": """const fileInput = document.getElementById('file');
const trimSel = document.getElementById('trim');
const inkSel = document.getElementById('ink');
const bleedSel = document.getElementById('bleed');
const runBtn = document.getElementById('run');
const fixBtn = document.getElementById('fix');
const resetBtn = document.getElementById('reset');
const previewEl = document.getElementById('preview');
const dimsEl = document.getElementById('kdpDims');
const needEl = document.getElementById('kdpNeed');
const reportEl = document.getElementById('kdpReport');
const prevBtn = document.getElementById('kdpPrev');
const nextBtn = document.getElementById('kdpNext');
const pageLabel = document.getElementById('kdpPage');
const sizesEl = document.getElementById('kdpSizes');

const PT = 72;
const MAX_SCAN = 36;

/* KDP standard paperback trim sizes, with the page-count range per ink/paper.
   Source: KDP Paperback Submission Guidelines / Set Trim Size, Bleed, and Margins. */
function lim(a, b, c, d, e) {
  return { white: [24, a], cream: [24, b], groundwood: [24, c], standard: [72, d], premium: [24, e] };
}
const TRIMS = [
  { label: '5 × 8 in', w: 5, h: 8, lim: lim(828, 776, 812, 600, 828) },
  { label: '5.06 × 7.81 in', w: 5.06, h: 7.81, lim: lim(828, 776, 812, 600, 828) },
  { label: '5.25 × 8 in', w: 5.25, h: 8, lim: lim(828, 776, 812, 600, 828) },
  { label: '5.5 × 8.5 in', w: 5.5, h: 8.5, lim: lim(828, 776, 812, 600, 828) },
  { label: '6 × 9 in', w: 6, h: 9, lim: lim(828, 776, 812, 600, 828) },
  { label: '6.14 × 9.21 in', w: 6.14, h: 9.21, lim: lim(828, 776, 812, 600, 828) },
  { label: '6.69 × 9.61 in', w: 6.69, h: 9.61, lim: lim(828, 776, 812, 600, 828) },
  { label: '7 × 10 in', w: 7, h: 10, lim: lim(828, 776, 812, 600, 828) },
  { label: '7.44 × 9.69 in', w: 7.44, h: 9.69, lim: lim(828, 776, 812, 600, 828) },
  { label: '7.5 × 9.25 in', w: 7.5, h: 9.25, lim: lim(828, 776, 812, 600, 828) },
  { label: '8 × 10 in', w: 8, h: 10, lim: lim(828, 776, 812, 600, 828) },
  { label: '8.25 × 6 in (landscape)', w: 8.25, h: 6, lim: lim(800, 750, 784, 600, 800) },
  { label: '8.25 × 8.25 in (square)', w: 8.25, h: 8.25, lim: lim(800, 750, 784, 600, 800) },
  { label: '8.5 × 8.5 in (square)', w: 8.5, h: 8.5, lim: lim(590, 550, 578, 600, 590) },
  { label: '8.5 × 11 in (US Letter)', w: 8.5, h: 11, lim: lim(590, 550, 578, 600, 590) },
  { label: '8.27 × 11.69 in (A4)', w: 8.27, h: 11.69, lim: lim(780, 730, 764, 600, 780) }
];

/* KDP minimum inside (gutter) margin by page count. */
const GUTTER = [[24, 150, 0.375], [151, 300, 0.5], [301, 500, 0.625], [501, 700, 0.75], [701, 828, 0.875]];

let pdfDoc = null;
let pageCount = 0;
let pageSizes = [];
let pageNo = 1;
let token = 0;
let sizesKey = '';
let userTouchedBleed = false;
const measured = new Map();

TRIMS.forEach((t, i) => {
  const o = document.createElement('option');
  o.value = String(i);
  o.textContent = t.label + ' · ' + Math.round(t.w * 25.4) + ' × ' + Math.round(t.h * 25.4) + ' mm';
  trimSel.appendChild(o);
});

const inches = (pt) => pt / PT;
const fmtIn = (v) => v.toFixed(2) + ' in';
const fmtMm = (v) => (v * 25.4).toFixed(1) + ' mm';

function gutterFor(pages) {
  for (const row of GUTTER) {
    if (pages >= row[0] && pages <= row[1]) return row[2];
  }
  return pages > 828 ? 0.875 : 0.375;
}

function requirements(pages, trim, bleed) {
  return {
    gutter: gutterFor(pages),
    outer: bleed ? 0.375 : 0.25,
    pageW: (trim.w + (bleed ? 0.125 : 0)) * PT,
    pageH: (trim.h + (bleed ? 0.25 : 0)) * PT,
    trimW: trim.w * PT,
    trimH: trim.h * PT
  };
}

function dominantSize() {
  if (!pageSizes.length) return null;
  const counts = new Map();
  pageSizes.forEach((s) => {
    const key = Math.round(s.w) + 'x' + Math.round(s.h);
    const hit = counts.get(key);
    if (hit) hit.n++;
    else counts.set(key, { n: 1, s: s });
  });
  let best = null;
  counts.forEach((v) => { if (!best || v.n > best.n) best = v; });
  return best.s;
}

function detectTrim(w, h) {
  let best = null;
  TRIMS.forEach((t, i) => {
    [[false, 0, 0], [true, 0.125, 0.25]].forEach((v) => {
      const d = Math.max(Math.abs(w - (t.w + v[1]) * PT), Math.abs(h - (t.h + v[2]) * PT));
      if (!best || d < best.d) best = { i: i, bleed: v[0], d: d };
    });
  });
  return best;
}

function currentTrim() {
  if (!pageSizes.length) return null;
  if (trimSel.value !== 'auto') return { trim: TRIMS[parseInt(trimSel.value, 10)], auto: null };
  const size = dominantSize();
  const d = detectTrim(size.w, size.h);
  return { trim: TRIMS[d.i], auto: d };
}

function inkLimits(trim) {
  return trim.lim[inkSel.value] || trim.lim.white;
}

function samplePages(n, cap) {
  if (n <= cap) return Array.from({ length: n }, (_, i) => i + 1);
  const set = new Set();
  for (let k = 0; k < cap; k++) set.add(Math.round((k * (n - 1)) / (cap - 1)) + 1);
  [1, 2, 3, n - 1, n].forEach((v) => { if (v >= 1 && v <= n) set.add(v); });
  return Array.from(set).sort((a, b) => a - b);
}

/* Ink bounding box of one page, in points measured from the top-left of the
   page as it is displayed (so a rotated page still reports visual margins). */
async function measure(num) {
  if (measured.has(num)) return measured.get(num);
  const page = await pdfDoc.getPage(num);
  const base = page.getViewport({ scale: 1 });
  const scale = Math.max(0.4, Math.min(1.4, 900 / Math.max(base.width, base.height)));
  const vp = page.getViewport({ scale: scale });
  const canvas = document.createElement('canvas');
  canvas.width = Math.ceil(vp.width);
  canvas.height = Math.ceil(vp.height);
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  await page.render({ canvasContext: ctx, viewport: vp }).promise;
  const data = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
  const w = canvas.width;
  const h = canvas.height;
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) {
    const row = y * w * 4;
    for (let x = 0; x < w; x++) {
      const p = row + x * 4;
      if (data[p] < 246 || data[p + 1] < 246 || data[p + 2] < 246) {
        if (x < x0) x0 = x;
        if (x > x1) x1 = x;
        if (y < y0) y0 = y;
        if (y > y1) y1 = y;
      }
    }
  }
  const res = { vw: base.width, vh: base.height, scale: scale, rot: ((page.rotate % 360) + 360) % 360 };
  if (x1 < 0) {
    res.blank = true;
  } else {
    res.bx = x0 / scale;
    res.bt = y0 / scale;
    res.bw = (x1 - x0 + 1) / scale;
    res.bh = (y1 - y0 + 1) / scale;
  }
  measured.set(num, res);
  return res;
}

function marginsOf(m) {
  return {
    left: inches(m.bx),
    right: inches(m.vw - (m.bx + m.bw)),
    top: inches(m.bt),
    bottom: inches(m.vh - (m.bt + m.bh))
  };
}

function updateNeed() {
  const ct = currentTrim();
  if (!ct) {
    needEl.textContent = 'Choose a PDF to see its KDP requirements.';
    return;
  }
  const bleed = bleedSel.value === 'yes';
  const req = requirements(pageCount, ct.trim, bleed);
  const limits = inkLimits(ct.trim);
  needEl.innerHTML = 'KDP for this book: trim <b>' + ct.trim.label + '</b> · inside gutter <b>' + fmtIn(req.gutter) +
    '</b> (' + fmtMm(req.gutter) + ') · outside, top and bottom <b>' + fmtIn(req.outer) + '</b> · page count <b>' +
    limits[0] + '–' + limits[1] + '</b> · page size <b>' + fmtIn(req.pageW / PT) + ' × ' + fmtIn(req.pageH / PT) + '</b>' +
    (bleed ? ' with bleed' : '') + '.';
}

function setReport(items) {
  reportEl.innerHTML = items.map((it) => {
    const mark = it.state === 'ok' ? '✅' : it.state === 'warn' ? '⚠️' : it.state === 'bad' ? '❌' : 'ℹ️';
    return '<li class="kdp-' + it.state + '"><span class="mk">' + mark + '</span><span>' + it.text + '</span></li>';
  }).join('');
}

async function drawPreview() {
  if (!pdfDoc || !pageSizes.length) return;
  const my = ++token;
  const ct = currentTrim();
  const bleed = bleedSel.value === 'yes';
  const req = requirements(pageCount, ct.trim, bleed);
  pageLabel.textContent = 'Page ' + pageNo + ' of ' + pageCount;
  prevBtn.disabled = pageNo <= 1;
  nextBtn.disabled = pageNo >= pageCount;
  const size = pageSizes[pageNo - 1];
  const boxW = Math.max(200, Math.min(340, (previewEl.clientWidth || 360) - 26));
  const scale = Math.min(boxW / size.w, 300 / size.h, 1.2);
  let canvas;
  try {
    canvas = await renderPageCanvas(pdfDoc, pageNo, scale);
  } catch (err) {
    if (my === token) previewEl.innerHTML = '<span style="color:#fecdd3">Preview failed: ' + friendlyError(err) + '</span>';
    return;
  }
  if (my !== token) return;
  previewEl.innerHTML = '';
  const stage = document.createElement('div');
  stage.className = 'kdp-stage';
  stage.style.width = (size.w * scale) + 'px';
  stage.style.height = (size.h * scale) + 'px';
  canvas.style.position = 'absolute';
  canvas.style.left = '0';
  canvas.style.top = '0';
  canvas.style.width = (size.w * scale) + 'px';
  canvas.style.height = (size.h * scale) + 'px';
  stage.appendChild(canvas);

  const layer = document.createElement('div');
  layer.className = 'kdp-layer';
  stage.appendChild(layer);

  const recto = pageNo % 2 === 1;
  const bleedPt = bleed ? 9 : 0;
  const trimLeft = bleed ? (recto ? 0 : 9) : 0;
  const trimRight = bleed ? (recto ? 9 : 0) : 0;
  const trimW = size.w - trimLeft - trimRight;
  const trimH = size.h - bleedPt * 2;
  const gutterPt = req.gutter * PT;
  const outerPt = req.outer * PT;
  const safeLeft = trimLeft + (recto ? gutterPt : outerPt);
  const safeW = trimW - gutterPt - outerPt;

  const put = (cls, x, y, w, h) => {
    const d = document.createElement('div');
    d.className = cls;
    d.style.left = (x * scale) + 'px';
    d.style.top = (y * scale) + 'px';
    d.style.width = (Math.max(0, w) * scale) + 'px';
    d.style.height = (Math.max(0, h) * scale) + 'px';
    layer.appendChild(d);
    return d;
  };

  if (bleed) {
    put('kdp-bleed', 0, 0, size.w, 9);
    put('kdp-bleed', 0, size.h - 9, size.w, 9);
    if (recto) put('kdp-bleed', size.w - 9, 0, 9, size.h);
    else put('kdp-bleed', 0, 0, 9, size.h);
  }
  put('kdp-trim', trimLeft, bleedPt, trimW, trimH);
  const g = put('kdp-gutter' + (recto ? '' : ' right'), recto ? trimLeft : trimLeft + trimW - gutterPt, bleedPt, gutterPt, trimH);
  g.title = 'Gutter ' + fmtIn(req.gutter);
  put('kdp-safe', safeLeft, bleedPt + outerPt, safeW, trimH - outerPt * 2);

  previewEl.appendChild(stage);

  let m = null;
  try {
    m = await measure(pageNo);
  } catch (err) {
    m = null;
  }
  if (my !== token) return;
  let inkLine = '';
  if (m && !m.blank) {
    put('kdp-ink', m.bx, m.bt, m.bw, m.bh);
    const mg = marginsOf(m);
    const inside = recto ? mg.left : mg.right;
    const outside = recto ? mg.right : mg.left;
    const bad = inside < req.gutter - 0.005 || outside < req.outer - 0.005 ||
      mg.top < req.outer - 0.005 || mg.bottom < req.outer - 0.005;
    if (bad) layer.lastChild.classList.add('bad');
    inkLine = ' · ink margins L ' + mg.left.toFixed(2) + ' / R ' + mg.right.toFixed(2) + ' / T ' +
      mg.top.toFixed(2) + ' / B ' + mg.bottom.toFixed(2) + ' in';
  } else if (m && m.blank) {
    inkLine = ' · this page is blank';
  }

  dimsEl.innerHTML = 'Page ' + pageNo + ': <b>' + fmtIn(inches(size.w)) + ' × ' + fmtIn(inches(size.h)) + '</b> (' +
    fmtMm(inches(size.w)) + ' × ' + fmtMm(inches(size.h)) + ')' + inkLine +
    '<br>Gutter on the ' + (recto ? 'left' : 'right') + ' of this ' + (recto ? 'right-hand' : 'left-hand') +
    ' page — ' + fmtIn(req.gutter) + ' required.';
}

async function loadFile() {
  clearStatus();
  document.getElementById('output').innerHTML = '';
  reportEl.innerHTML = '';
  pdfDoc = null;
  pageCount = 0;
  pageSizes = [];
  pageNo = 1;
  measured.clear();
  sizesEl.textContent = '';
  const file = fileInput.files[0];
  if (!file) {
    previewEl.textContent = 'No file selected yet.';
    pageLabel.textContent = 'Page —';
    needEl.textContent = 'Choose a PDF to see its KDP requirements.';
    return;
  }
  previewEl.textContent = 'Loading preview…';
  try {
    pdfDoc = await openPdfJs(file);
    pageCount = pdfDoc.numPages;
    for (let i = 1; i <= pageCount; i++) {
      const p = await pdfDoc.getPage(i);
      const vp = p.getViewport({ scale: 1 });
      pageSizes.push({ w: vp.width, h: vp.height });
    }
    sizesKey = pageSizes.map((p) => Math.round(p.w) + 'x' + Math.round(p.h)).join(',');
    const uniq = new Set(sizesKey.split(','));
    sizesEl.textContent = uniq.size > 1 ? uniq.size + ' different page sizes' : 'All pages same size';
    const d = detectTrim(dominantSize().w, dominantSize().h);
    if (!userTouchedBleed) bleedSel.value = d.bleed ? 'yes' : 'no';
    updateNeed();
    await drawPreview();
  } catch (err) {
    previewEl.innerHTML = '<span style="color:#fecdd3">Preview failed: ' + friendlyError(err) + '</span>';
  }
}

function requireFile() {
  if (!pdfDoc || !fileInput.files[0]) {
    setStatus('err', 'Please choose a PDF file first.');
    return false;
  }
  return true;
}

async function runCheck() {
  if (!requireFile()) return;
  const ct = currentTrim();
  const bleed = bleedSel.value === 'yes';
  const req = requirements(pageCount, ct.trim, bleed);
  const limits = inkLimits(ct.trim);
  const items = [];
  const dm = dominantSize();
  const odd = pageCount % 2 === 1;
  reportEl.innerHTML = '';
  setBusy(runBtn, true, 'Check KDP rules', 'Checking…');
  setStatus('info', 'Measuring pages against KDP margins…');
  try {
    const scans = samplePages(pageCount, MAX_SCAN);
    let done = 0;
    const bad = { gutter: [], outer: [], top: [], bottom: [] };
    const worst = { gutter: null, outer: null, top: null, bottom: null };
    let blanks = 0;
    for (const num of scans) {
      done++;
      if (done % 4 === 0) setStatus('info', 'Measuring page ' + num + ' of ' + pageCount + '…');
      const m = await measure(num);
      if (m.blank) { blanks++; continue; }
      const recto = num % 2 === 1;
      const mg = marginsOf(m);
      const inside = recto ? mg.left : mg.right;
      const outside = recto ? mg.right : mg.left;
      const rows = [
        ['gutter', inside, req.gutter],
        ['outer', outside, req.outer],
        ['top', mg.top, req.outer],
        ['bottom', mg.bottom, req.outer]
      ];
      rows.forEach((r) => {
        const key = r[0];
        if (worst[key] === null || r[1] < worst[key].v) worst[key] = { v: r[1], page: num };
        if (r[1] < r[2] - 0.005) bad[key].push(num);
      });
    }

    /* 1 — page size / trim */
    const near = detectTrim(dm.w, dm.h);
    const offBy = near.d / PT;
    if (offBy <= 0.02) {
      items.push({ state: 'ok', text: 'Page size <b>' + fmtIn(dm.w / PT) + ' × ' + fmtIn(dm.h / PT) + '</b> matches KDP trim size <b>' + TRIMS[near.i].label + '</b>' + (near.bleed ? ' with bleed' : '') + '.' });
    } else {
      items.push({ state: 'warn', text: 'Page size is <b>' + fmtIn(dm.w / PT) + ' × ' + fmtIn(dm.h / PT) + '</b>, which is not an exact KDP trim. Nearest is <b>' + TRIMS[near.i].label + '</b>, off by ' + offBy.toFixed(2) + ' in. Use Build KDP-ready PDF to rebuild it at the trim above.' });
    }
    if (ct.auto && Math.abs(ct.trim.w * PT - dm.w) > 2 && !bleed) {
      items.push({ state: 'warn', text: 'The trim used for these limits is <b>' + ct.trim.label + '</b>. Pick the size you actually chose in KDP if it differs.' });
    }

    /* 2 — page count */
    if (pageCount < 24) {
      items.push({ state: 'bad', text: "Page count <b>" + pageCount + "</b> is under the 24-page minimum for a paperback." });
    } else if (pageCount > limits[1]) {
      items.push({ state: 'bad', text: "Page count <b>" + pageCount + "</b> is over the <b>" + limits[1] + "-page</b> maximum for this trim and ink." });
    } else {
      items.push({ state: 'ok', text: "Page count <b>" + pageCount + "</b> is inside the KDP range for this trim and ink (" + limits[0] + "–" + limits[1] + ")." });
    }
    if (odd) {
      items.push({ state: 'info', text: 'The count is odd (<b>' + pageCount + '</b>). KDP rounds up to an even number, so it will add one blank page at the end — your gutter stays at <b>' + fmtIn(req.gutter) + '</b>.' });
    }

    /* 3 — margins */
    const mode = 'KDP needs <b>' + fmtIn(req.gutter) + '</b> inside for ' + pageCount + ' pages.';
    if (bad.gutter.length) {
      items.push({ state: 'bad', text: 'Inside (gutter) margin is too small on <b>' + bad.gutter.length + ' of ' + (scans.length - blanks) + '</b> measured pages — smallest <b>' + fmtIn(worst.gutter.v) + '</b> on page ' + worst.gutter.page + ' (needs <b>' + fmtIn(req.gutter) + '</b>). ' + mode });
    } else if (worst.gutter) {
      items.push({ state: 'ok', text: 'Inside (gutter) margin is at least <b>' + fmtIn(worst.gutter.v) + '</b> (page ' + worst.gutter.page + '); KDP needs ' + fmtIn(req.gutter) + ' for ' + pageCount + ' pages.' });
    }
    if (bad.outer.length) {
      items.push({ state: 'bad', text: 'Outside margin is too small on <b>' + bad.outer.length + ' page(s)</b> — smallest <b>' + fmtIn(worst.outer.v) + '</b> on page ' + worst.outer.page + ' (needs <b>' + fmtIn(req.outer) + '</b>' + (bleed ? ' with bleed' : ' without bleed') + ').' });
    } else if (worst.outer) {
      items.push({ state: 'ok', text: 'Outside margin is at least <b>' + fmtIn(worst.outer.v) + '</b>; KDP needs ' + fmtIn(req.outer) + '.' });
    }
    const tbBad = bad.top.length + bad.bottom.length;
    if (tbBad) {
      items.push({ state: 'bad', text: 'Top/bottom margin is too small on <b>' + tbBad + '</b> page side(s) — smallest top <b>' + (worst.top ? fmtIn(worst.top.v) : '—') + '</b>, bottom <b>' + (worst.bottom ? fmtIn(worst.bottom.v) : '—') + '</b> (needs <b>' + fmtIn(req.outer) + '</b>).' });
    } else if (worst.top) {
      items.push({ state: 'ok', text: 'Top and bottom margins are at least <b>' + fmtIn(Math.min(worst.top.v, worst.bottom.v)) + '</b>; KDP needs ' + fmtIn(req.outer) + '.' });
    }

    /* 4 — bleed / page box */
    if (bleed) {
      const wantW = (ct.trim.w + 0.125) * PT;
      const wantH = (ct.trim.h + 0.25) * PT;
      if (Math.abs(dm.w - wantW) <= 2 && Math.abs(dm.h - wantH) <= 2) {
        items.push({ state: 'ok', text: 'Bleed page size is correct: <b>' + fmtIn(wantW / PT) + ' × ' + fmtIn(wantH / PT) + '</b> (trim plus 0.125 in on the outer edge and 0.125 in top and bottom).' });
      } else {
        items.push({ state: 'bad', text: 'With bleed the page must be <b>' + fmtIn(wantW / PT) + ' × ' + fmtIn(wantH / PT) + '</b>, but this file is <b>' + fmtIn(dm.w / PT) + ' × ' + fmtIn(dm.h / PT) + '</b>. Build KDP-ready PDF sets the right page box.' });
      }
    } else {
      items.push({ state: 'info', text: 'Bleed is off, so every page must be exactly the trim size. If your images run to the page edge, switch Bleed on — KDP cuts 0.125 in off the outside, top and bottom.' });
    }

    /* 5 — text size */
    let minSize = null;
    let minPage = 0;
    for (const num of scans.slice(0, 14)) {
      const page = await pdfDoc.getPage(num);
      const tc = await page.getTextContent();
      for (const it of tc.items) {
        if (!it.str || !it.str.trim()) continue;
        const size = Math.hypot(it.transform[2], it.transform[3]);
        if (!size) continue;
        if (minSize === null || size < minSize) { minSize = size; minPage = num; }
      }
    }
    if (minSize === null) {
      items.push({ state: 'info', text: 'No text layer was found on the pages checked, so text size could not be measured (scanned pages are fine as long as the print is legible).' });
    } else if (minSize < 7) {
      items.push({ state: 'bad', text: 'Smallest text is <b>' + minSize.toFixed(1) + ' pt</b> on page ' + minPage + ' — KDP requires at least 7 pt.' });
    } else {
      items.push({ state: 'ok', text: "Smallest text is <b>" + minSize.toFixed(1) + " pt</b>, above the 7 pt minimum KDP requires." });
    }

    /* 6 — consistency */
    const uniq = new Set(sizesKey.split(','));
    if (uniq.size > 1) {
      items.push({ state: 'bad', text: 'This file has <b>' + uniq.size + ' different page sizes</b>. KDP needs every page at the one trim size.' });
    }
    items.push({ state: 'info', text: 'Checked ' + Math.min(scans.length, MAX_SCAN) + ' of ' + pageCount + ' pages (' + blanks + ' blank). Headers, footers and page numbers count as content, so they set the margin too.' });

    setReport(items);
    const problems = items.filter((i) => i.state === 'bad').length;
    const warns = items.filter((i) => i.state === 'warn').length;
    if (problems) {
      setStatus('err', '❌ ' + problems + ' KDP issue(s) found' + (warns ? ' and ' + warns + ' warning(s)' : '') + '. Build KDP-ready PDF rebuilds the margins at ' + ct.trim.label + '.');
    } else {
      setStatus('ok', '✅ Margins, trim, page count and text size match KDP for a ' + ct.trim.label + ' ' + (bleed ? 'bleed' : 'no-bleed') + ' paperback' + (warns ? ' — check the ' + warns + ' warning(s) below.' : '.'));
    }
  } catch (err) {
    setStatus('err', '❌ ' + friendlyError(err));
  } finally {
    setBusy(runBtn, false, 'Check KDP rules');
  }
}

async function buildKdp() {
  if (!requireFile()) return;
  const ct = currentTrim();
  const bleed = bleedSel.value === 'yes';
  const req = requirements(pageCount, ct.trim, bleed);
  document.getElementById('output').innerHTML = '';
  setBusy(fixBtn, true, 'Build KDP-ready PDF', 'Building…');
  setStatus('info', 'Measuring page 1 of ' + pageCount + '…');
  try {
    await ensureLibs();
    const bytes = await readFileBytes(fileInput.files[0]);
    const src = await PDFLib.PDFDocument.load(bytes);
    const pages = src.getPages();
    const out = await PDFLib.PDFDocument.create();
    const pageW = req.pageW;
    const pageH = req.pageH;
    let minScale = 1;
    let maxScale = 1;
    let blanks = 0;
    for (let i = 0; i < pages.length; i++) {
      const num = i + 1;
      if (num % 5 === 1) setStatus('info', 'Rebuilding page ' + num + ' of ' + pages.length + '…');
      const page = pages[i];
      const rot = ((page.getRotation().angle % 360) + 360) % 360;
      const recto = num % 2 === 1;
      const gutterPt = req.gutter * PT;
      const outerPt = req.outer * PT;
      const xOff = bleed ? (recto ? 0 : 9) : 0;
      const yOff = bleed ? 9 : 0;
      const safeX = xOff + (recto ? gutterPt : outerPt);
      const safeW = req.trimW - gutterPt - outerPt;
      const safeY = yOff + outerPt;
      const safeH = req.trimH - outerPt * 2;

      let m = null;
      try {
        m = await measure(num);
      } catch (err) {
        m = null;
      }
      const vw = m ? m.vw : page.getWidth();
      const vh = m ? m.vh : page.getHeight();
      let s = 1;
      let px = (pageW - vw) / 2;
      let pt = (pageH - vh) / 2;
      if (m && m.blank) {
        blanks++;
      } else if (m) {
        s = Math.min(safeW / m.bw, safeH / m.bh, 1);
        const targetX = safeX + (safeW - m.bw * s) / 2;
        const targetTop = (pageH - (safeY + safeH)) + (safeH - m.bh * s) / 2;
        px = targetX - m.bx * s;
        pt = targetTop - m.bt * s;
        if (s < minScale) minScale = s;
        if (s > maxScale) maxScale = s;
      }
      const embedded = await out.embedPage(page);
      const target = out.addPage([pageW, pageH]);
      const visW = vw * s;
      const visH = vh * s;
      let x = px;
      let y = pageH - pt - visH;
      if (rot === 90) { x = px; y = pageH - pt; }
      else if (rot === 180) { x = px + visW; y = pageH - pt; }
      else if (rot === 270) { x = px + visW; y = pageH - pt - visH; }
      /* A page's /Rotate is clockwise while pdf-lib's rotate is counter-clockwise. */
      target.drawPage(embedded, { x: x, y: y, xScale: s, yScale: s, rotate: PDFLib.degrees((360 - rot) % 360) });
      target.setMediaBox(0, 0, pageW, pageH);
      target.setCropBox(0, 0, pageW, pageH);
    }
    out.setTitle('KDP interior ' + ct.trim.label);
    out.setProducer('VK PDF Toolbox — KDP Margin Check');
    out.setCreator('VK PDF Toolbox');
    out.setAuthor('Vïnâý Kúshwâhå');
    const saved = await out.save();
    addDownload(saved, 'kdp-ready.pdf', 'Download kdp-ready.pdf');
    const scaleNote = minScale < 0.995
      ? ' Content was scaled to ' + (minScale * 100).toFixed(0) + '%–' + (maxScale * 100).toFixed(0) + '% to fit the safe area.'
      : ' Nothing needed scaling — pages only moved inside the safe area.';
    setStatus('ok', '✅ Built ' + pages.length + ' page(s) at ' + fmtIn(ct.trim.w) + ' × ' + fmtIn(ct.trim.h) +
      ' (' + fmtIn(pageW / PT) + ' × ' + fmtIn(pageH / PT) + ' page box, ' + fmtIn(req.gutter) + ' gutter, ' +
      fmtIn(req.outer) + ' outside).' + scaleNote + ' Open it in KDP Print Previewer to confirm.');
  } catch (err) {
    setStatus('err', '❌ ' + friendlyError(err));
  } finally {
    setBusy(fixBtn, false, 'Build KDP-ready PDF');
  }
}

/* Reset: clear the file and every setting, back to a fresh page. */
function resetTool() {
  token++;
  pdfDoc = null;
  pageCount = 0;
  pageSizes = [];
  pageNo = 1;
  sizesKey = '';
  measured.clear();
  fileInput.value = '';
  trimSel.value = 'auto';
  inkSel.value = 'white';
  bleedSel.value = 'no';
  userTouchedBleed = false;
  prevBtn.disabled = true;
  nextBtn.disabled = true;
  pageLabel.textContent = 'Page —';
  sizesEl.textContent = '';
  reportEl.innerHTML = '';
  previewEl.textContent = 'No file selected yet.';
  dimsEl.textContent = 'The amber strip is the gutter, the green dashed box is the KDP safe area, the grey box is where your ink actually is.';
  document.getElementById('output').innerHTML = '';
  updateNeed();
  clearStatus();
  setStatus('ok', '✅ Reset done — choose a PDF to start again.');
}

fileInput.addEventListener('change', loadFile);
runBtn.addEventListener('click', runCheck);
fixBtn.addEventListener('click', buildKdp);
resetBtn.addEventListener('click', resetTool);
trimSel.addEventListener('change', () => { updateNeed(); drawPreview(); });
inkSel.addEventListener('change', () => { updateNeed(); });
bleedSel.addEventListener('change', () => { userTouchedBleed = true; updateNeed(); drawPreview(); });
prevBtn.addEventListener('click', () => { if (pageNo > 1) { pageNo--; drawPreview(); } });
nextBtn.addEventListener('click', () => { if (pageNo < pageCount) { pageNo++; drawPreview(); } });
updateNeed();
""",
}
