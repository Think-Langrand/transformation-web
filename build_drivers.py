#!/usr/bin/env python3
"""Render change-driver pages from drivers.json using restorative-biophilia.html
as the canonical template, and insert gallery cards into change-drivers.html.
Only drivers listed in BUILD are rendered (approval-gated)."""
import json, re, sys, html
from datetime import date

BASE = 'https://transformation.thinklangrand.com/'
TODAY = '2026-07-03'

# ---- Newfangled Insight Engine: sitewide tracking, injected before </body> on every built page.
#      Kept here (not only in the template) so it survives rebuilds regardless of template state.
INSIGHT_MARKER = '<!-- Newfangled Insight Engine — sitewide tracking -->'
INSIGHT_BLOCK = (INSIGHT_MARKER + '\n'
    '<script src="https://insight-engine.newfangled.com/api/v1/'
    '69bd3e8cea5f4bd0a249fae14bba6e20530daa70/include-hs"></script>\n')

_TCAP_OLD = "        var pe=smooth((vh - sTop)/(vh*0.72));"
_TCAP_NEW = _TCAP_OLD + """
        /* cap: the fill may never rise above the spacer\'s top edge, so it cannot cover the text above it */
        var cap=(vh - sTop)/vh; if(cap<0){cap=0;} if(cap>1){cap=1;}
        if(pe>cap){pe=cap;}"""

def with_takeover_cap(page):
    """Noir/blue takeover: cap the fill at the spacer's top edge so it can never
    cover the opening text on short windows. Idempotent."""
    if 'fill may never rise above the spacer' in page:
        return page
    assert page.count(_TCAP_OLD) == 1, 'takeover formula not found (or changed) in source'
    return page.replace(_TCAP_OLD, _TCAP_NEW)

def with_insight(page):
    """Insert the Insight Engine snippet immediately before </body>. Idempotent."""
    if INSIGHT_MARKER in page:
        return page
    assert page.count('</body>') == 1, 'expected exactly one </body> to anchor tracking snippet'
    return page.replace('</body>', INSIGHT_BLOCK + '</body>', 1)

# ---- approval gate: only slugs listed here are rendered; derived copy lives in drivers.json ----
BUILD = ['driver-workforce-capacity-drain.html', 'driver-networked-trust.html',
         'driver-demographic-inversion.html', 'driver-regulatory-whiplash.html',
         'driver-surveillance-creep.html', 'driver-cognitive-offloading.html',
         'driver-data-liquidity-gap.html', 'driver-personal-data-sovereignty.html',
         'driver-climate-fragile-supply-chains.html', 'driver-zero-friction-expectations.html',
         'driver-stress-protective-values.html',
         'driver-personalized-risk-assurance.html', 'driver-purposeful-friction.html', 'driver-continuous-body-signals.html', 'driver-automation-as-capacity.html', 'driver-intelligent-surroundings.html',
         'driver-autonomous-authority.html', 'driver-climate-ready-operations.html', 'driver-care-as-civic-infrastructure.html', 'driver-belonging-as-infrastructure.html', 'driver-magic-and-mysticism.html',
         'driver-probabilistic-prevention.html', 'driver-precision-everything.html', 'driver-disease-pattern-volatility.html', 'driver-longevity-as-intervention.html', 'driver-health-as-optimization.html']

T = open('newchrome/driver-pages/driver-restorative-biophilia.html', encoding='utf-8').read()
T = with_takeover_cap(T)
D = {d['slug']: d for d in json.load(open('drivers.json'))}

# ---- motif library ----
ML = open('motif-library.html', encoding='utf-8').read()
motifs = dict(re.findall(r'<div class="art">(<svg .*?</svg>)</div><figcaption>(CDAC-\d+)</figcaption>',
                         ML, re.S)[::1] and
              [(cap, svg) for svg, cap in re.findall(
                  r'<div class="art">(<svg .*?</svg>)</div><figcaption>(CDAC-\d+)</figcaption>', ML, re.S)])
assert len(motifs) >= 60, f"motif library parsed {len(motifs)}"

def pesc(p):
    return p[6:] if p.startswith('@html ') else esc(p)

def esc(s):
    s = html.escape(s, quote=False)
    s = (s.replace('\u2014', '&mdash;').replace('\u2013', '&ndash;')
          .replace('\u2019', '&rsquo;').replace('\u2018', '&lsquo;')
          .replace('\u201c', '&ldquo;').replace('\u201d', '&rdquo;')
          .replace('\u2026', '&hellip;'))
    # word-internal straight apostrophes -> rsquo (site convention)
    s = re.sub(r"(\w)'(\w)", r'\1&rsquo;\2', s)
    return s

