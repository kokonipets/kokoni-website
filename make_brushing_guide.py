#!/usr/bin/env python3
"""Builds brushing-guide.html (Wylie's Free Brushing Guide) from contact.html's header/footer.
Linked from the Instagram/Facebook "comment BRUSH" auto-DM.
Run from the repo root:  python3 make_brushing_guide.py && python3 build.py
(build.py then writes zh-tw/brushing-guide.html and zh-cn/brushing-guide.html)
Needs: pip install opencc-python-reimplemented
"""
import re, json
import opencc
S2 = opencc.OpenCC('tw2sp')

SLUG = 'brushing-guide'
URL = 'https://www.kokonipets.com/' + SLUG
OG_IMG = 'https://www.kokonipets.com/guide/og.jpg'
BOOK = 'https://book.kokonipets.com/book'
BRUSHES = 'https://www.amazon.com/shop/unicornpetgrooming/list/2L3QZY7K1ZFZ?ref_=aip_sf_list_spv_ons_mixed_d&amp;tag=unicornpetgro-20&amp;originMarketplaceId=ATVPDKIKX0DER'
SPRAYS = 'https://www.amazon.com/shop/unicornpetgrooming/list/17HTNB5IO59LN?ref_=aip_sf_list_spv_ons_mixed_d&amp;tag=unicornpetgro-20&amp;originMarketplaceId=ATVPDKIKX0DER'
UNICORN = '<a href="https://www.unicornpetsalon.com/" target="_blank" rel="noopener">Unicorn Pet Grooming</a>'
IG = '<a href="https://www.instagram.com/wylieshenpet_groomer" target="_blank" rel="noopener">@wylieshenpet_groomer</a>'
A_SPRAYS = '<a href="%s" target="_blank" rel="noopener sponsored">' % SPRAYS
A_BRUSHES = '<a href="%s" target="_blank" rel="noopener sponsored">' % BRUSHES

TITLE = ("Wylie's Free Brushing Guide | KOKONI Pet Salon, San Gabriel",
         "Wylie 的免費梳毛指南 | KOKONI 寵物沙龍（聖蓋博）")
DESC = ("Which brush to use, how to line brush, and how to work out mats at home. Tips from groomer Wylie Shen at KOKONI Pet Salon in San Gabriel, Los Angeles.",
        "該用哪種梳子、怎麼分層梳、怎麼在家解開毛結。洛杉磯聖蓋博 KOKONI 寵物沙龍美容師 Wylie Shen 的實用技巧。")

TX = {}
def T(tag, key, en, tw, attrs=''):
    TX[key] = (en, tw)
    return '<%s%s data-i18n="%s">%s</%s>' % (tag, attrs, key, en, tag)

COATS = [
    (('Curly / long', '捲毛／長毛'), ('Poodle, Doodle, Bichon, Shih Tzu, Maltese', '貴賓、Doodle、比熊、西施、瑪爾濟斯'),
     ('Slicker brush + metal comb', '針梳＋金屬排梳'), ('Every 1–2 days', '每 1–2 天')),
    (('Double coat', '雙層毛'), ('Golden, Husky, Corgi, Pomeranian', '黃金獵犬、哈士奇、柯基、博美'),
     ('Undercoat rake + slicker brush', '底毛耙梳＋針梳'), ('2–3 times a week, daily when shedding', '每週 2–3 次，換毛期每天')),
    (('Wiry', '硬毛'), ('Schnauzer, Westie, most Terriers', '雪納瑞、西高地、多數㹴犬'),
     ('Slicker brush + metal comb', '針梳＋金屬排梳'), ('Once a week', '每週一次')),
    (('Short / smooth', '短毛'), ('Lab, Chihuahua, Frenchie, Pit Bull', '拉布拉多、吉娃娃、法鬥、比特'),
     ('Rubber curry brush', '橡膠梳'), ('Once a week', '每週一次')),
]
rows = ''
for i, (c, b, br, o) in enumerate(COATS):
    rows += ('<tr>' + T('td', 'c%d_c' % i, *c) + T('td', 'c%d_b' % i, *b, attrs=' class="breeds"') +
             T('td', 'c%d_br' % i, *br) + T('td', 'c%d_o' % i, *o) + '</tr>')

