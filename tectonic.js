window.__tj=1;
/* ============================================================================
   TECTONIC — shared behaviors  ·  Direction O (light)
   ----------------------------------------------------------------------------
   Global behaviors every page needs. Each block guards on its own elements
   ("if it isn't here, do nothing"), so this file is safe to load site-wide.

   Load before </body> on every page:
       <script src="tectonic.js" defer></script>

   The homepage's bespoke choreography (warp field, blue takeover, hero-image
   driver, cap-visual line-draw reveal, situations backdrop observer) is NOT
   here — it stays inline in index.html.
   ========================================================================== */
(function(){
  'use strict';

  /* ── Langrand masthead collapse on scroll ────────────────────────────────
        Every page's header carries a small Langrand masthead strip above the
        main nav. It's visible at the top of the page and hides once the user
        scrolls in, leaving just the working nav. Site-wide, no hero dependency. */
  (function(){
    var header = document.querySelector('.site-header');
    if(!header) return;
    /* Hysteresis: collapse and expand at different thresholds. The masthead
       collapse removes ~150px of header height; browser scroll anchoring then
       shifts scrollY, so a single trigger point oscillates when the user rests
       near it. A deadband wider than the height delta makes the flicker
       impossible, and rAF batches the class flip to the frame. */
    var COLLAPSE_AT = 240;
    var EXPAND_AT   = 40;
    var ticking = false;
    function updateNav(){
      ticking = false;
      var y = window.scrollY || window.pageYOffset;
      if(y > COLLAPSE_AT){ header.classList.add('is-scrolled'); }
      else if(y < EXPAND_AT){ header.classList.remove('is-scrolled'); }
      /* between the two: keep current state — the deadband */
    }
    function requestUpdate(){
      if(!ticking){ ticking = true; window.requestAnimationFrame(updateNav); }
    }
    window.addEventListener('scroll', requestUpdate, { passive:true });
    window.addEventListener('resize', requestUpdate, { passive:true });
    /* initial state: single midpoint check so mid-page loads start collapsed */
    header.classList.toggle('is-scrolled', (window.scrollY || window.pageYOffset) > 140);
  })();

  /* ── Active nav-link highlighting ─────────────────────────────────────
        Header is now a single shared partial, identical on every page, so
        there's no per-page copy to hand-set aria-current on anymore (that's
        exactly what the old per-page headers did, and what broke when they
        all became one template). Match the URL against each link instead. */
  (function(){
    var links = document.querySelectorAll('.nav-links a, .mobile-menu a');
    if(!links.length) return;
    var here = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
    links.forEach(function(a){
      var href = (a.getAttribute('href') || '').replace(/\.html$/, '');
      if(href === here) a.setAttribute('aria-current', 'page');
    });
  })();

  /* ── Mobile hamburger menu ───────────────────────────────────────────── */
  (function(){
    var toggle = document.querySelector('.nav-toggle');
    var menu   = document.getElementById('mobileMenu');
    if(!toggle || !menu) return;
    function close(){
      menu.classList.remove('is-open');
      toggle.setAttribute('aria-expanded', 'false');
      toggle.setAttribute('aria-label', 'Open menu');
    }
    toggle.addEventListener('click', function(){
      var open = menu.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    });
    menu.querySelectorAll('a').forEach(function(a){ a.addEventListener('click', close); });
    window.addEventListener('resize', function(){ if(window.innerWidth > 960) close(); }, { passive:true });
    document.addEventListener('keydown', function(e){ if(e.key === 'Escape') close(); });
  })();

  /* ── Gradient wash on section headings (scroll-driven) ───────────────────
     Any heading carrying .wash sweeps from ink → blue as it enters view.
     The homepage's manifesto/takeover washes are handled separately inline. */
  (function(){
    var washes = document.querySelectorAll('.wash:not(#manifesto)');
    if(!washes.length) return;
    var ticking = false;

    function clamp(v){ return Math.max(0, Math.min(1, v)); }
    function progressForElement(el){
      var rect = el.getBoundingClientRect();
      var vh = window.innerHeight;
      var start = vh * 0.78;
      var end   = vh * 0.28;
      return clamp((start - rect.top) / (start - end));
    }
    function update(){
      var sy = window.scrollY || window.pageYOffset;
      var vh = window.innerHeight;
      washes.forEach(function(el){
        var p = (el.dataset.wash === 'hero')
          ? clamp(sy / (vh * 0.30))      /* hero headline: ink -> blue over first ~30% of scroll */
          : progressForElement(el);      /* others: wash as they rise into view            */
        var pos = (1 - p) * 100;
        el.style.backgroundPosition = pos + '% ' + pos + '%';
      });
      ticking = false;
    }
    function onScroll(){
      if(!ticking){ window.requestAnimationFrame(update); ticking = true; }
    }
    washes.forEach(function(el){ el.style.backgroundPosition = '100% 100%'; });
    window.addEventListener('scroll', onScroll, { passive:true });
    window.addEventListener('resize', onScroll, { passive:true });
    setTimeout(update, 50);
  })();

  /* ── Scroll-reveal — any element with .reveal or .cap-visual fades/slides
        in once when it enters the viewport. .cap-visual is included so
        diagram pages (homepage movements, what-we-do capabilities, etc.)
        don't each need their own inline IO. ──────────────────────────── */
  (function(){
    var els = document.querySelectorAll('.reveal, .cap-visual');
    if(!els.length) return;
    if(!('IntersectionObserver' in window)){
      Array.prototype.forEach.call(els, function(el){ el.classList.add('in'); });
      return;
    }
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(e){
        if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { threshold:0.15, rootMargin:'0px 0px -8% 0px' });
    Array.prototype.forEach.call(els, function(el){ io.observe(el); });
  })();

  /* ── Case-study blue takeover — a fixed fill RISES over the section above,
        holds full, then the next section (.cs-stack-cover, z6) scrolls up over
        it. Drives --cs-fill height + content opacity from #csSpacer's scroll
        position. Guarded on #csTakeover/#csSpacer, so it's inert elsewhere. ── */
  (function(){
    var spacer   = document.getElementById('csSpacer');
    var takeover = document.getElementById('csTakeover');
    if(!spacer || !takeover) return;
    var content = takeover.querySelector('.cs-takeover-content');
    var ticking = false;
    // Scroll fraction over which the blue rises 0→100% (and the question fades
    // in). Larger = a slower, more readable takeover that doesn't cover the
    // text below so fast.
    var RISE = 0.30;
    function clamp(v){ return Math.max(0, Math.min(1, v)); }
    function update(){
      var rect = spacer.getBoundingClientRect();
      var vh = window.innerHeight;
      var h = rect.height;
      if(rect.top > vh || rect.bottom < 0){          // spacer outside the window
        takeover.style.setProperty('--cs-fill', '0%');
        if(content) content.style.opacity = 0;
        takeover.classList.remove('is-revealed');
        ticking = false; return;
      }
      var t = clamp((vh - rect.top) / (vh + h));
      var fillH = (t < RISE) ? (t / RISE) * 100 : 100;   // rise gradually, then hold full
      takeover.style.setProperty('--cs-fill', fillH + '%');
      if(content) content.style.opacity = clamp(t / RISE);
      takeover.classList.toggle('is-revealed', t > 0.04);
      ticking = false;
    }
    function onScroll(){ if(!ticking){ window.requestAnimationFrame(update); ticking = true; } }
    window.addEventListener('scroll', onScroll, { passive:true });
    window.addEventListener('resize', onScroll, { passive:true });
    setTimeout(update, 50);
  })();

  /* ── Horizontal card slider (.fn-* — press / signals / related) ──────── */
  (function(){
    var track = document.getElementById('fnTrack');
    var prev  = document.getElementById('fnPrev');
    var next  = document.getElementById('fnNext');
    var hint  = document.getElementById('fnHint');
    if(!track || !prev || !next) return;

    function step(){
      var firstCard = track.querySelector('.fn-card');
      if(!firstCard) return 300;
      var gap = parseFloat(getComputedStyle(track).columnGap || getComputedStyle(track).gap || 0);
      return firstCard.offsetWidth + gap;
    }
    prev.addEventListener('click', function(){ track.scrollBy({ left:-step(), behavior:'smooth' }); });
    next.addEventListener('click', function(){ track.scrollBy({ left: step(), behavior:'smooth' }); });

    function updateUI(){
      prev.disabled = track.scrollLeft < 4;
      next.disabled = track.scrollLeft >= (track.scrollWidth - track.clientWidth - 4);
      if(hint){
        var total = track.querySelectorAll('.fn-card').length;
        var s = step();
        var pos = s ? Math.round(track.scrollLeft / s) + 1 : 1;
        pos = Math.max(1, Math.min(total, pos));
        hint.textContent = pos + ' / ' + total;
      }
    }
    track.addEventListener('scroll', updateUI, { passive:true });
    window.addEventListener('resize', updateUI);
    updateUI();
  })();

  /* ── Best-effort autoplay for muted inline videos ────────────────────── */
  (function(){
    document.querySelectorAll('video[autoplay], video[data-autoplay]').forEach(function(v){
      var tryPlay = function(){ var p = v.play(); if(p && p.catch) p.catch(function(){}); };
      if(v.readyState >= 2) tryPlay();
      else v.addEventListener('loadeddata', tryPlay, { once:true });
    });
  })();

})();
