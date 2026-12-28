# AGENTS.md — Wild and Purr website

## What this repo is
A **static Framer export** published with GitHub Pages (`CNAME` -> wildandpurr.com).
There is no build step. The deployed files *are* the source.

## Layout
- `index.html` — server-rendered DOM (the Framer export's SSR output) plus all CSS.
- `assets/animate/*.mjs` — the React hydration bundles. `shared-lib.<hash>.mjs` holds
  the page component tree; `script_main.<hash>.mjs` boots it.
- `assets/meta/meta-*.json` — the Framer search index (referenced from `<meta>` tags).
- `assets/fonts/`, `assets/images/` — hashed assets.

## Critical gotchas
1. **Two copies of every string.** `index.html` and `assets/animate/shared-lib.<hash>.mjs`
   both contain the page copy and image `src` values. If you edit only one, React
   hydration overwrites the DOM shortly after load: the update flashes and then reverts.
   Always keep SSR and bundle byte-identical for the affected region.
2. **React hydration deletes foreign DOM inside the Framer root.** Any element added
   inside `<div data-framer-root>` that React does not know about is removed on hydration.
   Markup added *outside* the root survives. Prefer editing the bundle + SSR together
   over injecting extra markup.
3. **Icons are CSS masks.** Framer renders TikTok/YouTube/Ko-fi glyphs as
   `mask-image: url('data:image/svg+xml,...')`, and the Ko-fi heart historically used
   `<use href="#79158532">` pointing at the `#svg-templates` sprite. A `mask-image`
   whose SVG has no opaque pixels makes the element a solid coloured square; keep the
   data-URI self-contained rather than depending on the sprite.
4. **Renaming a chunk busts the cache.** Framer filenames are content-hashed. When the
   bundle changes, rename it and update every reference in `index.html`
   (script `src`, `modulepreload`, and the meta search-index paths) so browsers do not
   serve the old file.
5. `sw.js` and `service-worker.js` only call `self.registration.unregister()` — they do
   not cache anything.

## Links section
The "Find us elsewhere" block lives in `index.html` and in the bundle under the
`framer-1gey6qo` container, between the intro paragraph and the "Our hashtags" block.
Banner labels are kept verbatim; the only titles inside the block are the two
`GROUPS` headings.

The entries render as pastel tiles, not full-width rows, grouped under two headings
from `GROUPS`: "OUR SOCIAL MEDIA" and "OUR SHOPS" (Ko-fi first). Tiles whose label is
in the `HIDDEN` set are skipped: they stay in `LINKS` for when a live URL exists, but
are not rendered. Remove the label from `HIDDEN` to bring one back; never delete the
entry.
`replace_ssr()` / `replace_bundle()` emit a `<div class="framer-lkgroup">` per
heading, holding a `.framer-lkeyebrow` line and its own `<div class="framer-lkgrid">`
(three columns, dropping to two and then one at 860px / 540px). The wrappers are
emitted in both copies, so they hydrate cleanly, and the replacers cut back over
wrappers a previous run left in place to stay idempotent. Both copies of each
wrapper must keep the same class name.

## Share widget
The "Share this website" control is a floating white round button in the bottom-right
corner, not part of the links block: markup, CSS and behaviour are hand-written in
`index.html` in the `data-share-widget` / `data-share-widget-js` blocks. It sits
outside the Framer React root, so hydration never touches it and the generator does
not manage it.

- The button (`[data-share-toggle]`, 56px white circle, dark icon)
  opens a white sheet: a 3x2 grid of icon+label share links — WhatsApp, Telegram, X,
  Facebook, Pinterest, Email — built from static `href` URLs for
  `https://wildandpurr.com`.
- `Copy link` writes the URL with `navigator.clipboard.writeText` (with a
  `document.execCommand` fallback) and shows a "Link copied!" toast.
- `Copy caption` copies "Wild and Purr — independent books and music" plus the URL,
  for apps with no web share endpoint (TikTok, YouTube, Instagram).
- `More apps` appears only when `navigator.share` exists and opens the native share
  sheet, falling back to copy when the sheet rejects.
- Escape and outside clicks close the sheet and return focus to the button.
- `Share this book` is a `button[data-wp-share-book]` inside the Framer root, so React
  owns that node and a listener bound to it would not survive hydration. The widget
  therefore listens on `document` and reads the URL from the button's dataset,
  sharing the Amazon link or falling back to the clipboard with "Book link copied!".

## Author / collaboration cards
Achim's card also carries his book: under the bio, a 150px `<a>` to the Amazon listing
wrapping an `<img>` whose `src` is `m.media-amazon.com/images/P/<ASIN>.01._SCLZZZZZZZ_.jpg`,
so replacing the cover on the listing updates the site with no rebuild. Keep the cover
stacked below the copy, not beside it: a two-column card squeezes the text to about
90px at phone widths. Last in the card is a `Share this book` button
(`framer-avr-card-share`), emitted in both copies and driven by the delegated handler
described under "Share widget".

The Achim Vincent Rei and Fruit Thursdays cards clone the Sofia Tina Graf card
(`.framer-20rphr`): 16px radius, 24px padding, 8px gap, same type presets, with a
pastel surface per card from `SECTIONS` (`bg`): Achim is pastel blue `#C3CFEA`,
Fruit Thursdays is sage `#DDE9C7`. Their markup, copy and CSS are generated from
`SECTIONS` in `tools/apply_links.py` and inserted directly above the music studio
card (`.framer-67gjt9`) in both `index.html` and the bundle. Re-running the script
replaces them rather than duplicating them. The Fruit Thursdays card is paired with
a sage "TikTok · Fruit Thursdays" tile in the links block.

## Mockups
`tools/build_redesign_mockup.py` generates `mockups/redesign.html`, a proposed
homepage kept deliberately off the live page. It imports `LINKS`, `GROUPS`, `BG`
and `ICON_BODIES` from `tools/apply_links.py` and slices the share widget's three
blocks out of `index.html`, so the mockup shows real labels, colours, icons and the
shipped control rather than copies that drift. Tile labels there drop their
" - coming soon" suffix to demonstrate the group-note treatment.

The mockup splits the site's two tile groups three ways - "Our social media", "Our
partners" (Fruit Thursdays, because that TikTok is the partner's) and "Our shops" - each
with its own note line.

The page carries a variant switch (cream field by default, pink field optional) and an
appendix at `#notes` listing the structural reasoning, the copy the agent authored for
approval, and every open question. It has
no email form on purpose: a single launch did not justify a list, a consent record and
a privacy notice, so the hero offers follow and share instead. Typeface is Fredoka
throughout, loaded from Google Fonts; production would use the self-hosted files.
Regenerate with:

    python3 tools/build_redesign_mockup.py

## Site icons
`favicon.ico` and `assets/images/favicon-wild-and-purr-{64,512,180}.png` are a
cat crop of `assets/images/image-0b62a2e8.png`. They replace the Framer-exported
icons (`image-91827834.png`, `image-94c3d481.png`, `image-d71c258c.png`, deleted).
The floating "Create a free website with Framer" badge markup has been removed
from `index.html`; the small sweeper script after `</body>` stays as a guard in
case the runtime injects it again.

## Regenerating the links block and page text
Do **not** hand-edit the links block or any page copy in `index.html` or the bundle.
Edit `LINKS` (banners), `HASHTAGS` (the hashtags line), `SECTIONS` (the author /
collaboration cards) or `TEXT` (all other page copy) in `tools/apply_links.py` and
run it:

    python3 tools/apply_links.py

It is the single source of truth. It rewrites the SSR markup, the hydration bundle,
the CSS (tile grid, tile colours + icon masks, card surfaces) and the Framer search
index together, then renames the bundle to a fresh content hash and repoints every
reference. It is idempotent — running it twice changes nothing — and it fails loudly
if a re-export moves the anchors it relies on.

The CSS block is replaced from `CSS_START` (the `.framer-lkgroup` rule) to
`CSS_END`. Keep new rules inside that span: anything emitted before `CSS_START`
is not replaced and will duplicate on the next run.

`TEXT` is keyed by the `framer-XXXX` class of the wrapper element that holds each
string. That class is the join key: it appears as `class="framer-XXXX"` in
`index.html` and as ``className:`framer-XXXX` `` in the bundle, so both copies of a
string can be found and rewritten without matching on the text itself.

## Hand-editing a string by hand (no script)
If you must edit without the script, the same string exists in **three** places and
all three must be changed, or the browser shows your new text and then reverts it on
hydration:

1. `index.html` — the SSR markup (what paints first).
2. `assets/animate/shared-lib.<hash>.mjs` — inside ``children:`...` ``, immediately
   before ``className:`framer-XXXX` ``.
3. `assets/meta/meta-*.json` — both files, in the `"/" -> "p"` array (only for
   strings that appear there; headings usually do not).

Then **rename the bundle** to a new content hash and update the three references to
it in `index.html` (`script src`, `modulepreload`, meta paths) — or just use the
script, which does all of this for you.

Rule of thumb: **colours and CSS are safe to hand-edit** (they live only in
`index.html`). **Any visible text is not** — it is duplicated and will revert.

## Verifying a change
Serve the repo (`python3 -m http.server`) and confirm, in a browser, that the DOM does
not change after hydration. A `MutationObserver` on `.framer-1gey6qo` should report
`mutations=0` and identical content before and after `load`.

## Outstanding work and planning notes
See `docs/outstanding-items.md` for deferred items (meta description wording,
analytics, GSC sitemap, fb:app_id) and `docs/responsive-option-b.md` for the
Framer breakpoint plan and the re-apply checklist that any Framer re-export
requires (a re-export overwrites `index.html` and `assets/`).

The mobile viewport fix (option a) is live: `index.html` sets
`width=device-width` and pins it with a `<script data-viewport-fix>` guard,
because the Framer runtime re-applies `width=1200` on hydration.