def steps(prefix, items):
    return '<ol>' + ''.join(T('li', '%s%d' % (prefix, i), en, tw) for i, (en, tw) in enumerate(items)) + '</ol>'

BODY = ('<section class="city-hero">\n  '
  + T('h1', 'a_h1', "Wylie&#39;s Free Brushing Guide", 'Wylie 的免費梳毛指南') + '\n  '
  + T('p', 'a_sub', 'The right brush, the right method, and the right schedule for a tangle-free dog.',
      '選對梳子、用對方法、固定時間梳，狗狗就不打結。', ' class="city-sub"')
  + '\n</section>\n<article class="article">\n  <div class="bg-intro">\n    <figure><img src="/guide/wylie-baeli.jpg" alt="Wylie and Baeli at KOKONI Pet Salon" />'
  + T('figcaption', 'i_cap', 'Wylie and Baeli at KOKONI', 'Wylie 和 Baeli 在 KOKONI') + '</figure>\n    <div>\n      '
  + T('h2', 'i_h', 'Hi, I&#39;m Wylie 👋', '嗨，我是 Wylie 👋') + '\n      '
  + T('p', 'i_p1', 'I&#39;m the founder of KOKONI Pet Salon in San Gabriel and %s in Huntington Beach, with 12+ years at the grooming table.' % UNICORN,
      '我是聖蓋博 KOKONI 寵物沙龍和亨廷頓海灘 %s 的創辦人，有 12 年以上的美容經驗。' % UNICORN) + '\n      '
  + T('p', 'i_p2', 'My journey started in 2011 with animal rescue work, and that&#39;s where my &quot;compassion first&quot; approach comes from. I&#39;m a graduate of Animal Behavior College and 4 Dog Grooming Academy, I specialize in Japanese-style grooming, and I placed 3rd at the 2023 Groom Expo West Rescue Round-Up.',
      '我從 2011 年開始投入動物救援，「慈悲優先」的理念就是從那時開始的。我畢業於 Animal Behavior College 和 4 Dog Grooming Academy，專精日系美容，並在 2023 年 Groom Expo West 救援組（Rescue Round-Up）比賽獲得第三名。') + '\n      '
  + T('p', 'i_p3', 'To me, grooming is about building trust, not just a look. My hope is to help more dogs feel safe and comfortable on the table.',
      '對我來說，美容是建立信任，不只是剪出好看的造型。我希望幫助更多狗狗在美容桌上感到安全、自在。') + '\n      '
  + '<div class="bg-tip mint"><span class="ic">🫧</span>'
  + T('div', 'i_tip', 'This guide shares the tricks I use every day, so your dog can stay tangle-free and happy at home too.',
      '這份指南分享我每天在用的小技巧，讓你在家也能幫狗狗保持不打結、開開心心。') + '</div>\n    </div>\n  </div>\n\n'

  + '  <hr class="bg-hr" />\n  '
  + T('h2', 'w_h', 'Which brush, how often', '用哪種梳子、多久梳一次') + '\n  '
  + T('p', 'w_p', 'Find your dog&#39;s coat, grab the brush, and stick to the schedule.', '找到狗狗的毛質，拿對梳子，照時間梳就對了。') + '\n  '
  + '<table class="bg-table"><thead><tr>' + T('th', 'w_t1', 'Coat type', '毛質') + T('th', 'w_t2', 'Example breeds', '常見品種', ' class="breeds"')
  + T('th', 'w_t3', 'Brush to use', '用什麼梳子') + T('th', 'w_t4', 'How often', '多久梳一次') + '</tr></thead><tbody>' + rows + '</tbody></table>\n  '
  + '<div class="bg-tip blue"><span class="ic">💡</span>'
  + T('div', 'w_tip', 'Never shave a double-coated dog to stop shedding. The undercoat protects them from heat and sun (<a href="/shaving-double-coated-dogs">here&#39;s why</a>).',
      '雙層毛的狗狗不要為了掉毛剃光，底毛能幫牠們隔熱、防曬（<a href="/shaving-double-coated-dogs">原因在這裡</a>）。') + '</div>\n  '
  + '<div class="bg-tip mint"><span class="ic">🛍️</span><div>' + T('strong', 's_h', 'Shop what I use', '我用的工具')
  + '<ul><li>' + A_BRUSHES + T('span', 's_b', 'Brushes and combs', '梳子和排梳') + '</a></li><li>' + A_SPRAYS + T('span', 's_s', 'Detangling sprays', '解結噴霧') + '</a></li></ul>'
  + T('p', 's_n', 'These are affiliate links. Thank you for your support. I donate my earnings to animal shelters 🐾',
      '以上是聯盟行銷連結，謝謝你的支持。我會把收入捐給動物收容所 🐾', ' class="bg-note"') + '</div></div>\n\n'

  + '  <hr class="bg-hr" />\n  '
  + T('h2', 'h_h', 'How to brush', '怎麼梳') + '\n  '
  + T('p', 'h_p', 'Brush all the way down to the skin, not just the top layer. Most mats start where the brush never reaches.',
      '要梳到皮膚，不是只梳表面。大部分毛結都長在梳子梳不到的地方。') + '\n  '
  + steps('h_s', [
      ('<strong>Line brush.</strong> Lift the hair with one hand, brush a thin row down to the skin, then move up a row.',
       '<strong>分層梳。</strong>一隻手撥起毛，從皮膚往外梳一小排，再往上一排。'),
      ('<strong>Hit the hidden spots.</strong> Behind the ears, armpits, collar line, back of the legs, base of the tail.',
       '<strong>別漏掉藏起來的地方。</strong>耳後、腋下、項圈位置、後腿、尾巴根部。'),
      ('<strong>Do the comb test.</strong> Run a metal comb from skin to tip. If it glides, you&#39;re done. If it snags, brush that spot again.',
       '<strong>做排梳測試。</strong>用金屬排梳從皮膚梳到毛尾。順順梳過就完成，卡住的地方再梳一次。'),
      ('<strong>Keep it short and sweet.</strong> 5–10 minutes with treats beats one long fight.',
       '<strong>短時間就好。</strong>每次 5–10 分鐘搭配零食，比一次梳很久、跟狗狗拉鋸好。')]) + '\n  '
  + '<div class="bg-photos">'
  + '<figure><img src="/guide/slicker.jpg" alt="Line brushing a doodle with a slicker brush" />' + T('figcaption', 'p1', 'Line brushing: lift the hair, brush from the skin out', '分層梳：撥起毛，從皮膚往外梳') + '</figure>'
  + '<figure><img src="/guide/comb.jpg" alt="Comb test with a metal comb" />' + T('figcaption', 'p2', 'The comb test: glide from skin to tip', '排梳測試：從皮膚順順梳到毛尾') + '</figure>'
  + '<figure><img src="/guide/mats.jpg" alt="Checking for mats close to the skin" />' + T('figcaption', 'p3', 'Looks brushed on top? Check underneath at the skin', '表面看起來梳好了？檢查貼近皮膚的地方') + '</figure>'
  + '</div>\n\n'

  + '  <hr class="bg-hr" />\n  '
  + T('h2', 'm_h', 'Working out mats', '解開毛結') + '\n  '
  + T('p', 'm_p', 'Small, loose mats can come out at home. Go slow so it never hurts.', '小又鬆的毛結可以在家處理。慢慢來，不要讓狗狗痛。') + '\n  '
  + steps('m_s', [
      ('<strong>Hold the mat at the base,</strong> between the mat and the skin, so you&#39;re not pulling on your dog.',
       '<strong>抓住毛結根部，</strong>也就是毛結和皮膚之間，避免拉扯到狗狗。'),
      ('<strong>Loosen it</strong> with a little %sdetangling spray</a> (affiliate link) or cornstarch.' % A_SPRAYS,
       '<strong>先鬆開：</strong>噴一點%s解結噴霧</a>（聯盟連結）或撒一點玉米粉。' % A_SPRAYS),
      ('<strong>Pick it apart</strong> from the outside in with the end tooth of your comb.',
       '<strong>從外往內挑開，</strong>用排梳最尾端的梳齒。'),
      ('<strong>Finish with short slicker strokes,</strong> then do the comb test.',
       '<strong>最後用針梳短短地梳，</strong>再做一次排梳測試。')]) + '\n  '
  + '<div class="bg-tip blue"><span class="ic">✂️</span>'
  + T('div', 'm_tip', 'Don&#39;t cut mats out with scissors. Skin gets pulled up into the mat and is very easy to cut. More on <a href="/matted-dog-hair">matted dog hair</a>.',
      '不要用剪刀剪毛結。皮膚會被毛結拉起來，很容易剪傷。更多關於<a href="/matted-dog-hair">狗狗毛打結</a>。') + '</div>\n\n'

  + '  <hr class="bg-hr" />\n  '
  + T('h2', 'g_h', 'When to see a groomer', '什麼時候該找美容師') + '\n  '
  + T('p', 'g_p', 'Bring your dog in if the mats are tight against the skin, cover a large area, or your dog cries when you touch them. Sometimes a short fresh start is the kindest option, and coats grow back.',
      '如果毛結緊貼皮膚、範圍很大，或狗狗一碰就叫，請帶來給我們處理。有時候剪短重新開始是對狗狗最溫柔的選擇，毛會再長回來的。') + '\n  '
  + '<div class="bg-visit">'
  + T('div', 'g_t', '📍 Come see me at KOKONI Pet Salon in San Gabriel, Los Angeles', '📍 歡迎來洛杉磯聖蓋博的 KOKONI 寵物沙龍找我', ' class="t"')
  + T('a', 'g_b', 'Book online', '線上預約', ' class="btn btn-book" href="%s" target="_blank" rel="noopener"' % BOOK)
  + T('p', 'g_f', 'Follow %s for more grooming tips.' % IG, '追蹤 %s 看更多美容小技巧。' % IG)
  + '</div>\n</article>\n\n')

