#!/usr/bin/env python3
"""Generate mockups/redesign.html - a proposed homepage, kept off the live site.

Reuses the real data so the mockup cannot drift from the site: tile labels,
colours and icons come from tools/apply_links.py, and the floating share control
is sliced straight out of index.html.

    python3 tools/build_redesign_mockup.py
"""

import html as htmllib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

from apply_links import BG, ICON_BODIES, LINKS, mask_uri  # noqa: E402

OUT = ROOT / 'mockups' / 'redesign.html'
INDEX = ROOT / 'index.html'
HERO_ART = '/assets/images/Cobalt-Pink-Turkish-Van-Wild-and-Purr.svg'
COVER_ART = '/assets/images/Cobalt-Pink-Refined-Wild-and-Purr-Cat-Logo-Wordmark.svg'

# The mockup splits the site's two groups three ways: the Fruit Thursdays TikTok
# is the partner's channel, not ours, so it gets its own heading.
GROUPS = [
    ('Our social media', 'social',
     'Our channels are new. Follow along as content starts to appear.'),
    ('Our shops', 'shops',
     'Ko-fi is open now. The shops go live when the first titles do.'),
    ('Our partners', 'collab', ''),
]
GROUP_OVERRIDES = {'Fruit Thursdays on TikTok': 'collab'}

# Tile labels lose their "coming soon" suffix: the status belongs to the group
# note, not to four repeated promises.
LABEL_FIXES = {' – coming soon': '', 'Fruit Thursdays': 'Fruits Thursdays'}


AUTHORS = [
    ('Sofia Tina Graf',
     'Sofia Tina Graf is an activity book author. Her first book, the beginning of a new '
     'collection, is coming soon.'),
    ('Achim Vincent Rei',
     'Achim Vincent Rei creates books exploring history, Christianity, and sports.'),
]

TAGS = ['#WildandPurr', '#SofiaTinaGraf', '#HiddenInTheEverydayBook',
        '#WordSearchBook', '#MirildanMeltemStudio', '#AchimRei',
        '#FromAdventToCandlemas', '#CatholicTraditions', '#ColoringBook',
        '#FruitThursdays']


def group_of(link):
    return GROUP_OVERRIDES.get(link[2], link[5])


def tile(link):
    icon, label, aria, url, theme, _group = link
    for old, new in LABEL_FIXES.items():
        label = label.replace(old, new)
        aria = aria.replace(old, new)
    # The mask URI carries double quotes from the SVG markup, so it has to be
    # escaped before it can live inside a style attribute.
    icon_css = htmllib.escape(mask_uri(ICON_BODIES[icon]), quote=True)
    return (
        '<a class="tile" href="%s" aria-label="%s" style="--tile:%s;--ic:%s">'
        '<span class="tile-ic" aria-hidden="true"></span>'
        '<span class="tile-label">%s</span></a>'
        % (url, htmllib.escape(aria), BG[theme], icon_css, htmllib.escape(label))
    )


def tile_groups():
    out = []
    for title, key, note in GROUPS:
        items = [l for l in LINKS if group_of(l) == key]
        if not items:
            continue
        out.append(
            '<section class="group">'
            '<div class="group-head"><h3>%s</h3>%s</div>'
            '<div class="tiles">%s</div></section>'
            % (title,
               '<p class="group-note">%s</p>' % note if note else '',
               ''.join(tile(l) for l in items))
        )
    return ''.join(out)


def author_cards():
    return ''.join(
        '<div class="author" id="author-%s"><h2>%s</h2><p>%s</p></div>'
        % (htmllib.escape(name.lower().replace(' ', '-')), htmllib.escape(name),
           htmllib.escape(body))
        for name, body in AUTHORS
    )


def tag_chips():
    return ''.join('<span class="tagchip">%s</span>' % t for t in TAGS)


def share_blocks():
    """Slice the live share widget's style, markup and script out of index.html
    so the mockup shows the control exactly as shipped."""
    html = INDEX.read_text(encoding='utf-8')
    start = html.index('<style data-share-widget>')
    style = html[start:html.index('</style>', start) + 8]
    markup_start = html.index('<div class="wp-share"')
    markup = html[markup_start:html.index('<script data-share-widget-js>')]
    js_start = html.index('<script data-share-widget-js>')
    script = html[js_start:html.index('</script>', js_start) + 9]
    return style, markup, script


