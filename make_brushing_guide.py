#!/usr/bin/env python3
"""Builds brushing-guide.html (Wylie's Free Brushing Guide) from contact.html's header/footer.
English-only page. Linked from the Instagram/Facebook "comment BRUSH" auto-DM.
Run from the repo root: python3 make_brushing_guide.py
"""
import re, json

SLUG = 'brushing-guide'
URL = 'https://www.kokonipets.com/' + SLUG
TITLE = "Wylie's Free Brushing Guide | KOKONI Pet Salon, San Gabriel"
DESC = ("Which brush to use, how to line brush, and how to work out mats at home. "
        "Tips from groomer Wylie Shen at KOKONI Pet Salon in San Gabriel, Los Angeles.")
OG_IMG = 'https://www.kokonipets.com/guide/og.jpg'
BOOK = 'https://book.kokonipets.com/book'
BRUSHES = 'https://www.amazon.com/shop/unicornpetgrooming/list/2L3QZY7K1ZFZ?ref_=aip_sf_list_spv_ons_mixed_d&amp;tag=unicornpetgro-20&amp;originMarketplaceId=ATVPDKIKX0DER'
SPRAYS = 'https://www.amazon.com/shop/unicornpetgrooming/list/17HTNB5IO59LN?ref_=aip_sf_list_spv_ons_mixed_d&amp;tag=unicornpetgro-20&amp;originMarketplaceId=ATVPDKIKX0DER'

CSS = """
    /* ── Brushing guide ── */
    .city-hero { background: #D8EBFD; padding: 56px 80px 48px; text-align: center; }
    .city-hero h1 { font-family: 'DM Serif Display', serif; color: #1C4F95; font-size: 2.3rem; font-weight: 400; line-height: 1.2; margin-bottom: 14px; }
    .city-hero .city-sub { color: #1C4F95; font-weight: 600; font-size: 1.05rem; max-width: 720px; margin: 0 auto 12px; line-height: 1.6; }
    .city-cta { display: flex; gap: 14px; justify-content: center; flex-wrap: wrap; margin-top: 24px; }
    .city-cta a { text-decoration: none; font-weight: 700; border-radius: 30px; padding: 12px 26px; font-size: 0.95rem; }
    .city-cta .cta-book { background: #F07840; color: #fff; }
    .city-cta .cta-call { background: #fff; color: #1C4F95; border: 2px solid #1C4F95; }
    .article { max-width: 860px; margin: 0 auto; padding: 24px 24px 48px; }
    .article h2 { font-family: 'DM Serif Display', serif; color: #1C4F95; font-size: 1.6rem; font-weight: 400; margin: 36px 0 12px; }
    .article p, .article li { line-height: 1.8; }
    .article p { margin-bottom: 10px; }
    .article a { color: #1C4F95; font-weight: 600; }
    .article ol { padding-left: 22px; display: grid; gap: 8px; margin: 8px 0 12px; }
    .bg-intro { display: grid; grid-template-columns: 2fr 3fr; gap: 28px; align-items: start; margin-top: 8px; }
    .bg-intro img { width: 100%; border-radius: 16px; display: block; }
    .bg-intro figcaption { text-align: center; font-size: 0.85rem; color: #666; margin-top: 6px; }
    .bg-intro h2 { margin-top: 0; }
    .bg-tip { display: flex; gap: 12px; border-radius: 16px; padding: 16px 18px; margin: 14px 0; line-height: 1.7; }
    .bg-tip.blue { background: #EDF6FB; }
    .bg-tip.mint { background: #E3F5EE; }
    .bg-tip .ic { font-size: 1.3rem; line-height: 1.5; }
    .bg-tip ul { margin: 6px 0 0 18px; }
    .bg-note { font-size: 0.85rem; color: #666; margin-top: 8px !important; }
    .bg-table { width: 100%; border-collapse: collapse; border-radius: 16px; overflow: hidden; margin: 8px 0; }
    .bg-table th { background: #D8EBFD; color: #1C4F95; text-align: left; padding: 12px; }
    .bg-table td { background: #E3F5EE; padding: 12px; border-top: 1px solid #fff; vertical-align: top; }
    .bg-table td:first-child { font-weight: 700; }
    .bg-photos { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 18px; }
    .bg-photos figure { margin: 0; }
    .bg-photos img { width: 100%; aspect-ratio: 4/5; object-fit: cover; border-radius: 14px; display: block; }
    .bg-photos figcaption { font-size: 0.85rem; color: #555; margin-top: 6px; line-height: 1.5; }
    .bg-visit { background: #E3F5EE; border-radius: 18px; padding: 28px; text-align: center; margin-top: 14px; }
    .bg-visit .t { font-weight: 700; font-size: 1.1rem; color: #1C4F95; }
    .bg-visit .btn { display: inline-block; background: #F07840; color: #fff !important; border-radius: 30px; padding: 12px 28px; text-decoration: none; margin: 14px 0 6px; }
    hr.bg-hr { border: 0; border-top: 1px solid #e5e7eb; margin: 36px 0 0; }
    @media (max-width: 900px) {
      .city-hero { padding: 40px 24px 36px; }
      .city-hero h1 { font-size: 1.8rem; }
      .bg-intro, .bg-photos { grid-template-columns: 1fr; }
      .bg-intro figure { max-width: 320px; margin: 0 auto; }
      .bg-photos img { aspect-ratio: 4/3; }
      .bg-table th, .bg-table td { padding: 10px 8px; font-size: 0.92rem; }
      .article { padding: 16px 18px 40px; }
      .bg-table .breeds { display: none; }
    }
"""