CSS = """
    /* ── Brushing guide ── */
    .city-hero { background: #D8EBFD; padding: 56px 80px 48px; text-align: center; }
    .city-hero h1 { font-family: 'DM Serif Display', serif; color: #1C4F95; font-size: 2.3rem; font-weight: 400; line-height: 1.2; margin-bottom: 14px; }
    .city-hero .city-sub { color: #1C4F95; font-weight: 600; font-size: 1.05rem; max-width: 720px; margin: 0 auto 12px; line-height: 1.6; }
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
      .bg-table .breeds { display: none; }
      .article { padding: 16px 18px 40px; }
    }
"""

TX['meta_title'] = TITLE
TX['meta_description'] = DESC

base = open('contact.html', encoding='utf-8').read()
base_i18n = json.loads(re.search(r'const I18N = (\{.*?\n\});', base, re.S).group(1))
start = base.index('<!-- ══════════════════════════════\n     WELCOME STRIP')
end = base.index('<!-- ══════════════════════════════\n     INFO STRIP')
i18n = {k: v for k, v in base_i18n.items() if k.startswith(('nav_', 'footer_', 'info_', 'sister_'))}
for k, (en, zh) in TX.items():
    i18n[k] = {'en': en, 'zh-TW': zh, 'zh-CN': S2.convert(zh)}
