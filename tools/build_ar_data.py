#!/usr/bin/env python3
"""Build Analysis of Rates (AR) JSON data from the CPWD DSR/AR workbook.

Usage:
    python3 tools/build_ar_data.py [workbook.xlsx] [outdir]

Defaults: workbook = /tmp/ar.xlsx, outdir = estimate/ar
Outputs:
    estimate/ar/index.json      searchable list of all AR items
    estimate/ar/sh-<n>.json     full analysis blocks per sub-head (lazy loaded)
"""
import collections
import json
import math
import os
import re
import sys

try:
    import openpyxl
except ImportError:
    sys.exit("openpyxl required: PYTHONPATH=/tmp/pylib python3 tools/build_ar_data.py ...")

SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ar.xlsx'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..', 'estimate', 'ar')


def s(v):
    return '' if v is None else str(v).strip()


def num(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(',', ''))
    except Exception:
        return None


def r2(x):
    return math.floor(abs(x) * 100 + 0.5) / 100 * (1 if x >= 0 else -1)


def mround(x, m=0.05):
    return math.floor(abs(x) / m + 0.5) * m * (1 if x >= 0 else -1)


CODE_RE = re.compile(r'^\d+(?:\.\d+)*[A-Za-z]?$')

wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)

# ---------- DSR Vol I & II sheet ----------
dsr = {}
ws = wb['DSR Vol 1 and II']
for raw in ws.iter_rows(min_row=2, values_only=True):
    r = (list(raw[:12]) + [None] * 12)[:12]
    vals = [s(r[i]) for i in range(4)]
    ci = None
    code = None
    for i in range(3):
        if CODE_RE.match(vals[i]):
            ci = i
            code = vals[i]
            break
    if not code:
        continue
    desc = ''
    for i in range(ci + 1, 4):
        if vals[i] and not CODE_RE.match(vals[i]):
            desc = vals[i]
            break
    unit = s(r[5])
    rate = num(r[6])
    if unit and rate is not None and code not in dsr:
        dsr[code] = {'d': desc, 'u': unit, 'r': rate, 'dsr16': num(r[8]), 'pct': num(r[9])}


def base_of(l):
    m = re.search(r'on\s*"([^"]+)"', l) or re.search(r'on\s*"?([WXYZ](?:\s*-\s*[A-Z])*)', l)
    if not m:
        return None
    return re.sub(r'\s+', '', m.group(1)).upper()


def classify(steps):
    out = []
    last_val = None
    seq = ['W', 'X', 'Y', 'Z', 'AA', 'AB']
    for st in steps:
        l = st['l']
        v = st['v']
        tag = st['tag']
        low = l.strip().lower()
        if l.strip().upper() == 'TOTAL':
            if not tag:
                used = {o.get('tag') for o in out if o['k'] == 'total'}
                tag = next((x for x in seq if x not in used), '?')
            out.append({'k': 'total', 'tag': tag, 'l': l, 'v': v})
            continue
        if low.startswith('total for '):
            continue
        if low == 'say':
            out.append({'k': 'say', 'l': l, 'v': v})
            continue
        if 'gst' in low and 'factor' in low:
            m = re.search(r'factor\s*([0-9.]+)', l)
            fac = float(m.group(1)) if m else None
            out.append({'k': 'gst', 'l': l, 'v': v, 'fac': fac, 'base': base_of(l)})
            continue
        if low.startswith(('add', 'less', 'deduct')) and '%' in l:
            m = re.search(r'([0-9.]+)\s*%', l)
            pct = float(m.group(1)) if m else None
            out.append({'k': 'pct', 'l': l, 'v': v, 'pct': pct, 'base': base_of(l)})
            continue
        if low.startswith(('cost of', 'cost for', 'cost per', 'cost on', 'cost  per', 'extra cost for', 'rate per', 'cost  ')):
            mnum = re.search(r'cost\s+(?:of|for)\s+([0-9]*\.?[0-9]+)', low)
            numval = float(mnum.group(1)) if mnum else None
            is_per = bool(
                (numval == 1.0)
                or re.search(r'cost (of|for|on)\s+(one|each)\b', low)
                or re.search(r'cost per\b', low)
                or low.startswith('rate per')
                or re.search(r'cost (of|for|on) 1[a-z]', low)
                or ' per ' in low
            )
            if not is_per and low.startswith('extra cost for '):
                is_per = bool(re.search(r'extra cost for (one|1(?![.\d]))', low))
            if is_per:
                div = (last_val / v) if (last_val and v) else 1.0
                out.append({'k': 'per', 'l': l, 'v': v, 'div': div})
                last_val = v
                continue
            out.append({'k': 'cost', 'l': l, 'v': v})
            last_val = v
            continue
        out.append({'k': 'other', 'l': l, 'v': v})
    return out