def seg(a, b):
    ia, ib = T.index(a), T.index(b)
    assert ia < ib
    return T[ia:ib]

# fixed chrome segments from the template
PRE_TITLE   = T[:T.index('<title>')]
CHROME      = seg('<link rel="stylesheet" href="driver.css">', '<div class="drv-hero">')
CHROME      = CHROME.replace('aria-label="Transformation, a Langrand practice — home"',
                             'aria-label="Langrand Transformation — home"')
assert 'Anticipated' not in CHROME
CLOSING_ON  = T[T.index('<!-- CLOSING'):]           # closing band + footer + scripts
assert 'Anticipated' not in CLOSING_ON, 'brand residue in template footer/closing'
ORG = {"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": BASE + "#org", "name": "Langrand Transformation",
     "url": BASE,
     "description": "Langrand Transformation uses strategic foresight, systems design and transition design to help leaders navigate complex change and prepare for futures still taking shape.",
     "email": "transformation@thinklangrand.com", "telephone": "+1-713-225-5900",
     "address": {"@type": "PostalAddress", "streetAddress": "600 N Shepherd Dr, Suite 540",
                 "addressLocality": "Houston", "addressRegion": "TX", "postalCode": "77007",
                 "addressCountry": "US"},
     "areaServed": "US", "sameAs": ["https://www.thinklangrand.com/"]},
    {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": "Langrand Transformation",
     "publisher": {"@id": BASE + "#org"}}]}
import json as _json
ORG_LD = '<script type="application/ld+json">\n' + _json.dumps(ORG, ensure_ascii=False) + '\n</script>' 

def head_block(d):
    tt, md_, ogt, ogd = esc(d['html_title']), esc(d['meta_desc']), esc(d['og_title']), esc(d['og_desc'])
    can = d['canonical']
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": can + "#webpage", "url": can,
         "name": d['html_title'], "description": d['meta_desc'],
         "isPartOf": {"@id": BASE + "#website"},
         "datePublished": d.get('updated', TODAY), "dateModified": d.get('updated', TODAY),
         "publisher": {"@id": BASE + "#org"},
         "mainEntity": {"@id": can + "#term"},
         "breadcrumb": {"@id": can + "#crumbs"}},
        {"@type": "DefinedTerm", "@id": can + "#term", "name": d['name'],
         "description": d['definition'], "url": can,
         "inDefinedTermSet": {"@type": "DefinedTermSet",
                              "@id": BASE + "change-drivers.html#library",
                              "name": "Change Driver library",
                              "url": BASE + "change-drivers.html"}},
        {"@type": "BreadcrumbList", "@id": can + "#crumbs", "itemListElement": [
            {"@type": "ListItem", "position": 1, "item": {"@id": BASE, "name": "Home"}},
            {"@type": "ListItem", "position": 2,
             "item": {"@id": BASE + "whats-emerging.html", "name": "What’s emerging"}},
            {"@type": "ListItem", "position": 3,
             "item": {"@id": BASE + "change-drivers.html", "name": "Change drivers"}},
            {"@type": "ListItem", "position": 4, "item": {"@id": can, "name": d['name']}}]}]}
    return f'''<title>{tt}</title>
<meta name="description" content="{md_}">
<link rel="canonical" href="{can}">
<meta name="robots" content="max-image-preview:large">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:ital,wght@0,200;0,300;0,400;0,500;0,600;0,700;1,200;1,300;1,400&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="tectonic.css?v=5">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="icon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="icon-16.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<meta name="theme-color" content="#1834e6">
<meta property="og:title" content="{ogt}">
<meta property="og:description" content="{ogd}">
<meta property="og:type" content="article">
<meta property="og:url" content="{can}">
<meta property="og:site_name" content="Langrand Transformation">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{BASE}og-default.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Langrand Transformation — strategic foresight, systems design and transition design">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{ogt}">
<meta name="twitter:description" content="{ogd}">
<meta name="twitter:image" content="{BASE}og-default.png">
{ORG_LD}
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False)}
</script>
'''