h = base[:start] + BODY + base[end:]
h = h.replace('<a href="/contact" class="active" data-i18n="nav_contact">', '<a href="/contact" data-i18n="nav_contact">')
h = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="%s"' % DESC[0], h)
h = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s"' % URL, h)
h = re.sub(r'<meta property="og:url" content="[^"]*"', '<meta property="og:url" content="%s"' % URL, h)
h = re.sub(r'<meta property="og:type" content="[^"]*"', '<meta property="og:type" content="article"', h)
h = re.sub(r'<meta property="og:image" content="[^"]*"', '<meta property="og:image" content="%s"' % OG_IMG, h)
h = re.sub(r'<meta name="twitter:image" content="[^"]*"', '<meta name="twitter:image" content="%s"' % OG_IMG, h)
for p in ('og:title', 'og:description'):
    h = re.sub(r'<meta property="%s" content="[^"]*"' % p, '<meta property="%s" content="%s"' % (p, TITLE[0] if 'title' in p else DESC[0]), h)
for p in ('twitter:title', 'twitter:description'):
    h = re.sub(r'<meta name="%s" content="[^"]*"' % p, '<meta name="%s" content="%s"' % (p, TITLE[0] if 'title' in p else DESC[0]), h)
h = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % TITLE[0], h)
h = h.replace('    </style>', CSS + '    </style>', 1)
h = re.sub(r'const I18N = \{.*?\n\};', lambda m: 'const I18N = ' + json.dumps(i18n, ensure_ascii=False, indent=2) + ';', h, count=1, flags=re.S)
open(SLUG + '.html', 'w', encoding='utf-8').write(h)
print('wrote', SLUG + '.html')