def compute(bl, overrides=None):
    tot = {}
    running = 0.0
    cost = 0.0
    per = None
    said = None
    tagsum = {}
    for sec in bl['secs']:
        for it in sec['rows']:
            rate = float(it[4]) if overrides is None else overrides.get(it[0], float(it[4]))
            amt = r2(float(it[3]) * rate)
            running += amt
            tg = it[6] if len(it) > 6 else ''
            if tg:
                tagsum[tg] = tagsum.get(tg, 0.0) + amt
    running = r2(running)
    for st in bl['cls']:
        k = st['k']
        if k == 'total':
            tot[st['tag']] = running
            continue
        if k in ('pct', 'gst'):
            b = st.get('base')
            if not b:
                return None
            parts = b.split('-')
            base = tot.get(parts[0], 0)
            for sub in parts[1:]:
                base -= tagsum.get(sub, 0.0)
            ratio = st['pct'] / 100 if k == 'pct' else st['fac']
            if ratio is None:
                ratio = st['v'] / base if base else 0
            amt = r2(base * ratio)
            running = r2(running + amt)
            continue
        if k == 'cost':
            cost = running
            continue
        if k == 'per':
            div = st.get('div') or 1
            base_cost = cost if cost else running
            per = r2(base_cost / div) if div else None
            continue
        if k == 'say':
            if per is None and running:
                per = r2(running)
            if per is not None:
                said = mround(per, 0.05)
            continue
        if k == 'other':
            running = r2(running + st['v'])
            continue
    return {'per': per, 'say': round(said, 2) if said is not None else None}


# ---------- sub-head sheets ----------
shnames = [n for n in wb.sheetnames if re.match(r'^SH \d+\s*$', n)]
blocks = {}
sh_titles = {}


def is_block_code_line(r):
    a, b, c, d, e, f = [s(r[k]) for k in range(6)]
    if a and b and not c and not d and not e and not f and CODE_RE.match(a):
        return ('A', a, b)
    if not a and b and c and not d and not e and not f and CODE_RE.match(b):
        return ('B', b, c)
    return None


def is_header(r):
    a = s(r[0]).lower().strip()
    b = s(r[1]).lower().strip()
    return b == 'description' and (a == '' or a.startswith('code'))


def header_cols(r):
    vals = [s(x).lower() for x in r[:6]]
    uc = vals.index('unit') if 'unit' in vals else 2
    if 'qty' in vals:
        qc = vals.index('qty')
    elif 'quantity' in vals:
        qc = vals.index('quantity')
    else:
        qc = 3 if uc == 2 else 2
    return uc, qc


def parse_body(body_rows, uc=2, qc=3):
    details = ''
    secs = []
    cur = None
    steps = []
    pending = None
    note_row = None
    for r in body_rows:
        a, b = s(r[0]), s(r[1])
        c = s(r[uc])
        tag = s(r[6])
        dv = num(r[qc])
        ev = num(r[4])
        fv = num(r[5])
        low = b.lower().strip()
        if not a and low.startswith(('details of cost', 'detail of cost', 'detail cost', 'detail of material')):
            details = b
            continue
        if not a and dv is None and ev is None and fv is None and note_row is None and b and low not in ('total', 'say') and not low.startswith(('add ', 'less ', 'cost ', 'cost of', 'cost for', 'rate per', 'extra cost')):
            note_row = (b, c)
        if a and b and not c and dv is None and ev is None and fv is None and not low.startswith('cost') and b.strip().upper() not in ('TOTAL', 'SAY'):
            pending = (a, b)
            continue
        if (not a) and b and c and dv is not None and ev is not None and fv is not None:
            if cur is None:
                cur = {'n': '', 'rows': []}
                secs.append(cur)
            code0 = pending[0] if pending else ''
            desc0 = ((pending[1] + ' - ') if pending else '') + b
            cur['rows'].append([code0, desc0, c, dv, ev, fv, tag])
            pending = None
            continue
        if b and not c and dv is None and ev is None and (fv is None or fv == 0):
            bu = b.upper().strip()
            if bu in ('LABOUR', 'MATERIAL', 'MACHINERY', 'MATERIALS', 'LABOUR AND MATERIAL', 'LABOUR & MATERIAL') or bu.startswith(('LABOUR ', 'MATERIAL ', 'MACHINERY ')):
                cur = {'n': b.strip(), 'rows': []}
                secs.append(cur)
                continue
        if a and c and dv is not None and ev is not None and fv is not None:
            if cur is None:
                cur = {'n': '', 'rows': []}
                secs.append(cur)
            cur['rows'].append([a, b or (pending[1] if pending else ''), c, dv, ev, fv, tag])
            pending = None
            continue
        if b and ev is None and not c and dv is None and fv is not None:
            steps.append({'l': b, 'v': fv, 'tag': tag})
            if low == 'say':
                break
            continue
        if a and dv is not None and ev is not None and fv is not None:
            if cur is None:
                cur = {'n': '', 'rows': []}
                secs.append(cur)
            cur['rows'].append([a, b or '', c or '', dv, ev, fv, tag])
            pending = None
            continue
    allitems = [it for sec in secs for it in sec['rows']]
    if not allitems and steps and note_row:
        # Rate-only extra items (for example "20% of the rate of the item").
        # Show the note row as the single editable line so Say stays explainable.
        says = [st['v'] for st in steps if st['l'].strip().lower() == 'say']
        if says:
            base = says[-1]
            desc = note_row[0]
            unit = note_row[1] or ''
            secs = [{'n': '', 'rows': [['', desc, unit, 1, base, base, '']]}]
    return details, secs, steps