def hero_block(d, motif_svg):
    pills = ''.join(f'<span class="drv-pill">{pesc(p)}</span>'
                    for p in [d['primary']] + d['secondary'][:1])
    return f'''<div class="drv-hero {d['variant']}">
      <div class="hc-left">
        <div class="drv-pills">{pills}</div>
        <h1>{esc(d['name'])}</h1>
        <p class="dek">{esc(d['framing'])}</p>
        <p class="drv-stamp">Change driver &middot; Updated {stamp_month(d)}</p>
      </div>
      <div class="hc-right"><div class="drv-art">{motif_svg}</div></div>
    </div>
  </div>

  '''

def shift_block(d, fromto):
    ps = '\n          '.join(f'<p>{pesc(p)}</p>' for p in d['shift_paras'])
    img_alt = f"Illustration &middot; {esc(d['name'])}"
    return f'''<!-- BAND 1 — the shift ahead -->
  <section class="dsec dsec--shift">
    <div class="wrap r">
      <p class="eyebrow eyebrow--blue">The shift ahead</p>
      <div class="shift-head-grid">
        <h2 class="shift-headline">{fromto}</h2>
        <div class="shift-prose">
          <p class="lead-line">{esc(d['shift_lead'])}</p>
          {ps}
        </div>
      </div>
      <figure class="shift-figure r">
        <img src="{d['image']}" alt="{img_alt}" loading="lazy" decoding="async" onerror="this.closest('.shift-figure').classList.add('missing')">
        <div class="shift-ph"><span>Image &middot; {esc(d['name'].lower())}</span></div>
      </figure>
    </div>
  </section>

  '''

def why_block(d):
    subs = '\n      '.join(f'<p class="why-sub">{pesc(p)}</p>' for p in d['why_subs'])
    return f'''<!-- BAND 2 — why it matters (navy) -->
  <section class="dsec dsec--why">
    <div class="wrap r">
      <p class="why-eyebrow">Why it matters</p>
      <p class="why-head">{esc(d['why_head'])}</p>
      {subs}
    </div>
  </section>

  '''

def futures_block(d):
    items = []
    for i, f in enumerate(d['futures'], 1):
        items.append(f'''        <li class="future">
          <span class="f-num">0{i}</span>
          <h3 class="f-head">{esc(f['head'])}</h3>
          <p class="f-desc">{esc(f['desc'])}</p>
          <div class="f-signal">
            <div class="f-rail"></div>
            <div class="f-sig-body">
              <span class="f-sig-k">Early signal</span>
              <p class="f-sig-text">{f['signal_html'] if f.get('signal_html') else esc(f['signal'])}</p>
            </div>
          </div>
        </li>''')
    return ('''<!-- BAND 3 — possible futures -->
  <section class="dsec dsec--futures">
    <div class="wrap r">
      <h2 class="futures-head">Possible futures this could enable</h2>
      <ol class="futures">
''' + '\n'.join(items) + '''
      </ol>
    </div>
  </section>

    ''')

def bands_block(d, stands_q):
    sp = '\n              '.join(f'<p>{pesc(p)}</p>' for p in d['stands_paras'])
    tp = '\n              '.join(f'<p>{pesc(p)}</p>' for p in d['track_paras'])
    _no = d.get('no_cta')
    _lab = d.get('artifact_cta_label') or 'Explore a future artifact'
    art_btn = '' if _no else f'<a class="band-btn" href="{d["artifact"] or "future-artifacts.html"}">{_lab} <span class="arr">&#8599;</span></a>'
    ev_btn = '' if _no else f'<a class="band-btn" href="{d["evidence"] or "whats-emerging.html"}">Read the signals from the edge <span class="arr">&#8599;</span></a>'
    return f'''<!-- THE READ — two bands -->
    <section class="read-band">
      <div class="wrap">
        <div class="engage-bands">
          <div class="band band--noir">
            <span class="band-kicker">Where it stands today</span>
            <p class="band-q">{stands_q}</p>
            <div class="band-copy">
              {sp}
            </div>
            {art_btn}
          </div>
          <div class="band band--blue">
            <span class="band-kicker">How to track this change driver</span>
            <p class="band-q">{esc(d['track_q'])}</p>
            <div class="band-copy">
              {tp}
            </div>
            {ev_btn}
          </div>
        </div>
      </div>
    </section>


    '''


MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
def stamp_month(d):
    y, m, _ = d.get('updated', TODAY).split('-')
    return f"{MONTHS[int(m)-1]} {y}"

BIO = dict(name='Restorative biophilia', slug='driver-restorative-biophilia.html', num=0,
           gloss='Space becomes a force in how people heal and focus.',
           primary='Environmental', secondary=['Values'], variant='dc--white', motif='CDAC-52')