COATS = [
    ('Curly / long', 'Poodle, Doodle, Bichon, Shih Tzu, Maltese', 'Slicker brush + metal comb', 'Every 1–2 days'),
    ('Double coat', 'Golden, Husky, Corgi, Pomeranian', 'Undercoat rake + slicker brush', '2–3 times a week, daily when shedding'),
    ('Wiry', 'Schnauzer, Westie, most Terriers', 'Slicker brush + metal comb', 'Once a week'),
    ('Short / smooth', 'Lab, Chihuahua, Frenchie, Pit Bull', 'Rubber curry brush', 'Once a week'),
]

rows = ''.join(
    '<tr><td>%s</td><td class="breeds">%s</td><td>%s</td><td>%s</td></tr>' % c for c in COATS)

BODY = f"""<section class="city-hero">
  <h1>Wylie&#39;s Free Brushing Guide</h1>
  <p class="city-sub">The right brush, the right method, and the right schedule for a tangle-free dog.</p>
  <div class="city-cta"><a href="{BOOK}" class="btn-book cta-book" target="_blank" rel="noopener">Book online</a><a href="tel:6266214646" class="cta-call">Text or call (626) 621-4646</a></div>
</section>
<article class="article">
  <div class="bg-intro">
    <figure><img src="/guide/wylie-baeli.jpg" alt="Wylie and Baeli at KOKONI Pet Salon" /><figcaption>Wylie and Baeli at KOKONI</figcaption></figure>
    <div>
      <h2>Hi, I&#39;m Wylie 👋</h2>
      <p>I&#39;m the founder of KOKONI Pet Salon in San Gabriel and <a href="https://www.unicornpetsalon.com/" target="_blank" rel="noopener">Unicorn Pet Grooming</a> in Huntington Beach, with 12+ years at the grooming table.</p>
      <p>My journey started in 2011 with animal rescue work, and that&#39;s where my &quot;compassion first&quot; approach comes from. I&#39;m a graduate of Animal Behavior College and 4 Dog Grooming Academy, I specialize in Japanese-style grooming, and I placed 3rd at the 2023 Groom Expo West Rescue Round-Up.</p>
      <p>To me, grooming is about building trust, not just a look. My hope is to help more dogs feel safe and comfortable on the table.</p>
      <div class="bg-tip mint"><span class="ic">🫧</span><div>This guide shares the tricks I use every day, so your dog can stay tangle-free and happy at home too.</div></div>
    </div>
  </div>

  <hr class="bg-hr" />
  <h2>Which brush, how often</h2>
  <p>Find your dog&#39;s coat, grab the brush, and stick to the schedule.</p>
  <table class="bg-table"><thead><tr><th>Coat type</th><th class="breeds">Example breeds</th><th>Brush to use</th><th>How often</th></tr></thead><tbody>{rows}</tbody></table>
  <div class="bg-tip blue"><span class="ic">💡</span><div>Never shave a double-coated dog to stop shedding. The undercoat protects them from heat and sun (<a href="/shaving-double-coated-dogs">here&#39;s why</a>).</div></div>
  <div class="bg-tip mint"><span class="ic">🛍️</span><div><strong>Shop what I use</strong>
    <ul><li><a href="{BRUSHES}" target="_blank" rel="noopener sponsored">Brushes and combs</a></li><li><a href="{SPRAYS}" target="_blank" rel="noopener sponsored">Detangling sprays</a></li></ul>
    <p class="bg-note">These are affiliate links. Thank you for your support. I donate my earnings to animal shelters 🐾</p></div></div>

  <hr class="bg-hr" />
  <h2>How to brush</h2>
  <p>Brush all the way down to the skin, not just the top layer. Most mats start where the brush never reaches.</p>
  <ol>
    <li><strong>Line brush.</strong> Lift the hair with one hand, brush a thin row down to the skin, then move up a row.</li>
    <li><strong>Hit the hidden spots.</strong> Behind the ears, armpits, collar line, back of the legs, base of the tail.</li>
    <li><strong>Do the comb test.</strong> Run a metal comb from skin to tip. If it glides, you&#39;re done. If it snags, brush that spot again.</li>
    <li><strong>Keep it short and sweet.</strong> 5–10 minutes with treats beats one long fight.</li>
  </ol>
  <div class="bg-photos">
    <figure><img src="/guide/slicker.jpg" alt="Line brushing a doodle with a slicker brush" /><figcaption>Line brushing: lift the hair, brush from the skin out</figcaption></figure>
    <figure><img src="/guide/comb.jpg" alt="Comb test with a metal comb" /><figcaption>The comb test: glide from skin to tip</figcaption></figure>
    <figure><img src="/guide/mats.jpg" alt="Checking for mats close to the skin" /><figcaption>Looks brushed on top? Check underneath at the skin</figcaption></figure>
  </div>

  <hr class="bg-hr" />
  <h2>Working out mats</h2>
  <p>Small, loose mats can come out at home. Go slow so it never hurts.</p>
  <ol>
    <li><strong>Hold the mat at the base,</strong> between the mat and the skin, so you&#39;re not pulling on your dog.</li>
    <li><strong>Loosen it</strong> with a little <a href="{SPRAYS}" target="_blank" rel="noopener sponsored">detangling spray</a> (affiliate link) or cornstarch.</li>
    <li><strong>Pick it apart</strong> from the outside in with the end tooth of your comb.</li>
    <li><strong>Finish with short slicker strokes,</strong> then do the comb test.</li>
  </ol>
  <div class="bg-tip blue"><span class="ic">✂️</span><div>Don&#39;t cut mats out with scissors. Skin gets pulled up into the mat and is very easy to cut. More on <a href="/matted-dog-hair">matted dog hair</a>.</div></div>

  <hr class="bg-hr" />
  <h2>When to see a groomer</h2>
  <p>Bring your dog in if the mats are tight against the skin, cover a large area, or your dog cries when you touch them. Sometimes a short fresh start is the kindest option, and coats grow back.</p>
  <div class="bg-visit">
    <div class="t">📍 Come see me at KOKONI Pet Salon in San Gabriel, Los Angeles</div>
    <a class="btn" href="{BOOK}" target="_blank" rel="noopener">Book online</a>
    <p>Follow <a href="https://www.instagram.com/wylieshenpet_groomer" target="_blank" rel="noopener">@wylieshenpet_groomer</a> for more grooming tips.</p>
  </div>
</article>

"""