for name in shnames:
    shno = str(int(re.search(r'\d+', name).group()))
    ws = wb[name]
    rows = [(list(r[:8]) + [None] * 8)[:8] for r in ws.iter_rows(values_only=True)]
    # sub-head title sits in the first rows of the sheet
    stitle = ''
    for rr in rows[:3]:
        for cell in rr[:2]:
            t = s(cell)
            if t and t.upper() != 'SUB HEAD' and 'SUB HEAD' not in t.upper() and 'CODE' not in t.upper() and not CODE_RE.match(t) and not t.lower().startswith(('loading', 'providing', 'earth work')):
                stitle = t
                break
        if stitle:
            break
    if shno == '1':
        stitle = 'Carriage of Materials'
    elif shno == '2':
        stitle = 'Earth Work'
    if stitle:
        sh_titles[shno] = stitle.title() if stitle.isupper() else stitle

    heads = [i for i, r in enumerate(rows) if is_header(r)]
    # find the code/title/sub-title rows that belong to each header
    infos = []
    for hi, h in enumerate(heads):
        pre = []
        j = h - 1
        scanned = 0
        while j >= 0 and len(pre) < 3 and scanned < 8:
            r = rows[j]
            scanned += 1
            if all(not s(x) for x in r[:6]):
                j -= 1
                continue
            if is_block_code_line(r):
                pre.append(j)
                j -= 1
                continue
            if not s(r[2]) and not s(r[3]) and not s(r[4]) and not s(r[5]) and s(r[1]):
                j -= 1
                continue
            break
        pre = pre[::-1]
        code = ''
        title = ''
        sub = ''
        if pre:
            last = rows[pre[-1]]
            cl = is_block_code_line(last)
            if cl:
                code = cl[1]
                sub = cl[2]
            if len(pre) > 1:
                cl0 = is_block_code_line(rows[pre[0]])
                if cl0 and cl0[1] != code:
                    title = cl0[2]
        infos.append({'h': h, 'pre': pre, 'code': code, 'title': title, 'sub': sub,
                      'start': pre[-1] if pre else h, 'uc': header_cols(rows[h])[0], 'qc': header_cols(rows[h])[1]})
    for hi, info in enumerate(infos):
        h = info['h']
        code = info['code']
        if not code:
            continue
        end = infos[hi + 1]['start'] if hi + 1 < len(infos) else len(rows)
        details, secs, steps = parse_body(rows[h + 1:end], info['uc'], info['qc'])
        if not any(sec['rows'] for sec in secs):
            continue
        if code in blocks:
            continue
        blocks[code] = {
            'sh': shno, 't': info['title'], 'sub': info['sub'], 'u': dsr.get(code, {}).get('u', ''),
            'det': details, 'secs': secs, 'steps': steps, 'dsr': dsr.get(code),
            'orig_say': None,
        }

    # Fallback for blocks that have no table header row at all (for example 4.20.1.1).
    for i, r in enumerate(rows):
        cl = is_block_code_line(r)
        if not cl:
            continue
        code = cl[1]
        if code in blocks or code not in dsr:
            continue
        end = len(rows)
        for j in range(i + 1, len(rows)):
            if is_block_code_line(rows[j]):
                end = j
                break
        body = rows[i + 1:end]
        if not any(('detail' in s(x[1]).lower()) for x in body[:4]):
            continue
        title = ''
        sub = cl[2]
        anc = []
        j = i - 1
        while j >= 0 and len(anc) < 2:
            if all(not s(x) for x in rows[j][:6]):
                j -= 1
                continue
            cl2 = is_block_code_line(rows[j])
            if cl2:
                anc.append(cl2)
                j -= 1
                continue
            break
        if anc:
            title = anc[-1][2]
        hcol = next((k for k, x in enumerate(body[:4]) if is_header(x)), None)
        if hcol is not None:
            uc, qc = header_cols(body[hcol])
            body = body[hcol + 1:]
        else:
            uc, qc = 2, 3
        details, secs, steps = parse_body(body, uc, qc)
        if not any(sec['rows'] for sec in secs):
            continue
        blocks[code] = {
            'sh': shno, 't': title, 'sub': sub, 'u': dsr.get(code, {}).get('u', ''),
            'det': details, 'secs': secs, 'steps': steps, 'dsr': dsr.get(code),
            'orig_say': None,
        }