def gallery_order(entries):
    """entries: list of (slug, variant). Num-order base; swap forward on adjacent ground repeats."""
    e = list(entries)
    i = 1
    while i < len(e):
        if e[i][1] == e[i-1][1]:
            j = next((k for k in range(i+1, len(e)) if e[k][1] != e[i-1][1]
                      and (i+1 >= len(e) or True)), None)
            assert j is not None, 'cannot resolve gallery ground adjacency'
            e[i], e[j] = e[j], e[i]
        else:
            i += 1
    for a, b in zip(e, e[1:]):
        assert a[1] != b[1], 'adjacency unresolved'
    return [s for s, _ in e]

def card_html(d):
    pills = ''.join(f'<span class="dc-pill">{pesc(p)}</span>' for p in [d['primary']] + d['secondary'][:1])
    cats = esc('|'.join([d['primary']] + d['secondary'][:1]))
    return f"""
      <a class="dcard {d['variant']}" href="{d['slug']}" data-motif="{d['motif']}" data-cats="{cats}">
        <div class="dc-top"><div class="dc-pills">{pills}</div><span class="dc-go" aria-hidden="true">&#8599;</span></div>
        <h3 class="dc-name">{esc(d['name'])}</h3>
        <p class="dc-gloss">{esc(d['gloss'])}</p>
        <div class="dc-art">{motifs[d['motif']]}</div>
      </a>"""

def related_for(d, built_slugs):
    cands = [BIO] + [D[s] for s in built_slugs]
    cands = [c for c in cands if c['slug'] != d['slug']]
    mine = set([d['primary']] + d['secondary'])
    cands.sort(key=lambda c: (-len(mine & set([c['primary']] + c['secondary'])), c['num']))
    return cands[:4]

def related_block(d, built_slugs):
    cards = ''.join(card_html(c) for c in related_for(d, built_slugs))
    return f"""<!-- RELATED FORCES -->
    <section class="dsec dsec--related">
      <div class="wrap r">
        <h2 class="related-head">Related forces</h2>
        <div class="dgal-grid">{cards}
        </div>
      </div>
    </section>

    """

built = []
for slug in BUILD:
    d = D[slug]
    assert not d.get('shelved'), slug
    assert d['fromto'] and d['stands_q'] and d['motif'], f"{slug}: unapproved derived copy"
    motif_svg = motifs[d['motif']]
    page = (PRE_TITLE + head_block(d) + CHROME
            + hero_block(d, motif_svg) + shift_block(d, d['fromto'])
            + why_block(d) + futures_block(d) + bands_block(d, d['stands_q'])
            + related_block(d, [s for s in BUILD if s != slug]) + CLOSING_ON)
    open(slug, 'w', encoding='utf-8').write(with_insight(page))
    built.append(slug)
    print('built', slug, len(page), 'bytes')

# ---- gallery: cleanup + card insertion ----
G = open('change-drivers.html', encoding='utf-8').read()
# 1. dek: 'signals' is reserved for the evidence layer
G = G.replace('Domain-neutral signals of structural change', 'Domain-neutral forces of structural change')
# 2. remove the comp note
G = re.sub(r'\n\s*<p class="dgal-note">.*?</p>', '', G, count=1, flags=re.S)
G = re.sub(r'\n\s*\.dgal-note\{[^}]*\}', '', G, count=1, flags=re.S)  # prune dead CSS rule
assert 'dgal-note' not in G
# 3. remove comp placeholder cards (dead href="#")
G, n_removed = re.subn(r'\n\s*<a class="dcard[^>]*href="#".*?</a>', '', G, flags=re.S)
print('placeholder cards removed:', n_removed)
G = G.replace('href="restorative-biophilia.html"', 'href="driver-restorative-biophilia.html"')
# ---- gallery: adopt template chrome + production head ----
_th = T[T.index('<header'):T.index('</header>')+len('</header>')]
_th = _th.replace('aria-label="Transformation, a Langrand practice — home"',
                  'aria-label="Langrand Transformation — home"')
_tf = T[T.index('<footer'):T.index('</footer>')+len('</footer>')]
G = G[:G.index('<header')] + _th + G[G.index('</header>')+len('</header>'):]
G = G[:G.index('<footer')] + _tf + G[G.index('</footer>')+len('</footer>'):]
G = G.replace('href="tectonic.css"', 'href="tectonic.css?v=5"')
# production head: title, description, canonical, OG/Twitter, org + collection JSON-LD
_g_title = 'Change drivers — Langrand'
_g_desc = ("A library of domain-neutral change drivers — the structural forces reshaping how "
           "organizations plan, build and adapt — from Langrand&rsquo;s transformation practice.")