CSS = '''
:root{
  --ink:#282526;
  --pink:#f9b5c8;      /* the pink inside the artwork */
  --brand-pink:#f7b4cb; /* the site token, kept for accents */
  --cream:#fff9ef;
  --sage:#dde9c7;
  --lilac:#e8def5;
  --butter:#fff0b8;
  --clay:#f0dfcd;
  --rule:rgba(40,37,38,.16);
  --muted:rgba(40,37,38,.74);
  --field:var(--cream);
  --panel:#ffffff;
  --hero-wash:var(--pink);
  --type:"Fredoka","Inter",sans-serif;
}
body[data-variant="a"]{
  --field:var(--pink);
  --panel:var(--cream);
  --hero-wash:var(--pink);
  --muted:rgba(40,37,38,.82);
}
body[data-variant="a"] .hero-art{box-shadow:none}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0;background:var(--field);color:var(--ink);
  font-family:var(--type);font-size:18px;line-height:1.62;font-weight:400;
  -webkit-font-smoothing:antialiased;transition:background-color .3s ease;
}
img{display:block;max-width:100%}
a{color:inherit}
.wrap{width:min(1080px,100% - 48px);margin-inline:auto}

/* mock chrome, not part of the design */
.chrome{
  position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:12px;
  align-items:center;justify-content:space-between;
  padding:10px 24px;background:rgba(40,37,38,.92);color:#fff9ef;
  font-family:var(--type);font-size:14px;
}
.chrome b{font-weight:500}
.chrome a{color:#fff9ef;opacity:.9;text-decoration:none;border-bottom:1px solid rgba(255,249,239,.35)}
.chrome a:hover{opacity:1}
.switch{display:flex;gap:6px;align-items:center}
.switch button{
  font:inherit;color:#fff9ef;background:rgba(255,249,239,.14);
  border:1px solid rgba(255,249,239,.28);border-radius:999px;padding:5px 12px;cursor:pointer;
}
.switch button[aria-pressed="true"]{background:#fff9ef;color:#282526;border-color:#fff9ef}

.eyebrow{
  margin:0 0 12px;font-weight:500;font-size:14px;letter-spacing:.11em;
  text-transform:uppercase;color:var(--muted);
}

/* hero */
.hero{padding:64px 0 0}
.hero-grid{display:grid;grid-template-columns:1.02fr .98fr;gap:52px;align-items:center}
.hero h1{
  margin:0 0 18px;font-weight:700;font-size:clamp(29px,3.6vw,46px);
  line-height:1.1;letter-spacing:-.03em;text-wrap:balance;
}
.lede{margin:0 0 28px;font-size:clamp(18px,1.5vw,20px);line-height:1.55;max-width:36ch}
.btn{
  font:inherit;font-size:15px;font-weight:500;border-radius:999px;padding:15px 24px;
  border:1px solid transparent;cursor:pointer;
  transition:filter .15s ease,transform .15s ease;
}
.btn:hover{transform:translateY(-1px)}
.btn:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
.btn--primary{background:var(--ink);color:#fff}
.btn--primary:hover{background:#000}
.btn--ghost{background:#fff;border-color:transparent;color:var(--ink);
  box-shadow:0 6px 18px rgba(40,37,38,.10);
  display:inline-flex;align-items:center;gap:9px}
.btn--ghost svg{width:17px;height:17px;flex:none}
.hero-actions{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:26px}
a.btn{text-decoration:none}
.micro{margin:14px 0 0;font-size:14px;color:var(--muted);max-width:42ch}
.micro a{color:var(--ink);text-decoration:none;border-bottom:1px solid var(--rule)}
.hero-art{border-radius:26px;overflow:hidden;background:var(--hero-wash);aspect-ratio:4/3;
  box-shadow:0 22px 54px rgba(40,37,38,.16)}
.hero-art img{width:100%;height:100%;object-fit:cover}

section.block{padding:76px 0 0}

/* authors */
.authors{display:grid;grid-template-columns:1fr 1fr;gap:44px 52px;margin-top:26px}
.author{border-top:1px solid var(--rule);padding-top:22px}
.author h2{margin:0 0 14px;font-weight:500;font-size:clamp(23px,2.4vw,30px);letter-spacing:-.02em;line-height:1.15}
.author p{margin:0;max-width:38ch}
.solo{margin-top:26px;border-top:1px solid var(--rule);padding-top:22px;max-width:660px}
.solo h2{margin:0 0 14px;font-weight:500;font-size:clamp(23px,2.4vw,30px);letter-spacing:-.02em;line-height:1.15}
.solo p{margin:0;max-width:44ch}

/* tags */
.tagchips{display:flex;flex-wrap:wrap;gap:10px;margin-top:6px}
.tagchip{
  font-size:15px;font-weight:400;padding:9px 16px;border-radius:999px;
  background:var(--panel);border:1px solid var(--rule);white-space:nowrap;
}

/* links */
.group{margin-top:38px}
.group-head{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:baseline;margin-bottom:14px}
.group h3{margin:0;font-weight:500;font-size:13px;letter-spacing:.12em;text-transform:uppercase}
.group-note{margin:0;font-size:16px;color:var(--muted)}
.tiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.tile{
  display:flex;flex-direction:column;justify-content:space-between;gap:16px;min-height:118px;
  padding:20px;border-radius:18px;background:var(--tile);text-decoration:none;
  transition:transform .15s ease,filter .15s ease;
}
.tile:hover{transform:translateY(-2px);filter:brightness(.98)}
.tile:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
.tile-ic{
  width:25px;height:25px;background-color:var(--ink);
  -webkit-mask:var(--ic) no-repeat center/contain;mask:var(--ic) no-repeat center/contain;
}
.tile-label{font-size:16px;line-height:1.28;letter-spacing:-.01em}

/* colophon */
.colophon{margin-top:88px;padding:44px 0 0;border-top:1px solid var(--rule)}
.signoff{margin:0 0 16px;font-weight:500;font-size:clamp(22px,2.4vw,28px);letter-spacing:-.01em}
.legal{
  margin:34px 0 0;padding:18px 0 52px;border-top:1px solid var(--rule);
  font-size:14px;letter-spacing:.02em;color:var(--muted);
  display:flex;flex-wrap:wrap;gap:10px 20px;justify-content:space-between;align-items:center;
}
.legal button{
  font:inherit;letter-spacing:inherit;color:var(--ink);background:none;border:0;
  border-bottom:1px solid var(--rule);padding:0;cursor:pointer;
}
.legal button:hover{border-color:var(--ink)}

/* appendix */
.appendix{background:var(--panel);padding:60px 0}
.appendix h2{margin:0 0 8px;font-weight:500;font-size:25px;letter-spacing:-.02em}
.appendix h3{margin:34px 0 10px;font-weight:500;font-size:13px;letter-spacing:.11em;text-transform:uppercase}
.appendix p,.appendix li{font-size:16px;line-height:1.62}
.appendix ol,.appendix ul{margin:0;padding-left:22px}
.appendix li{margin-bottom:8px}
.appendix code{font-size:14px;background:rgba(40,37,38,.06);padding:1px 5px;border-radius:4px}
.note-inline{
  font-size:10px;letter-spacing:.1em;text-transform:uppercase;background:var(--butter);
  padding:2px 7px;border-radius:999px;vertical-align:2px;
}

@media (max-width:900px){
  .hero-grid{grid-template-columns:1fr;gap:28px}
  .authors{grid-template-columns:1fr;gap:32px}
  .hero{padding-top:40px}
  .tiles{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media (max-width:620px){
  body{font-size:17px}
  .wrap{width:calc(100% - 32px)}
  section.block{padding-top:52px}
  .tiles{grid-template-columns:minmax(0,1fr)}
  .colophon{margin-top:60px}
  .tagchip{font-size:14px;padding:8px 13px}
}
@media print{.chrome,.wp-share{display:none}}
'''