# Any DSR item whose analysis is absent from the workbook still gets an entry.
for code, d in dsr.items():
    if code in blocks:
        continue
    shno = code.split('.')[0] if '.' in code else '1'
    blocks[code] = {
        'sh': shno, 't': '', 'sub': d.get('d', ''), 'u': d.get('u', ''),
        'det': '', 'secs': [], 'steps': [], 'dsr': d, 'orig_say': None,
    }


def unit_of(bl):
    u = bl['u']
    if u:
        return u
    m = re.search(r'cost\s+(?:of|for)\s+(?:1|one)\s*\.?\s*([A-Za-z]+)', (bl['steps'][-1]['l'] if bl['steps'] else ''), re.I)
    if m:
        return m.group(1).lower()
    m = re.search(r'(?:cost per|rate per)\s+([A-Za-z]+)', ' '.join(st['l'] for st in bl['steps']), re.I)
    if m:
        return m.group(1).lower()
    return ''


# ---------- build output ----------
os.makedirs(OUT, exist_ok=True)
index_items = []
by_sh = collections.defaultdict(dict)
stat = collections.Counter()

for code, bl in blocks.items():
    bl['cls'] = classify(bl['steps'])
    res = compute(bl)
    say_vals = [st['v'] for st in bl['steps'] if st['l'].strip().lower() == 'say']
    orig_say = say_vals[-1] if say_vals else None
    dr = bl['dsr']['r'] if bl['dsr'] else None
    target = orig_say if orig_say is not None else dr
    ok = False
    if res and res['say'] is not None:
        if target is None:
            ok = True
        elif abs(res['say'] - target) <= 0.011:
            ok = True
    rate = dr if dr is not None else (orig_say if orig_say is not None else (res['say'] if res else None))
    unit = unit_of(bl)
    say = orig_say if orig_say is not None else (res['say'] if res else None)
    if ok:
        stat['ok'] += 1
    else:
        stat['special'] += 1

    secs = [[sec['n'], [[it[0], it[1], it[2], it[3], it[4], it[5], it[6] if len(it) > 6 else ''] for it in sec['rows']]] for sec in bl['secs']]
    steps = []
    for st in bl['cls']:
        k = st['k']
        if k == 'total':
            steps.append(['t', st['tag']])
        elif k == 'pct':
            steps.append(['p', st['l'], st.get('base'), st['pct']])
        elif k == 'gst':
            steps.append(['g', st['l'], st.get('base'), st['fac']])
        elif k == 'cost':
            steps.append(['c', st['l']])
        elif k == 'per':
            steps.append(['u', st['l'], st.get('div') or 1])
        elif k == 'say':
            steps.append(['s', st['l']])
        else:
            steps.append(['o', st['l'], st['v']])
    blk = {
        'c': code, 'sh': bl['sh'], 't': bl['t'], 's': bl['sub'], 'u': unit,
        'd': bl['det'], 'r': dr, 'say': say, 'ok': 1 if ok else 0,
        'g': secs, 'st': steps,
    }
    if not ok:
        blk['ov'] = [st['v'] for st in bl['cls']]
    by_sh[bl['sh']][code] = blk
    index_items.append([code, bl['sh'], unit, rate, bl['sub'], bl['t'], 1 if ok else 0])

index_items.sort(key=lambda x: [((0, int(p)) if p.isdigit() else (1, p)) for p in re.split(r'[.\-]', x[0])])
shs = [[k, sh_titles.get(k, '')] for k in sorted(by_sh, key=lambda x: int(x))]
with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
    json.dump({'v': 1, 'shs': shs, 'items': index_items}, f, ensure_ascii=False, separators=(',', ':'))
for shno, bmap in by_sh.items():
    with open(os.path.join(OUT, 'sh-%s.json' % shno), 'w', encoding='utf-8') as f:
        json.dump({'b': bmap}, f, ensure_ascii=False, separators=(',', ':'))

total_bytes = sum(os.path.getsize(os.path.join(OUT, n)) for n in os.listdir(OUT))
print('items', len(index_items), 'subheads', len(by_sh), 'ok', stat['ok'], 'special', stat['special'])
print('index bytes', os.path.getsize(os.path.join(OUT, 'index.json')), 'total bytes', total_bytes)