_g_can = BASE + 'change-drivers.html'
_go2 = gallery_order([(BIO['slug'], BIO['variant'])] +
                     [(s, D[s]['variant']) for s in sorted(built, key=lambda x: D[x]['num'])])
_entries = [(s, BIO['name'] if s == BIO['slug'] else D[s]['name']) for s in _go2]
_items = [{"@type":"ListItem","position":i+1,"url":BASE+s,"name":n} for i,(s,n) in enumerate(_entries)]
_coll = {"@context":"https://schema.org","@graph":[
  {"@type":"CollectionPage","@id":_g_can+"#webpage","url":_g_can,"name":_g_title,
   "description":_g_desc.replace('&rsquo;',"\u2019"),"isPartOf":{"@id":BASE+"#website"},
   "publisher":{"@id":BASE+"#org"},"mainEntity":{"@id":_g_can+"#library"}},
  {"@type":"DefinedTermSet","@id":_g_can+"#library","name":"Change Driver library","url":_g_can},
  {"@type":"ItemList","@id":_g_can+"#list","itemListElement":_items},
  {"@type":"BreadcrumbList","@id":_g_can+"#crumbs","itemListElement":[
    {"@type":"ListItem","position":1,"item":{"@id":BASE,"name":"Home"}},
    {"@type":"ListItem","position":2,"item":{"@id":BASE+"whats-emerging.html","name":"What’s emerging"}},
    {"@type":"ListItem","position":3,"item":{"@id":_g_can,"name":"Change drivers"}}]}]}
_brow = ('\n\n<div class="back-row">\n'
         '  <div class="wrap"><a href="whats-emerging.html"><span class="bc-arr">&#8599;</span> What&rsquo;s emerging</a></div>\n'
         '</div>')
_he = G.index('</header>') + len('</header>')
G = G[:_he] + _brow + G[_he:]
_cats = ['Social', 'Technological', 'Economic', 'Environmental', 'Political', 'Values']
_fb = ''.join(f'<button type="button" class="dgal-fbtn" data-cat="{c}">{c}</button>' for c in _cats)
_frow = ('\n      <div class="dgal-filter" role="group" aria-label="Filter change drivers by category">'
         '<button type="button" class="dgal-fbtn is-active" data-cat="all">All</button>' + _fb + '</div>')
_dk = G.index('</p>', G.index('class="dgal-dek"', G.index('</style>'))) + len('</p>')
G = G[:_dk] + _frow + G[_dk:]
_fcss = """
  .dgal-filter{ display:flex; flex-wrap:wrap; gap:.5rem; margin:1.5rem 0 0; }
  .dgal-fbtn{ font-family:'Geist Mono',monospace; font-size:.72rem; letter-spacing:.06em;
    text-transform:uppercase; padding:.42em 1em; border-radius:999px; cursor:pointer;
    background:transparent; color:var(--ink,#1A1820); border:1px solid rgba(26,24,32,.25);
    transition:background .2s,color .2s,border-color .2s; }
  .dgal-fbtn:hover{ border-color:#1834e6; color:#1834e6; }
  .dgal-fbtn.is-active{ background:#1834e6; border-color:#1834e6; color:#fff; }
  .dcard.is-hidden{ display:none; }
"""
G = G.replace('</style>', _fcss + '</style>', 1)
_fjs = ('<script>(function(){var b=document.querySelectorAll(".dgal-fbtn"),'
        'c=document.querySelectorAll(".dcard");b.forEach(function(x){x.addEventListener("click",'
        'function(){b.forEach(function(y){y.classList.remove("is-active")});x.classList.add("is-active");'
        'var k=x.getAttribute("data-cat");c.forEach(function(d){var s=d.getAttribute("data-cats")||"";'
        'd.classList.toggle("is-hidden",k!=="all"&&s.indexOf(k)===-1)})})})})();</script>\n</body>')