SHARE_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
              'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
              '<circle cx="18" cy="5" r="2.6"/><circle cx="6" cy="12" r="2.6"/>'
              '<circle cx="18" cy="19" r="2.6"/><path d="M8.4 10.7 15.6 6.3M8.4 13.3 15.6 17.7"/></svg>')

HTML = '''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wild and Purr - proposed homepage (mockup)</title>
<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;700&display=swap" rel="stylesheet">
<style>__CSS__</style>
</head>
<body data-variant="a">
<div class="chrome">
  <span><b>Mockup v3</b> &middot; proposed homepage, not live. Notes at the end.</span>
  <span class="switch" role="group" aria-label="Colour direction">
    <button type="button" data-variant-btn="a" aria-pressed="true">Pink field</button>
    <button type="button" data-variant-btn="b" aria-pressed="false">Cream field</button>
    <a href="#notes">Notes</a>
  </span>
</div>

<main>
  <header class="hero wrap">
    <div class="hero-grid">
      <div>
        <h1>Books, music and collaborations.</h1>
        <p class="lede">Welcome to Wild and Purr &mdash; home to our independent productions.
          Have a look around &mdash; the first things are taking shape, and you are early.</p>
        <div class="hero-actions">
          <a class="btn btn--primary" href="https://www.tiktok.com/@wildandpurr2026"
             target="_blank" rel="noopener noreferrer">Follow us on TikTok</a>
          <button class="btn btn--ghost" type="button" data-open-share>__SHARE_ICON__ Share this website</button>
        </div>
      </div>
      <figure class="hero-art">
        <img src="__HERO_ART__" alt="Wild and Purr cat logo and wordmark">
      </figure>
    </div>
  </header>

  <section class="block wrap" id="authors">
    <p class="eyebrow">Meet our authors</p>
    <div class="authors">__AUTHORS__</div>
  </section>

  <section class="block wrap" id="collaboration">
    <p class="eyebrow">A special collaboration</p>
    <div class="solo">
      <h2>Fruits Thursdays</h2>
      <p>A collaborative series exploring work and personal development &mdash; currently
        in the works.</p>
    </div>
  </section>

  <section class="block wrap" id="music">
    <p class="eyebrow">Our music studio</p>
    <div class="solo">
      <h2>Mirildan Meltem Studio</h2>
      <p>The musical side of our creative world.</p>
    </div>
  </section>

  <section class="block wrap" id="tags">
    <p class="eyebrow">Our hashtags</p>
    <div class="tagchips">__TAGS__</div>
  </section>

  <section class="block wrap" id="more">
    <p class="eyebrow">More from Wild and Purr</p>
    __GROUPS__
  </section>

  <footer class="colophon wrap">
    <p class="signoff">Made for curious hearts.</p>
    <p class="legal">
      <span>&copy; 2026 Wild and Purr</span>
      <span>wildandpurr.com &middot; <button type="button" data-open-share>Share this website</button></span>
    </p>
  </footer>

  <section class="appendix" id="notes">
    <div class="wrap">
      <h2>Notes on this mockup</h2>
      <p>Version 3. Everything here is a proposal, nothing is wired to the live page.</p>

      <h3>What changed in this version</h3>
      <ul>
        <li><b>One typeface.</b> Fredoka throughout. The serif was my idea, and it was what made
          the page busy &mdash; it is gone.</li>
        <li><b>The hero is your copy.</b> &ldquo;Books, music and collaborations&rdquo;, then
          &ldquo;Welcome to Wild and Purr &mdash; home to our independent productions.&rdquo;
          followed by the welcome. The word &ldquo;independent&rdquo; moved from the headline
          into that sentence, where it now describes the productions rather than the shelf.</li>
        <li><b>Each statement has one home.</b> The eyebrow &ldquo;independent books and
          music&rdquo; sat above a headline saying the same thing, and the colophon said it a
          third time. All three are gone. &ldquo;Independent&rdquo; now appears once, in the
          welcome.</li>
        <li><b>The colophon ends on your line.</b> &ldquo;Wild and Purr is an independent
          production house&rdquo; was the last thing on the page and the most redundant: the
          headline already says independent, and the site is called Wild and Purr. Removed, so
          the page closes on &ldquo;Made for curious hearts.&rdquo; and the legal line.</li>
        <li><b>&ldquo;What we are making&rdquo; is gone.</b> Three rows named Books, Music and
          Collaborations, directly under a headline naming the same three things. It returns the
          day there are titles to list, with real names in the rows.</li>
        <li><b>The author bios are yours, word for word.</b> Sofia&rsquo;s is copied from the live
          page; Achim&rsquo;s from your brief. An earlier draft of mine invented
          &ldquo;word searches and hidden pictures, drawn by hand&rdquo;. That was wrong and it is
          gone.</li>
        <li><b>The collaboration has its own section</b> after the authors: &ldquo;A special
          collaboration &mdash; Fruits Thursdays&rdquo;, with your sentence. It sits above the
          hashtags so a reader meets it as a project, not as one more link tile. The name is
          &ldquo;Fruits Thursdays&rdquo;, per your brief; the live page and the tile said
          &ldquo;Fruit&rdquo;, so the tile label is corrected to match. The TikTok handle stays
          <code>@fruitthursdays</code> &mdash; that is the account&rsquo;s address, not its
          name.</li>
        <li><b>The music studio has its own section</b> again, as it does on the live page. The
          live eyebrow says &ldquo;Meet our music studio&rdquo;, which borrows the language of
          the author cards for something nobody meets, so it follows the page&rsquo;s own naming
          instead: &ldquo;Our music studio&rdquo;. One sentence carries it, because the second
          &mdash; &ldquo;just getting started&rdquo; &mdash; said what the page says three times
          already.</li>
        <li><b>&ldquo;Coming soon&rdquo; appears once.</b> It was in three sections &mdash;
          Sofia&rsquo;s sentence, the collaboration, the studio &mdash; all within one screen of
          each other, which turns an announcement into a tic. Two trailing clauses are gone, so
          each section says it its own way: Sofia&rsquo;s &ldquo;coming soon&rdquo; (yours, from
          the live page), the collaboration &ldquo;in the works&rdquo;.</li>
        <li><b>No artwork beside the authors.</b> The panels held the wordmark, which said
          nothing about either writer. The two now sit side by side as text, under one
          &ldquo;Meet our authors&rdquo; line. The singular &ldquo;meet one of our
          authors&rdquo; was true when the live page had a single author and became false the
          moment a second one appeared beside it.</li>
        <li><b>The email form is gone.</b> One campaign did not justify a list, a consent record
          and a privacy notice. The hero offers follow and share instead.</li>
        <li><b>The hashtags keep your heading and nothing else.</b> &ldquo;Our hashtags&rdquo;,
          then the chips at reading size instead of 13px type in the footer. The explanatory line
          above them was mine, and it explained what the chips already say.</li>
        <li><b>Fruits Thursdays sits under &ldquo;Our partners&rdquo;</b>, because that TikTok
          is theirs, not yours.</li>
        <li><b>The shops note is your sentence:</b> &ldquo;The shops go live when the first titles
          do.&rdquo;</li>
        <li><b>The colophon is trimmed.</b> &ldquo;Set in Fredoka&rdquo; and &ldquo;Illustrations
          by Wild and Purr&rdquo; are gone: one is a note to typographers, the other credits the
          site to itself.</li>
        <li><b>Share appears three times</b> &mdash; hero, floating circle, footer &mdash; so it is
          never hidden.</li>
        <li><b>Two pinks, now separated on purpose.</b> Your site token is
          <code>#f7b4cb</code>; the pink inside the artwork is <code>#f9b5c8</code>. The pink
          variant uses the artwork&rsquo;s pink for the page, so the illustration sits on the page
          instead of on a near-miss rectangle.</li>
        <li><b>Pink is the default</b>, since you asked for it; the cream field is still one
          click away at the top. The pink is the artwork&rsquo;s own <code>#f9b5c8</code>, so the
          illustration sits on the page rather than on a panel.</li>
        <li><b>Ko-fi keeps its original tone, <code>#F0DFCD</code>.</b> Two deeper coffee
          tones were tried on the pink field and both lost: <code>#E9C6A4</code> became the
          darkest tile in the grid and read as brown, <code>#F2D6C0</code> separated cleanly but
          went flat. The original reads best against pink, so it stays exactly as the live
          stylesheet has it.</li>
        <li><b>Small text grew, and so did its contrast.</b> The eyebrows were 13px at 70%
          opacity, the footer 12px, the tile labels and group notes 15px. On the pink field that
          faded ink measured about 3.7:1 against the background &mdash; under the 4.5:1 that
          small text needs, which is why it read as barely there. The muted ink is darker on
          pink, and nothing informational is below 14px now.</li>
        <li><b>Two solid buttons, inverted.</b> Follow us on TikTok is black with white type;
          Share this website is white with black type. On the pink field the pair reads as one
          control with a primary and a secondary half, and both stay legible on cream.</li>
      </ul>

      <h3>No email list, and what that costs</h3>
      <p>Dropping the form removes three obligations at once: no provider to pay for, no consent
        record to keep, and no privacy notice to publish. Nothing to maintain between now and
        publication day.</p>
      <p>The cost is that you do not own the audience. On launch you reach whoever happens to see
        the post, in whatever order the platforms decide &mdash; and a launch is exactly when an
        owned channel is worth having. Two ways to soften that without collecting addresses:</p>
      <ul>
        <li><b>Ko-fi.</b> Followers there get notified when you post, and Ko-fi holds the
          relationship and the compliance. No list of your own, no notice of your own.</li>
        <li><b>Pinned post.</b> Keep the release date pinned on TikTok and Instagram. Costs
          nothing and does most of the work a list would do at this scale.</li>
      </ul>
      <p>If a form returns later, it needs the privacy page first &mdash; not after.</p>

      <h3>Copy I wrote, for you to approve or replace</h3>
      <p>The author bios are not mine: Sofia&rsquo;s is copied word for word from the live page,
        Achim&rsquo;s from your brief. Everything below is placeholder wording I invented to make
        the layout readable. Correct any of it, or tell me to cut it.</p>
      <ul>
        <li><b>Social note:</b> &ldquo;Our channels are new. Follow along as content starts to
          appear.&rdquo;</li>
        <li><b>Shops note, first half:</b> &ldquo;Ko-fi is open now.&rdquo;</li>
      </ul>
      <p>Note that &ldquo;coming soon&rdquo; now appears in both author bios, because that is
        what your sentences say. If you want it thinned, the smallest honest edit is to stop the
        sentence earlier &mdash; &ldquo;Her first book begins a new collection.&rdquo; and
        &ldquo;His first titles are in the works.&rdquo; &mdash; but that is your call, not
        mine.</p>

      <h3>Still open</h3>
      <ul>
        <li>Whether the tags should link anywhere, or stay plain chips.</li>
        <li>Whether Ko-fi followers should be the one &ldquo;tell me&rdquo; channel, and where
          that invitation goes.</li>
      </ul>
    </div>
  </section>
</main>

__SHARE_STYLE__
__SHARE_MARKUP__
__SHARE_SCRIPT__
<script>
(function () {
  var buttons = document.querySelectorAll('[data-variant-btn]');
  function set(variant) {
    document.body.dataset.variant = variant;
    buttons.forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.variantBtn === variant));
    });
  }
  buttons.forEach(function (b) {
    b.addEventListener('click', function () { set(b.dataset.variantBtn); });
  });

  document.querySelectorAll('[data-open-share]').forEach(function (b) {
    b.addEventListener('click', function (event) {
      event.stopPropagation();
      var toggle = document.querySelector('[data-share-toggle]');
      if (toggle) toggle.click();
    });
  });
})();
</script>
</body>
</html>
'''


def main():
    share_style, share_markup, share_script = share_blocks()
    html = (HTML
            .replace('__CSS__', CSS)
            .replace('__HERO_ART__', HERO_ART)
            .replace('__COVER_ART__', COVER_ART)
            .replace('__SHARE_ICON__', SHARE_ICON)
            .replace('__AUTHORS__', author_cards())
            .replace('__TAGS__', tag_chips())
            .replace('__GROUPS__', tile_groups())
            .replace('__SHARE_STYLE__', share_style)
            .replace('__SHARE_MARKUP__', share_markup)
            .replace('__SHARE_SCRIPT__', share_script))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding='utf-8')
    print('wrote %s (%d chars)' % (OUT.relative_to(ROOT), len(html)))


if __name__ == '__main__':
    main()
