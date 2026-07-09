#!/usr/bin/env python3
"""Parse change-driver MD (3 format variants) -> drivers.json. Hard assertions throughout."""
import json, re, sys

MD = open('change-driver-cards-and-pages__1_.md', encoding='utf-8').read()
LINES = MD.splitlines()

# ---------- normalized index table = source of truth ----------
rows = re.findall(r'^\|\s*(\d+)\s*\|([^|]+)\|\s*`([^`]+)`\s*\|([^|]+)\|([^|]*)\|([^|]+)\|([^|]+)\|\s*$', MD, re.M)
index = {}
for num, name, slug, primary, secondary, definition, gloss in rows:
    name = name.strip()
    if name not in index:
        index[name] = dict(num=int(num), name=name, slug=slug.strip(), primary=primary.strip(),
                           secondary=[s.strip() for s in secondary.split(',') if s.strip()],
                           definition=definition.strip(), gloss=gloss.strip())
assert len(index) == 36, len(index)

# ---------- locate hero anchors: '# Name' followed soon by '**Definition:' ----------
anchors = {}
for i, ln in enumerate(LINES):
    m = re.match(r'^#\s+(?:Change driver:\s*)?(.+?)\s*$', ln)
    if not m: continue
    nm = m.group(1).strip()
    if nm in index and nm not in anchors:
        nxt = '\n'.join(LINES[i+1:i+8])
        if '**Definition:' in nxt:
            anchors[nm] = i
missing = [n for n in index if n not in anchors]
assert not missing, f"hero anchors missing: {missing}"

order = sorted(anchors.items(), key=lambda kv: kv[1])
bounds = {}
for k, (nm, pos) in enumerate(order):
    nxt = order[k+1][1] if k+1 < len(order) else len(LINES)
    prev_end = order[k-1][1] if k else 0
    bounds[nm] = (prev_end, pos, nxt)   # (meta search floor, hero line, entry end)

SECS = ['The shift ahead', 'Why it matters', 'Possible futures this could enable',
        'Where it stands today', 'How to track this change driver', 'Closing CTA']

def strip_md(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'\1', s)
    s = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'\1', s)
    return ' '.join(s.split())

def paras(txt):
    out = []
    for block in re.split(r'\n\s*\n', txt):
        block = ' '.join(l.strip() for l in block.splitlines()
                         if l.strip() and l.strip() != '---')
        if block: out.append(block)
    return out

def is_cta(p):
    low = p.lower()
    return ('&#8599;' in p or '↗' in p or low.startswith('**explore')
            or 'future artifact' in low or 'signals from the edge' in low
            or low.startswith('**read') or low.startswith('**start a conversation'))