G = G.replace('</body>', _fjs, 1)
_bc = G.index('href="driver-restorative-biophilia.html"')
_bce = G.index('</a>', _bc)
_bp = re.findall(r'dc-pill">([^<]+)<', G[_bc:_bce])
G = G[:_bc] + f'data-cats="{"|".join(_bp)}" ' + G[_bc:]
_old_t = re.search(r'<title>.*?</title>', G, re.S).group(0)
G = G.replace(_old_t, f'<title>{_g_title}</title>')
_old_d = re.search(r'<meta name="description" content="[^"]*">', G).group(0)
G = G.replace(_old_d, f'<meta name="description" content="{_g_desc}">'
  + f'\n<link rel="canonical" href="{_g_can}">'
  + f'\n<meta property="og:title" content="{_g_title}">'
  + f'\n<meta property="og:description" content="{_g_desc}">'
  + f'\n<meta property="og:type" content="website">'
  + f'\n<meta property="og:url" content="{_g_can}">'
  + f'\n<meta property="og:site_name" content="Langrand Transformation">'
  + f'\n<meta name="twitter:card" content="summary_large_image">'
  + '\n' + ORG_LD
  + '\n<script type="application/ld+json">\n' + _json.dumps(_coll, ensure_ascii=False) + '\n</script>')

anchor = G.index('href="driver-restorative-biophilia.html"')
card_end = G.index('</a>', anchor) + len('</a>')
_go = gallery_order([(BIO['slug'], BIO['variant'])] +
                    [(s, D[s]['variant']) for s in sorted(built, key=lambda s: D[s]['num'])])
cards = [card_html(D[slug]) for slug in _go if slug != BIO['slug']]
G2 = G[:card_end] + ''.join(cards) + G[card_end:]
assert G2.count('class="dcard') == G.count('class="dcard') + len(built)
open('change-drivers.html', 'w', encoding='utf-8').write(with_insight(G2))
print('gallery: inserted', len(built), 'card(s)')

# ---- biophilia: her new-chrome file is authoritative; refresh only the related band ----
B = open('newchrome/driver-pages/driver-restorative-biophilia.html', encoding='utf-8').read()
B = with_takeover_cap(B)
assert B.count('drv-stamp') == 1, 'biophilia stamp missing in template source'
_i = B.index('<script type="application/ld+json">')
_j = B.index('</script>', _i) + len('</script>')
B = B[:_i] + ORG_LD + B[_j:]
B = (B.replace('— Anticipated', '— Langrand')
      .replace('content="Anticipated"', 'content="Langrand"')
      .replace('aria-label="Transformation, a Langrand practice — home"',
               'aria-label="Langrand Transformation — home"')
      .replace('"name": "Anticipated Change Driver library"', '"name": "Change Driver library"')
      .replace('"name":"Anticipated Change Driver library"', '"name":"Change Driver library"')
      .replace('Anticipated — strategic foresight', 'Langrand&rsquo;s transformation practice — strategic foresight'))
for _bad in ('hello@anticipatededge.com', 'hello@transformation.thinklangrand.com'):
    B = B.replace(_bad, 'transformation@thinklangrand.com')
B = B.replace('foresight from Anticipated.', "foresight from Langrand's transformation practice.")
_first = B.index('<script type="application/ld+json">')
_si = B.index('<script type="application/ld+json">', _first + 1)
_sj = B.index('</script>', _si)
_blob = json.loads(B[_si+len('<script type="application/ld+json">'):_sj])
for _n in _blob.get('@graph', []):
    if _n.get('@type') == 'BreadcrumbList':
        _pg = _n['itemListElement'][-1]['item']
        _n['itemListElement'] = [
            {"@type":"ListItem","position":1,"item":{"@id":BASE,"name":"Home"}},
            {"@type":"ListItem","position":2,"item":{"@id":BASE+"whats-emerging.html","name":"What’s emerging"}},
            {"@type":"ListItem","position":3,"item":{"@id":BASE+"change-drivers.html","name":"Change drivers"}},
            {"@type":"ListItem","position":4,"item":_pg}]
B = B[:_si] + '<script type="application/ld+json">\n' + json.dumps(_blob, ensure_ascii=False) + '\n' + B[_sj:]
assert 'Anticipated' not in B, re.search(r'.{40}Anticipated.{40}', B).group(0)
rs = B.index('<!-- RELATED FORCES -->')
re_end = B.index('</section>', rs) + len('</section>')
while B[re_end:re_end+10].strip() == '' and '\n' in B[re_end:re_end+10]:
    break
B = B[:rs] + related_block(BIO, list(BUILD)).rstrip() + '\n\n    ' + B[re_end:].lstrip()
open('driver-restorative-biophilia.html', 'w', encoding='utf-8').write(with_insight(B))
print('biophilia: new chrome adopted, related band refreshed')
