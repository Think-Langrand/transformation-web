# CLAUDE.md

Guidance for Claude Code (and developers) working in this repository.

## What this is

The static website for Langrand's Transformation practice
(<https://transformation.thinklangrand.com>). It is **plain hand-authored
HTML/CSS/JS with no build system, no framework, and no `package.json`.** Each page
is a self-contained `.html` file that links two shared assets and carries its own
inline `<style>`/`<script>` for page-specific behavior.

To preview: `python3 -m http.server 8765` from the repo root, then open
`http://localhost:8765/<page>.html`. There is nothing to compile or install.

## Repository layout

**Shared assets (loaded by nearly every page):**
- `tectonic.css` — design tokens + shared chrome (header/nav, mobile menu, buttons,
  scroll "washes", reveals, sliders, the case-study blue takeover, and the
  `@media print` reset).
- `tectonic.js` — shared behaviors: masthead collapse, active-nav highlighting, the
  **mobile hamburger menu**, scroll reveals (`.reveal` / `.cap-visual`), gradient
  washes, the case-study blue takeover, and card sliders.
- `driver.css`, `artifact.css` — extra styles for the driver and artifact page
  families.

Shared assets are referenced with a cache-busting query, e.g.
`tectonic.css?v=5` / `tectonic.js?v=5`. **When you change `tectonic.css` or
`tectonic.js`, bump the `?v=N` number everywhere it's referenced** so browsers pick
up the new version. (A quick `grep -rl 'tectonic.js?v='` finds all pages.)

**Pages (82 total):**
- Top-level nav: `index.html` (home), `what-we-do.html`, `work.html`, `about.html`,
  `whats-emerging.html`, `work-with-us.html`, `contact.html`, plus `advisory.html`,
  `consulting.html`, `speaking.html`, `sessions.html`, `faq.html`, `404.html`.
- **Bio pages:** `tom-rau.html`, `heather-benoit.html`, `adam-cowart.html`,
  `denise-worrell.html`, and others.
- **`driver-*.html` (27):** change-driver detail pages — **generated**, see below.
- **`evidence-*.html` (9):** evidence/signal pages.
- **`artifact-*.html` (9):** future-artifact detail pages (use `artifact.css`).
- **`work-*.html` (10):** case-study pages.

**Content generators (offline, not part of any web build):**
- `drivers.json` — source data for the change-driver pages.
- `build_drivers.py` — renders `driver-*.html` from `drivers.json` using
  `driver-restorative-biophilia.html` as the canonical template, and injects gallery
  cards into `change-drivers.html`. Rendering is **approval-gated** by a `BUILD` list
  in the script. It also injects the sitewide tracking block on every built page.
- `parse_drivers.py` — helper for producing `drivers.json`.

**Meta / infra:** `sitemap.xml`, `robots.txt`, `llms.txt`, `site.webmanifest`,
favicons/icons, `og-default.png`, `images/`, `movies/` (thumbnail loops).

**Reference docs:** `HUBSPOT-FORM-SPEC.md` (contact-form field spec), `README.md`
(non-developer editing guide).

## Key mechanics (the tricky parts)

- **Mobile hamburger menu is owned solely by `tectonic.js`.** Do **not** add an
  inline per-page toggle handler — an inline copy double-fires against the shared
  one (open→close), leaving the menu dead. This bug previously existed on the home
  page and 7 artifact pages and was removed.
- **Blue "takeover on scroll":** a `position:fixed; inset:0` panel whose blue fill
  rises as you scroll, then holds while the next section scrolls up over it.
  - Case-study/artifact/`what-we-do` pages use the **shared** version:
    `#csSpacer` → `#csTakeover` (`.cs-takeover-fill`, `.cs-takeover-content`) →
    `.cs-stack-cover` (all below-content), driven by `tectonic.js`. The reveal speed
    is the `RISE` constant in `tectonic.js` (higher = slower rise).
  - `index.html` uses a **bespoke** version (`.blue-takeover*`, adds `transform` +
    `mask-image`) with its own inline JS.
- **Warp / starfield** on the home page: a `<canvas id="warpCanvas">` in
  `.hero-image-fixed`, animated by an inline IIFE. Scroll drives its speed/streak via
  `window.__warpSetTarget(p)` and `updateWarp()`. It is `pointer-events:none` at low
  z-index (it does **not** intercept clicks).
- **Scroll reveals:** any element with `.reveal` (or `.cap-visual`) fades in when it
  enters the viewport, handled site-wide by `tectonic.js`. Don't re-implement inline.
- **Print / Save-as-PDF:** the fixed takeover would otherwise print blank below it.
  `@media print` blocks neutralize this — a shared one at the end of `tectonic.css`
  (covers all `.cs-takeover` pages) and an inline one in `index.html` (covers the
  bespoke `.blue-takeover` / `.situations-bg`). If you add a **new** takeover page
  that uses different class names, make sure a print rule covers it.
- **`prefers-reduced-motion`:** respected for the warp canvas and (via CSS) for
  reveals/washes. The scroll-linked blue takeover fill is not currently gated.

## Tracking (present on every page — do not remove without asking)

- **GA4** (`G-1GDSYCY0JB`) and **HubSpot** (portal `2187392`) tags.
- **Newfangled Insight Engine** script, injected before `</body>`.
- The **contact form** (`contact.html`) posts to the HubSpot Forms API and emits an
  `hsFormCallback` / `onFormSubmit` event on submit. Field names must match
  `HUBSPOT-FORM-SPEC.md` exactly (e.g. `firstname`, `contact_reason`, `contact_optin`).

## Conventions

- **Match the surrounding code.** Pages share strong patterns — copy the nearest
  existing example (e.g. a bio "Selected thinking" `.think-card`) rather than
  inventing new markup.
- Use HTML entities in copy (`&rsquo;`, `&ldquo;`, `&amp;`, `&#8599;` for the ↗ arrow).
- **Internal links** are relative (`weird-futures-of-care.html`) and omit `target`.
  **External links** use `target="_blank" rel="noopener"`.
- Bio "Selected thinking" sections use `<section class="divide"> … .think-grid >
  .think-row > a.think-card`. The `.think-*` CSS ships on every bio page; some pages
  carry it with no cards yet (leftover scaffolding) — harmless.
- **Do not hand-edit `driver-*.html`** — regenerate from `drivers.json` via
  `build_drivers.py`. Editing the generated HTML directly will be lost on the next
  rebuild.

## Verifying changes

- **Visual:** run the local server and view the affected page(s) in a browser at
  mobile and desktop widths. Check the mobile hamburger if you touched nav/`index.html`.
- **Print:** for takeover pages, `⌘P` → Save as PDF (or headless Chrome
  `--print-to-pdf`) and confirm content below the blue is not blank.
- **JS sanity:** shared JS can be checked with `node --check tectonic.js`.

## Deployment

The publish mechanism from `main` to the live domain is configured **outside this
repository**. There is no deploy config (CI workflow, `vercel.json`, etc.) in the
repo. Treat merging to `main` as "final," and confirm the actual go-live trigger with
whoever manages hosting.

## Git flow

Work on a branch, commit, push, and open a PR against `main` — never commit directly
to `main`. See `README.md` for the full step-by-step (it's written for non-developers
who drive this repo through Claude Code).