drivers = []
for name, meta in sorted(index.items(), key=lambda kv: kv[1]['num']):
    floor, hpos, hend = bounds[name]
    head_txt = '\n'.join(LINES[floor:hpos])     # metadata region
    body_txt = '\n'.join(LINES[hpos:hend])      # hero + sections

    # ---- metadata: name-verified title, description read from the same block ----
    def locate_title(txt):
        pats = [r'^-\s*(?:HTML|Meta) title:\s*`?(.*?)`?\s*$',
                r'\*\*(?:Meta|HTML) title\*\*\s*\n(.+)']
        for pat in pats:
            for m in re.finditer(pat, txt, re.M):
                val = ' '.join(m.group(1).split()).strip('`').strip()
                if name.lower() in val.lower():
                    return val, m.end()
        return None, None
    def desc_after(txt, pos):
        zone = txt[pos:pos + 1200]
        m = (re.search(r'^-\s*Meta description:\s*`?(.*?)`?\s*$', zone, re.M)
             or re.search(r'\*\*Meta description\*\*\s*\n(.+)', zone))
        return ' '.join(m.group(1).split()).strip('`').strip() if m else None
    title = mdesc = ogt = ogd = None
    for zone in (body_txt, head_txt):
        t, pos = locate_title(zone)
        if t:
            d = desc_after(zone, pos)
            if d:
                title, mdesc = t, d
                sub = zone[pos:pos + 1600]
                mo = re.search(r'^-\s*OG title:\s*`?(.*?)`?\s*$', sub, re.M)
                ogt = ' '.join(mo.group(1).split()) if mo else t
                mo = re.search(r'^-\s*OG description:\s*`?(.*?)`?\s*$', sub, re.M)
                ogd = ' '.join(mo.group(1).split()) if mo else d
                break
    assert title and mdesc, f"{name}: metadata missing"
    canonical = f"https://transformation.thinklangrand.com/{meta['slug']}"

    mvar = re.search(r'<a class="dcard (dc--[a-z]+)" href="' + re.escape(meta['slug']),
                     head_txt + body_txt)
    variant = mvar.group(1) if mvar else None   # None -> assign later (needs approval)

    # ---- hero ----
    hero_end = None
    for s in SECS:
        m = re.search(r'^#{2,4}\s+' + re.escape(s) + r'\s*$', body_txt, re.M)
        if s == 'The shift ahead':
            assert m, f"{name}: no shift section"
            hero_end = m.start()
    hero = body_txt[:hero_end]
    dm = re.search(r'\*\*Definition:?\*\*:?\s*(.+?)(?:\n\s*\n|\Z)', hero, re.S)
    assert dm, name
    after = [p for p in paras(hero[dm.end():]) if not re.match(r'^\*\*[A-Z][a-z]+\*\*$', p) and not is_cta(p)]
    assert after, f"{name}: no framing sentence"
    framing = strip_md(after[0])

    def section(sname, nxt_names):
        m = re.search(r'^#{2,4}\s+' + re.escape(sname) + r'\s*$', body_txt, re.M)
        assert m, f"{name}: no section {sname}"
        end = len(body_txt)
        for nn in nxt_names:
            m2 = re.search(r'^#{2,4}\s+' + re.escape(nn) + r'\s*$', body_txt[m.end():], re.M)
            if m2: end = min(end, m.end() + m2.start())
        return body_txt[m.end():end]

    shift = [strip_md(p) for p in paras(section('The shift ahead', SECS[1:])) if not is_cta(p)]
    why   = [strip_md(p) for p in paras(section('Why it matters', SECS[2:])) if not is_cta(p)]
    assert len(shift) >= 2 and len(why) >= 2, f"{name}: shift {len(shift)} why {len(why)}"

    fut_txt = section('Possible futures this could enable', SECS[3:])
    futures = []
    if re.search(r'^#{4,5}\s+0\d', fut_txt, re.M):     # early numbered format
        for fm in re.finditer(r'^#{4,5}\s+0(\d)\s*$\n(.*?)(?=^#{4,5}\s+0\d\s*$|\Z)', fut_txt, re.S | re.M):
            bps = [p for p in paras(fm.group(2))]
            ti = strip_md(bps[0])
            ei = next(i for i, p in enumerate(bps) if p.strip('* ').lower().startswith('early signal'))
            desc = ' '.join(strip_md(p) for p in bps[1:ei])
            sig = strip_md(re.sub(r'\*\*Early signal\*\*\s*', '', ' '.join(bps[ei:])))
            sig = re.sub(r'(?i)^early signal\s*', '', sig).strip()
            futures.append(dict(head=ti, desc=desc, signal=sig))
    else:                                               # late heading-title format
        for fm in re.finditer(r'^#{2,3}\s+(?!\d)(.+?)\s*$\n(.*?)(?=^#{2,3}\s+\S|\Z)', fut_txt, re.S | re.M):
            ti = strip_md(fm.group(1))
            bps = paras(fm.group(2))
            if not bps: continue
            ei = next((i for i, p in enumerate(bps) if p.strip('* ').lower().startswith('early signal')), None)
            assert ei is not None, f"{name}: future '{ti}' no early signal"
            desc = ' '.join(strip_md(p) for p in bps[:ei])
            sig = strip_md(re.sub(r'\*\*Early signal\*\*\s*', '', ' '.join(bps[ei:])))
            sig = re.sub(r'(?i)^early signal\s*', '', sig).strip()
            futures.append(dict(head=ti, desc=desc, signal=sig))
    assert len(futures) == 3, f"{name}: futures {len(futures)} ({[f['head'] for f in futures]})"
    for f in futures:
        assert f['head'] and f['desc'] and f['signal'], f"{name}: incomplete future {f['head']}"

    stands = [strip_md(p) for p in paras(section('Where it stands today', SECS[4:])) if not is_cta(p)]
    track  = [strip_md(p) for p in paras(section('How to track this change driver', SECS[5:])) if not is_cta(p)]
    assert len(stands) >= 2 and len(track) >= 2, f"{name}: stands {len(stands)} track {len(track)}"
    track_q = track[0]
    assert track_q.lower().startswith('watch'), f"{name}: track_q '{track_q[:50]}'"

    fromto_src = next((p for p in shift if 'shift is not' in p.lower()), '')

    drivers.append(dict(**meta, variant=variant, html_title=title, meta_desc=mdesc,
        og_title=ogt, og_desc=ogd, canonical=canonical,
        framing=framing, shift_lead=shift[0], shift_paras=shift[1:],
        why_head=why[0], why_subs=why[1:], futures=futures,
        stands_paras=stands, track_q=track_q, track_paras=track[1:],
        fromto_src=fromto_src, fromto='', stands_q='', motif='',
        image=f"images/{meta['slug'].replace('.html','')}.jpg"))

json.dump(drivers, open('drivers.json', 'w'), indent=1, ensure_ascii=False)
nv = [d['name'] for d in drivers if not d['variant']]
print(f"OK — {len(drivers)} parsed | no color variant yet: {len(nv)}")
print('sanity:', drivers[0]['name'], '|', drivers[0]['variant'], '|', drivers[0]['track_q'][:60])