base = open('contact.html', encoding='utf-8').read()
base_i18n = json.loads(re.search(r'const I18N = (\{.*?\n\});', base, re.S).group(1))
start = base.index('<!-- ══════════════════════════════\n     WELCOME STRIP')
end = base.index('<!-- ══════════════════════════════\n     INFO STRIP')
i18n = {k: v for k, v in base_i18n.items() if k.startswith(('nav_', 'footer_', 'info_', 'sister_'))}
h = base[:start] + BODY + base[end:]
h = h.replace('<a href="/contact" class="active" data-i18n="nav_contact">', '<a href="/contact" data-i18n="nav_contact">')
h = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="%s"' % DESC, h)
h = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s"' % URL, h)
h = re.sub(r'<meta property="og:url" content="[^"]*"', '<meta property="og:url" content="%s"' % URL, h)
h = re.sub(r'<meta property="og:type" content="[^"]*"', '<meta property="og:type" content="article"', h)
h = re.sub(r'<meta property="og:image" content="[^"]*"', '<meta property="og:image" content="%s"' % OG_IMG, h)
h = re.sub(r'<meta name="twitter:image" content="[^"]*"', '<meta name="twitter:image" content="%s"' % OG_IMG, h)
for p in ('og:title', 'og:description'):
    h = re.sub(r'<meta property="%s" content="[^"]*"' % p, '<meta property="%s" content="%s"' % (p, TITLE if 'title' in p else DESC), h)
for p in ('twitter:title', 'twitter:description'):
    h = re.sub(r'<meta name="%s" content="[^"]*"' % p, '<meta name="%s" content="%s"' % (p, TITLE if 'title' in p else DESC), h)
h = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % TITLE, h)
h = h.replace('    </style>', CSS + '    </style>', 1)
h = re.sub(r'const I18N = \{.*?\n\};', lambda m: 'const I18N = ' + json.dumps(i18n, ensure_ascii=False, indent=2) + ';', h, count=1, flags=re.S)
open(SLUG + '.html', 'w', encoding='utf-8').write(h)
print('wrote', SLUG + '.html')
