#!/usr/bin/env python3
"""Build the dependency-free, crawlable DesignCat website. Python 3.10+."""
import json
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://designcat.co'
SERVICES = json.loads((ROOT / 'data/services.json').read_text())
BY_SLUG = {s['slug']: s for s in SERVICES}
WORKS = json.loads((ROOT / 'data/works.json').read_text())
PORTFOLIO = json.loads((ROOT / 'data/portfolio.json').read_text())
PRODUCTS = json.loads((ROOT / 'data/visuals.json').read_text())
PROJECTS = WORKS + PORTFOLIO['additional']
REFERENCES = PRODUCTS + PROJECTS + PORTFOLIO['commerce'] + PORTFOLIO['related']
UPDATED = '2026-12-22'
DETAILED_WORKS = {w['slug'] for w in WORKS}
PAGES = []
EMAIL = 'designcatinc@gmail.com'
ORG = {'@type': 'Organization', '@id': BASE + '/#organization', 'name': '株式会社DesignCat',
       'alternateName': 'DesignCat Inc.', 'url': BASE + '/', 'logo': BASE + '/assets/apple-touch-icon.png',
       'email': EMAIL, 'foundingDate': '2015-12-04', 'address': {'@type': 'PostalAddress',
       'postalCode': '206-0824', 'addressRegion': '東京都', 'addressLocality': '稲城市',
       'streetAddress': '若葉台1-23', 'addressCountry': 'JP'}}


def tags(items):
    return '<ul class="tags">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>'


def button(label='プロジェクトを相談する', href='/contact/', secondary=False):
    return f'<a class="button {"button-secondary" if secondary else "button-primary"}" href="{e(href)}">{label}</a>'


def faq_markup(items):
    return '<div class="faq-list">' + ''.join(f'<details><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>' for q, a in items) + '</div>'


def faq_schema(items):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}


def service_card(s):
    return f'''<a class="service-card" href="/services/{s['slug']}/">
      <div class="card-heading"><span class="eyebrow">{s['en']}</span><span class="service-icon icon-{s['slug']}" aria-hidden="true">{icon(s['slug'])}</span></div>
      <h3>{s['name']}</h3><p>{s['summary']}</p>{tags(s['tags'])}<span class="text-link">サービスを詳しく見る</span></a>'''


def icon(slug):
    paths = {
      'ai-development': '<rect x="8" y="8" width="24" height="24" rx="5"/><path d="M14 2v6m12-6v6M14 32v6m12-6v6M2 14h6m-6 12h6m24-12h6m-6 12h6M15 25l5-10 5 10m-8-4h6"/>',
      'dx': '<rect x="4" y="4" width="12" height="12" rx="2"/><rect x="24" y="24" width="12" height="12" rx="2"/><path d="M24 8h8v8M8 24v8h8M16 10h8m6 6v8M10 16v8m6 6h8"/>',
      'physical-ai': '<path d="M7 33h26M11 33v-7l10-9m-5-8 8 8 6-7M23 4l8 8m-4-4 6-5"/><circle cx="12" cy="26" r="4"/><circle cx="21" cy="17" r="4"/>',
      'hardware': '<path d="m20 3 15 8v18l-15 8-15-8V11L20 3Zm-15 8 15 8 15-8M20 19v18M12 7l16 8v8"/>',
      'fde': '<circle cx="12" cy="11" r="5"/><circle cx="29" cy="11" r="5"/><path d="M3 33v-8a9 9 0 0 1 17-4m0 12v-8a9 9 0 0 1 17 0v8M13 29h15m-5-5 5 5-5 5"/>',
      'software-development': '<rect x="3" y="5" width="34" height="29" rx="3"/><path d="M3 12h34M15 19l-5 4 5 4m10-8 5 4-5 4m-4-10-3 12"/>',
    }
    return f'<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{paths[slug]}</svg>'


def contact_band():
    return f'''<section class="contact-band" id="contact"><div class="wrap contact-band-inner"><div><p class="eyebrow">LET’S BUILD TOGETHER</p><h2>まだ、構想の途中でも。</h2><p>課題の整理から一緒に考えます。<br>今、困っていることを聞かせてください。</p></div>{button('つくりたいことを相談する')}</div></section>'''


def work_contact(work):
    service = work['services'][0] if work['services'] else 'undecided'
    return '/contact/?service=' + service + '&case=' + work['slug']


def work_label(work):
    return work.get('client', '自社プロダクト') + '｜' + work['title']


def work_card(work):
    label = '紹介動画と担当内容を見る' if 'reel' in work else '担当した支援を見る'
    return f'''<article class="work-card"><p class="case-label">{e(work['category'])}</p>
<p class="work-client">{e(work['client'])}</p>
<h3><a href="/works/{work['slug']}/">{e(work['title'])}</a></h3><p class="work-summary">{e(work['summary'])}</p>
{tags(work['tags'])}<a class="text-link" href="/works/{work['slug']}/">{label}<span class="sr-only">：{e(work['title'])}</span></a></article>'''


def portfolio_rows(items):
    rows = []
    for w in items:
        label = '紹介動画と担当内容を見る' if 'reel' in w else '詳しい事例を見る'
        detail = f'<a class="text-link" href="/works/{w["slug"]}/">{label}</a>' if w['slug'] in DETAILED_WORKS else ''
        services = ' '.join(w['services']) if w['services'] else 'other'
        rows.append(f'''<article class="portfolio-item" id="{w['slug']}" data-portfolio-item data-services="{services}"><div><p class="case-label">{e(w['category'])}</p><h3>{e(w['client'])}</h3></div><div><h4>{e(w['title'])}</h4><p>{e(w['summary'])}</p></div><div class="portfolio-actions">{detail}<a class="text-link" href="{e(work_contact(w))}">この実績を参考に相談<span class="sr-only">：{e(work_label(w))}</span></a></div></article>''')
    return '<div class="portfolio-list">' + ''.join(rows) + '</div>'


def work_section(service=None):
    selected = [w for w in PROJECTS + PORTFOLIO['related'] if service in w['services']] if service else WORKS[:3]
    if not selected:
        return ''
    title = 'この領域につながる実績' if service else '課題と向き合い、<br>形にしてきた経験。'
    note = '開発チームへの参画や受託での支援、関連する取り組みを紹介します。' if service else '業務の要件整理から、画面・システムの開発、継続支援まで。'
    if service:
        featured = BY_SLUG[service].get('featured_project')
        highlight = ''
        if featured:
            project = next(w for w in selected if w['slug'] == featured)
            selected.remove(project)
            highlight = '<div class="work-highlight">' + portfolio_rows([project]) + '</div>'
        label = 'ほかの関連実績を見る' if featured else '関連する実績をすべて見る'
        more = f'<details class="portfolio-expand"><summary>{label}（{len(selected)}件）</summary>{portfolio_rows(selected)}</details>' if selected else ''
        content = highlight + more
    else:
        content = '<div class="work-grid">' + ''.join(work_card(w) for w in selected) + '</div>'
    return f'''<section class="section work-section" id="works"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">PROJECT EXPERIENCE</p><h2>{title}</h2></div><a class="text-link" href="/works/">実績・取引一覧 {len(PROJECTS)}件を見る</a></div><p class="work-intro">{note}</p>{content}</div></section>'''


def product_section(service=None):
    selected = [v for v in PRODUCTS if not service or service in v['services']]
    if not selected:
        return ''
    cards = []
    for product in selected:
        links = []
        for img in product['images']:
            links.append(f'''<a href="{e(img['src'])}" target="_blank" rel="noopener"><img src="{e(img['src'])}" width="{img['width']}" height="{img['height']}" alt="{e(img['alt'])}" loading="lazy" decoding="async"><span class="sr-only">画像を拡大する（新しいタブ）</span></a>''')
        layout = ' visual-mobile' if len(links) > 1 else ''
        href = work_contact(product) if not service else f"/contact/?service={service}&case={product['slug']}"
        cards.append(f'''<article class="visual-card" id="{product['slug']}">
<figure><div class="visual-image{layout}">{''.join(links)}</div><figcaption>{e(product['caption'])}　↗</figcaption></figure>
<div class="visual-card-body"><p class="case-label">自社プロダクト｜{e(product['category'])}</p><h3>{e(product['title'])}</h3><p>{e(product['summary'])}</p>{tags(product['tags'])}<a class="text-link" href="{e(href)}">このような開発を相談する<span class="sr-only">：{e(product['title'])}</span></a></div></article>''')
    return f'''<section class="section visual-section" id="visual-works"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">OUR PRODUCTS</p><h2>自社プロダクト</h2></div><p>DesignCatが企画・開発・運用するサービスです。<br>画像を選ぶと実際の画面を拡大できます。</p></div><div class="visual-grid">{''.join(cards)}</div></div></section>'''


def reel_figure(reel):
    url = 'https://www.instagram.com/reel/' + reel['id'] + '/'
    return f'''<figure class="work-reel" id="video"><iframe src="{url}embed/" title="{e(reel['title'])}（Instagram・@{e(reel['author'])}）" width="360" height="640" loading="lazy" allow="fullscreen; picture-in-picture" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
<figcaption><a class="text-link" href="{url}" target="_blank" rel="noopener noreferrer">Instagramで動画を見る ↗</a><br>動画出典　Instagram / @{e(reel['author'])}</figcaption></figure>'''


def page(path, title, description, body, schema=None, breadcrumbs=None, noindex=False):
    graph = [ORG, {'@type': 'WebSite', '@id': BASE + '/#website', 'name': '株式会社DesignCat', 'url': BASE + '/', 'inLanguage': 'ja', 'publisher': {'@id': BASE + '/#organization'}}]
    if schema:
        graph.extend(schema)
    crumbs = ''
    if breadcrumbs:
        chain = [('ホーム', '/')] + breadcrumbs
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': name, 'item': BASE + url} for i, (name, url) in enumerate(chain)]})
        items = []
        for i, (name, url) in enumerate(chain):
            label = f'<span aria-current="page">{e(name)}</span>' if i == len(chain) - 1 else f'<a href="{url}">{e(name)}</a>'
            items.append('<li>' + label + '</li>')
        crumbs = '<nav class="wrap breadcrumbs" aria-label="パンくずリスト"><ol>' + ''.join(items) + '</ol></nav>'
    full_title = title if path == '/' else title + '｜DesignCat'
    json_ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/')
    html = f'''<!doctype html>
<html lang="ja"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title><meta name="description" content="{e(description)}">
<link rel="canonical" href="{BASE + path}"><meta name="robots" content="{'noindex, follow' if noindex else 'index, follow, max-image-preview:large'}">
<meta name="theme-color" content="#073b2c"><meta name="color-scheme" content="light">
<meta property="og:type" content="website"><meta property="og:locale" content="ja_JP"><meta property="og:site_name" content="株式会社DesignCat">
<meta property="og:title" content="{e(full_title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{BASE + path}">
<meta property="og:image" content="{BASE}/assets/social-card.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="DesignCat — AI・DXからハードウェア、ソフトウェアまで。構想から実装へ。">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/mark.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/styles.css?v=20261222-projects"><script src="/site.js?v=20261209-mirror" defer></script>
<script type="application/ld+json">{json_ld}</script>
</head><body>
<a class="skip" href="#main">本文へスキップ</a>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="/" aria-label="DesignCat ホーム"><img src="/assets/logo.svg" alt="DesignCat" width="172" height="40"></a>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="main-nav">メニュー<span aria-hidden="true"><i></i><i></i></span></button>
<nav class="nav" id="main-nav" aria-label="メインメニュー"><a href="/services/">サービス</a><a href="/works/">実績紹介</a><a href="/#approach">進め方</a><a href="/insights/">開発ガイド</a><a href="/company/">会社情報</a><a class="nav-cta" href="/contact/">お問い合わせ</a></nav>
</div></header>
{crumbs}<main id="main">{body}</main>
<footer class="site-footer"><div class="wrap"><div class="footer-main"><div><a href="/"><img src="/assets/logo-white.svg" alt="DesignCat" width="170" height="40" loading="lazy"></a><p>構想から実装へ。<br>デジタルから、フィジカルまで。</p></div><nav aria-label="サービス一覧">{''.join(f'<a href="/services/{s["slug"]}/">{s["name"]}</a>' for s in SERVICES)}</nav><nav aria-label="フッターメニュー"><a href="/works/">実績紹介</a><a href="/company/">会社情報</a><a href="/insights/">開発ガイド</a><a href="/contact/">お問い合わせ</a><a href="/privacy/">プライバシーポリシー</a></nav></div><div class="footer-bottom"><span>© 2026 DesignCat Inc.</span><span>DESIGN × TECHNOLOGY</span></div></div></footer>
</body></html>'''
    target = ROOT / ('404.html' if path == '/404.html' else path.lstrip('/') + 'index.html')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html)
    if not noindex:
        PAGES.append(path)


COMMON_FAQ = [
 ('相談する段階で、仕様や予算が決まっていなくても大丈夫ですか？', 'はい。実現したいことや、いま困っていることから相談できます。対象業務・必要な機能・制約を整理し、進め方や見積もりに必要な条件を一緒に確認します。'),
 ('AI、ハードウェア、アプリをまとめて相談できますか？', 'はい。複数の領域をまたぐプロジェクトも相談できます。機器、通信、データ、画面を一つの流れとして整理し、必要な開発範囲を検討します。'),
 ('開発費用や期間はどのくらいですか？', '対象範囲、既存環境、必要な検証、納期によって異なります。初回のご相談内容をもとに条件を確認し、作業範囲と見積もりをご案内します。段階ごとに開発する進め方も相談できます。'),
 ('秘密保持契約（NDA）は相談できますか？', 'はい。必要な情報を共有する前に、秘密保持契約の締結について相談できます。最初のお問い合わせには、機密情報や個人情報を含む資料を添付せず、概要をお知らせください。'),
]


def home():
    body = f'''<section class="hero"><div class="wrap hero-grid"><div class="hero-copy"><p class="eyebrow">DESIGN THE NEXT. BUILD THE REAL.</p>
<h1>AIを、<br>事業の<span class="green-text">動く力</span>に。</h1><p class="hero-lead">構想で終わらせない。<br>デジタルから、フィジカルまで。</p><p class="hero-description">AI構築、行政・民間のDX、フィジカルAI。<br class="desktop-only">ハードウェアも、ソフトウェアも。<br class="desktop-only">DesignCatは、課題の整理から実装・運用まで伴走します。</p>
<div class="actions">{button()}{button('できることを見る', '#service', True)}</div><p class="hero-note">要件が固まっていない段階から、ご相談ください。</p></div>
<figure class="hero-figure"><img src="/assets/engineering.svg" width="620" height="620" alt="AIを中心に、ソフトウェア、デバイス、現場をつなぐ開発の概念図" fetchpriority="high"><figcaption><span>IDEA</span><span class="caption-line"></span><span>ENGINEERING</span><span class="caption-line"></span><span>REAL WORLD</span></figcaption></figure></div>
<div class="wrap hero-bottom"><span>デザインと技術を、一つのチームで。</span><div><span>AI</span><span>SOFTWARE</span><span>HARDWARE</span></div></div></section>

<section class="section services-section" id="service"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">WHAT WE BUILD</p><h2>つくる力を、<br>領域の境界なく。</h2></div><p>業務を知る。体験を描く。仕組みをつくる。<br>必要な技術を組み合わせ、<br>事業に合う形へ実装します。</p></div><div class="service-grid">{''.join(service_card(s) for s in SERVICES)}</div></div></section>

{product_section()}

{work_section()}

<section class="section usecases" id="usecases"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">START WITH YOUR CHALLENGE</p><h2>その課題から、<br>一緒に始められます。</h2></div><p>技術の名前が分からなくても大丈夫です。<br>相談テーマの例をご紹介します。</p></div><div class="case-grid">
<article><p class="case-label">企業・事業部門の方へ</p><h3>「人が手でつないでいる<br>仕事を、減らしたい」</h3><p>社内問い合わせ、書類の確認、データの転記。業務の流れを整理して、AIやシステム連携で改善する範囲を見つけます。</p><a class="text-link" href="/services/dx/">業務DXについて見る</a></article>
<article><p class="case-label">行政・自治体の方へ</p><h3>「職員にも住民にも、<br>使いやすい仕組みに」</h3><p>申請、照会、情報共有。現場の運用と調達・セキュリティの条件を確認し、実現できるステップを整理します。</p><a class="text-link" href="/contact/?service=dx">行政DXを相談する</a></article>
<article><p class="case-label">新規事業・開発部門の方へ</p><h3>「このアイデアを、<br>動くものにしたい」</h3><p>アプリ、デバイス、AIを使った新しい体験。プロトタイプをつくり、技術と使い方の両方を確かめます。</p><a class="text-link" href="/contact/?service=hardware">試作・新規開発を相談する</a></article></div></div></section>

<section class="section approach" id="approach"><div class="wrap"><div class="approach-intro"><div><p class="eyebrow">OUR APPROACH</p><h2>考える人と、つくる人。<br>その間を、なくしたい。</h2></div><p>課題を理解するところから、実際に動かすところまで。<br>デザインとエンジニアリングを行き来しながら、<br>使う人の手に届く形にしていきます。</p></div><div class="approach-grid"><article><span class="approach-word">UNDERSTAND</span><h3>現場から、設計する。</h3><p>実際の仕事や利用環境を知り、解決する課題を絞ります。技術の導入自体をゴールにしません。</p></article><article><span class="approach-word">PROTOTYPE</span><h3>小さくつくり、確かめる。</h3><p>不確かな部分を早めに試作。性能、使いやすさ、費用を確認し、次に進む判断材料を揃えます。</p></article><article><span class="approach-word">DELIVER</span><h3>運用まで、つなげる。</h3><p>権限、監視、引き継ぎも設計の一部。完成後に誰がどう使い、改善するかまで考えます。</p></article></div><a class="light-link" href="/services/fde/">FDE・伴走型開発について</a></div></section>

<section class="section"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">HOW WE WORK</p><h2>相談から、実装まで。</h2></div><p>プロジェクトの段階に合わせて、<br>必要なところから参加します。</p></div><ol class="process"><li><span>DISCOVERY</span><h3>課題を共有する</h3><p>やりたいこと、現状、制約をお聞きし、目指す状態を揃えます。</p></li><li><span>DESIGN</span><h3>進め方を決める</h3><p>開発範囲、体制、費用、スケジュールをご提案します。</p></li><li><span>BUILD & TEST</span><h3>つくって確かめる</h3><p>試作や実装を共有し、実際に動かしながら改善します。</p></li><li><span>GROW</span><h3>現場で育てる</h3><p>導入、運用、引き継ぎと、その先の改善を支援します。</p></li></ol></div></section>

<section class="section section-soft"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">INSIGHTS</p><h2>技術を選ぶ、その前に。</h2></div><a class="text-link" href="/insights/">開発ガイドを読む</a></div>{guide_cards()}</div></section>
<section class="section"><div class="wrap split-section"><div><p class="eyebrow">QUESTIONS & ANSWERS</p><h2>よくあるご質問</h2></div>{faq_markup(COMMON_FAQ)}</div></section>
<section class="company-strip" id="company"><div class="wrap"><p class="eyebrow">ABOUT DESIGNCAT</p><p>2015年設立。<br class="mobile-only">デザインとテクノロジーで、事業を形に。</p><a class="text-link" href="/company/">会社情報を見る</a></div></section>{contact_band()}'''
    page('/', 'DesignCat｜AI構築・DX・フィジカルAI・ハードウェア・ソフトウェア開発', '株式会社DesignCatは、AI構築、行政・民間DX、フィジカルAI、ハードウェア設計、FDE、ソフトウェア開発を支援。課題整理から試作・実装・運用まで伴走します。構想段階からご相談ください。', body, [faq_schema(COMMON_FAQ)])


def service_pages():
    page('/services/', 'サービス一覧｜AI・DXからハードウェア開発まで', 'DesignCatの6つの開発領域。AI構築、行政・民間DX、フィジカルAI、ハードウェア、FDE、ソフトウェア開発の対応内容と成果物をご紹介します。', '<section class="page-hero wrap"><p class="eyebrow">OUR SERVICES</p><h1>課題に合わせて、<br>技術をつなぐ。</h1><p class="page-lead">一つの領域から、複数の技術をまたぐ開発まで。<br>必要な範囲を、一緒に考えます。</p></section><section class="section compact-top"><div class="wrap service-grid">' + ''.join(service_card(s) for s in SERVICES) + '</div></section>' + contact_band(), breadcrumbs=[('サービス', '/services/')])
    for s in SERVICES:
        slug = s['slug']
        project_link = button('参画事例を見る', '#' + s['featured_project'], True) if s.get('featured_project') else ''
        body = f'''<section class="page-hero service-hero wrap"><div><p class="eyebrow">{s['en']}</p><p class="service-name">{s['name']}</p><h1>{s['headline'].replace(chr(10), '<br>')}</h1><p class="page-lead">{s['summary']}</p><div class="actions">{button('このテーマで相談する', '/contact/?service=' + slug)}{project_link}</div></div><div class="service-hero-symbol" aria-hidden="true">{icon(slug)}</div></section>
<section class="section section-soft"><div class="wrap split-section"><div><p class="eyebrow">OVERVIEW</p><h2>{s['name']}とは</h2></div><div class="reading"><p>{s['intro']}</p><h3>こんな課題をお持ちの方へ</h3><ul class="check-list">{''.join('<li>' + e(p) + '</li>' for p in s['problems'])}</ul></div></div></section>
<section class="section"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">WHAT WE DO</p><h2>支援できること</h2></div></div><div class="deliverable-grid">{''.join('<article><h3>' + e(name) + '</h3><p>' + e(text) + '</p></article>' for name, text in s['deliverables'])}</div></div></section>
<section class="section compact-top"><div class="wrap example-panel"><div><p class="eyebrow">PROJECT SCENARIO</p><h2>例えば、こんな相談から。</h2><p class="small-note">想定される相談例です。</p></div><div><h3>「{s['example'][0]}」</h3><p>{s['example'][1]}</p>{button('似た課題を相談する', '/contact/?service=' + slug, True)}</div></div></section>
<section class="section section-soft"><div class="wrap split-section"><div><p class="eyebrow">DELIVERABLES</p><h2>成果物と進め方</h2></div><div class="reading"><ul class="check-list">{''.join('<li>' + e(x) + '</li>' for x in s['outputs'])}</ul><p class="small-note">具体的な成果物・権利・納品形式は、契約時に合意します。</p><h3>着手前に確認すること</h3><p>{s['considerations']}</p></div></div></section>
{product_section(slug)}
{work_section(slug)}
<section class="section"><div class="wrap split-section"><div><p class="eyebrow">QUESTIONS & ANSWERS</p><h2>よくあるご質問</h2></div>{faq_markup(s['faq'])}</div></section>
<section class="section section-soft"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">CONNECTED SERVICES</p><h2>あわせて相談できる領域</h2></div></div><div class="service-grid related-grid">{''.join(service_card(BY_SLUG[x]) for x in s['related'])}</div></div></section>{contact_band()}'''
        schema = [{'@type': 'Service', '@id': BASE + f'/services/{slug}/#service', 'name': s['name'], 'serviceType': s['name'], 'description': s['description'], 'url': BASE + f'/services/{slug}/', 'provider': {'@id': BASE + '/#organization'}}, faq_schema(s['faq'])]
        page(f'/services/{slug}/', s['name'], s['description'], body, schema, [('サービス', '/services/'), (s['name'], f'/services/{slug}/')])


def works():
    description = f'DesignCatの実績・取引一覧{len(PROJECTS)}件。企業・大学・地域団体のWeb制作、システム開発、デザイン、調査、技術指導をご紹介。自社プロダクトのComicHolicとPokeBuddyも実際の画面で紹介します。'
    items = [{'@type': 'ListItem', 'position': i + 1, 'url': BASE + ('/works/' + w['slug'] + '/' if w['slug'] in DETAILED_WORKS else '/works/#' + w['slug']), 'name': work_label(w)} for i, w in enumerate(REFERENCES)]
    filters = '<option value="all">すべての領域</option>' + ''.join(f'<option value="{s["slug"]}">{s["name"]}</option>' for s in SERVICES if any(s['slug'] in w['services'] for w in PROJECTS))
    if any(not w['services'] for w in PROJECTS):
        filters += '<option value="other">その他取引先</option>'
    commerce_jump = f'<a href="#commerce">物販・機器販売 {len(PORTFOLIO["commerce"])}件</a>' if PORTFOLIO['commerce'] else ''
    commerce_section = f'''<section class="section" id="commerce"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">OTHER BUSINESS</p><h2>物販・機器販売</h2></div><p>開発受託に加え、取り組んできた取引です。</p></div>{portfolio_rows(PORTFOLIO['commerce'])}</div></section>''' if PORTFOLIO['commerce'] else ''
    body = f'''<section class="page-hero work-index-hero wrap"><p class="eyebrow">PROJECT EXPERIENCE</p><h1>事業の課題を、<br>動く仕組みへ。</h1><p class="page-lead">企業、大学、地域の現場へ。<br>Web制作からシステム開発、デザイン、技術指導まで、<br class="desktop-only">これまで関わったプロジェクトと取引をご紹介します。</p><div class="actions">{button('似た課題を相談する')}{button('実績・取引一覧を見る', '#projects', True)}</div><nav class="portfolio-jumps" aria-label="実績の種類"><a href="#projects">受託・取引実績 {len(PROJECTS)}件</a>{commerce_jump}<a href="#visual-works">自社プロダクト {len(PRODUCTS)}件</a><a href="#related-experience">関連する取り組み {len(PORTFOLIO['related'])}件</a></nav></section>
{product_section()}
<section class="section section-soft" id="projects"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">CLIENTS & PROJECTS</p><h2>実績・取引一覧</h2></div><p>担当内容から、近い課題を見つけてください。<br>詳しい事例や、ご相談へ進めます。</p></div><div class="portfolio-controls" id="portfolio-controls" hidden><div><label for="portfolio-search">受託・取引実績を検索</label><input id="portfolio-search" type="search" maxlength="120" placeholder="会社名、案件名、開発内容"></div><div><label for="portfolio-service">相談したい領域</label><select id="portfolio-service">{filters}</select></div><button id="portfolio-reset" class="button button-secondary" type="button">条件をクリア</button></div><p id="portfolio-count" class="portfolio-count" role="status" aria-live="polite">{len(PROJECTS)}件を掲載</p>{portfolio_rows(PROJECTS)}<p id="portfolio-empty" class="portfolio-empty" hidden>条件に合う実績がありません。検索語や領域を変更してください。</p><p class="small-note portfolio-note">社名は現在または参画当時の名称です。開発チームの一員として参画した案件も含みます。</p></div></section>
{commerce_section}
<section class="section" id="related-experience"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">RELATED EXPERIENCE</p><h2>関連する取り組み</h2></div><p>代表の創業前の経験や、開発業務を支えるツールを紹介します。</p></div>{portfolio_rows(PORTFOLIO['related'])}</div></section>
<section class="section"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">WHAT CONNECTS OUR WORK</p><h2>経験をつなぐ、<br>三つの強み。</h2></div></div><div class="case-grid"><article><p class="case-label">課題を整理する</p><h3>仕様が決まる前から。</h3><p>業務の要件整理やリサーチ、プロトタイピングの経験をもとに、何からつくるかを一緒に考えます。</p><a class="text-link" href="/services/dx/">DXの対応内容を見る</a></article><article><p class="case-label">領域をつなぐ</p><h3>画面と、裏側の仕組みを。</h3><p>デザインとフロントエンド、バックエンドを横断した開発経験をもとに、必要な技術と役割をつなぎます。</p><a class="text-link" href="/services/software-development/">ソフトウェア開発を見る</a></article><article><p class="case-label">チームを支える</p><h3>実装にも、技術の相談にも。</h3><p>継続的な開発やメンタリングの経験を活かし、チームに加わる形でもプロジェクトを支援します。</p><a class="text-link" href="/services/fde/">FDE・伴走支援を見る</a></article></div></div></section>
<section class="contact-band" id="contact"><div class="wrap contact-band-inner"><div><p class="eyebrow">YOUR NEXT PROJECT</p><h2>「この事例に近い」から、<br>相談を始められます。</h2><p>今の業務、つくりたいもの、困っていること。<br>分かる範囲でお知らせください。</p></div>{button('実績をもとに相談する')}</div></section>'''
    page('/works/', '実績紹介｜業務DX・システム開発・デザイン支援', description, body,
         [{'@type': 'CollectionPage', '@id': BASE + '/works/#page', 'name': 'DesignCatの実績紹介', 'description': description, 'url': BASE + '/works/', 'mainEntity': {'@type': 'ItemList', 'itemListElement': items}}], [('実績紹介', '/works/')])
    for w in WORKS:
        path = '/works/' + w['slug'] + '/'
        related = [x for x in WORKS if x != w and set(x['services']) & set(w['services'])][:2]
        service_links = ''.join(f'<a href="/services/{slug}/">{e(BY_SLUG[slug]["name"])}</a>' for slug in w['services'])
        reel = w.get('reel')
        if reel:
            media = reel_figure(reel)
            extra = tags(w['tags']) + f'''<p class="small-note reel-notice">{e(reel['notice'])} <a href="{e(reel['notice_url'])}">貝印のお知らせ</a></p>'''
        else:
            media = f'''<aside class="work-facts" aria-label="実績の概要"><dl><div><dt>支援先</dt><dd>{e(w['client'])}</dd></div><div><dt>担当領域</dt><dd>{tags(w['tags'])}</dd></div></dl></aside>'''
            extra = ''
        body = f'''<article><header class="page-hero work-detail-hero wrap"><div><p class="eyebrow">PROJECT EXPERIENCE</p><p class="case-label">{e(w['category'])}</p><p class="work-client">{e(w['client'])}</p><h1>{e(w['title'])}</h1><p class="page-lead">{e(w['summary'])}</p>{extra}<div class="actions">{button('この事例に近い相談をする', work_contact(w))}</div></div>{media}</header>
<section class="section section-soft"><div class="wrap split-section"><div><p class="eyebrow">OUR ROLE</p><h2>担当した支援</h2></div><div class="reading"><p>{e(w['overview'])}</p><dl class="work-scope">{''.join('<div><dt>' + e(title) + '</dt><dd>' + e(text) + '</dd></div>' for title, text in w['scope'])}</dl></div></div></section>
<section class="section"><div class="wrap split-section"><div><p class="eyebrow">OUR STRENGTH</p><h2>この経験から、<br>お手伝いできること。</h2></div><div class="reading"><p>{e(w['strength'])}</p><div class="work-service-links" aria-label="関連する対応領域">{service_links}</div></div></div></section>
<section class="section compact-top"><div class="wrap work-inquiry"><div><p class="eyebrow">START A CONVERSATION</p><h2>こんな課題はありませんか。</h2><p class="work-question">「{e(w['consultation'])}」</p><p>{e(w['next_step'])}</p></div><div>{button('この事例を参考に相談する', work_contact(w))}<p class="small-note">相談テーマと事例名を引き継ぎます。<br>仕様や予算は未定でも構いません。</p></div></div></section></article>
<section class="section section-soft"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">RELATED WORK</p><h2>ほかの支援実績</h2></div><a class="text-link" href="/works/">すべての実績を見る</a></div><div class="work-grid work-grid-index">{''.join(work_card(x) for x in related)}</div></div></section>'''
        schema = [{'@type': 'Article', 'headline': work_label(w), 'description': w['summary'], 'datePublished': '2026-12-09', 'dateModified': w.get('modified', '2026-12-09'), 'author': {'@id': BASE + '/#organization'}, 'publisher': {'@id': BASE + '/#organization'}, 'mainEntityOfPage': BASE + path, 'inLanguage': 'ja', 'image': BASE + '/assets/social-card.png', 'articleSection': w['category'], 'about': {'@type': 'Organization', 'name': w['client']}}]
        page(path, work_label(w) + '｜実績紹介', w['summary'], body, schema, [('実績紹介', '/works/'), (w['title'], path)])


def company():
    rows = [('会社名', '株式会社DesignCat<br><span class="muted">DesignCat Inc.</span>'), ('設立', '2015年12月4日'), ('代表取締役', '小宮 慎之介'), ('所在地', '〒206-0824<br>東京都稲城市若葉台1-23'), ('事業内容', 'AI構築・導入支援、行政・民間DX、フィジカルAI開発、ハードウェア設計・試作、FDE・伴走型開発支援、ソフトウェア・アプリ開発'), ('お問い合わせ', f'<a href="mailto:{EMAIL}">{EMAIL}</a>')]
    page('/company/', '会社情報', '株式会社DesignCatの会社情報。2015年12月4日設立、代表取締役 小宮慎之介。東京都稲城市を拠点に、デザインと技術をつなぐ開発を行います。', f'''<section class="page-hero wrap"><p class="eyebrow">ABOUT DESIGNCAT</p><h1>デザインと技術で、<br>その先をつくる。</h1><p class="page-lead">見た目と仕組み、構想と実装。<br>その間をつなぎ、使われるプロダクトを形にします。</p></section><section class="section compact-top"><div class="wrap split-section"><div><p class="eyebrow">COMPANY PROFILE</p><h2>会社概要</h2><img class="company-cat" src="/assets/mark.svg" width="120" height="130" alt="DesignCatのシンボル" loading="lazy"></div><dl class="company-profile">{''.join('<div><dt>' + name + '</dt><dd>' + value + '</dd></div>' for name, value in rows)}</dl></div></section>{contact_band()}''', breadcrumbs=[('会社情報', '/company/')])


def contact():
    options = '<option value="undecided">まだ決まっていない・複数の領域</option>' + ''.join(f'<option value="{s["slug"]}">{s["name"]}</option>' for s in SERVICES)
    case_options = '<option value="">指定なし</option>'
    for label, entries in [('受託・取引実績', PROJECTS), ('物販・機器販売', PORTFOLIO['commerce']), ('自社プロダクト', PRODUCTS), ('関連する取り組み', PORTFOLIO['related'])]:
        if not entries:
            continue
        case_options += f'<optgroup label="{label}">' + ''.join(f'<option value="{w["slug"]}" data-service="{w["services"][0] if w["services"] else "undecided"}">{e(work_label(w))}</option>' for w in entries) + '</optgroup>'
    body = f'''<section class="page-hero wrap"><p class="eyebrow">LET’S TALK</p><h1>まずは、<br>お話を聞かせてください。</h1><p class="page-lead">解決したい課題も、これから形にしたいアイデアも。<br>仕様が決まる前から相談できます。</p></section>
<section class="section compact-top"><div class="wrap contact-layout"><aside><h2>相談のきっかけは、<br>一言からで大丈夫です。</h2><p>「この作業を自動化したい」<br>「動く試作品が欲しい」<br>「開発チームに参加してほしい」</p><p>内容を確認のうえ、担当からご連絡します。<br>費用・期間は条件をお聞きしてご案内します。</p><div class="direct-contact"><span class="eyebrow">DIRECT EMAIL</span><a href="mailto:{EMAIL}">{EMAIL}</a><button class="text-button" data-copy-email type="button">メールアドレスをコピー</button><p data-copy-status role="status"></p></div></aside>
<div class="contact-form-panel"><div class="form-heading"><h2>相談メールを作成する</h2><p>下の内容からメールの文面を作れます。<br>メールアプリを開き、内容を確認して送信してください。</p></div>
<noscript><p class="notice">メール作成補助にはJavaScriptを使用します。<a href="mailto:{EMAIL}">直接メールでご相談ください</a>。</p></noscript>
<form id="inquiry-form" action="/contact/" method="get"><div class="field"><label for="service">相談したいテーマ</label><select id="service" name="service">{options}</select></div><div class="field"><label for="case-reference">参考にした実績 <span>任意</span></label><select id="case-reference">{case_options}</select></div><div class="field"><label for="inquiry-name">会社・組織名／お名前 <span>任意</span></label><input id="inquiry-name" type="text" autocomplete="organization" maxlength="120" placeholder="例：株式会社〇〇　山田"></div><div class="field"><label for="message">やりたいこと・困っていること <span>必須</span></label><textarea id="message" rows="5" required maxlength="1500" placeholder="例：社内のマニュアルを検索して回答するAIをつくりたいです。どの資料を整える必要があるか、整理するところから相談したいです。"></textarea></div><div class="field"><label for="timing">希望時期・予算の目安 <span>任意</span></label><input id="timing" type="text" maxlength="160" placeholder="未定でも構いません"></div><p class="form-note">入力内容はこの画面では送信・保存されません。機密情報の記入はお控えください。ご連絡いただいた情報は、<a href="/privacy/">プライバシーポリシー</a>に沿って取り扱います。</p><button class="button button-primary" type="submit">メールの文面を確認する</button></form>
<div class="inquiry-preview" id="inquiry-preview" hidden><h3 tabindex="-1" id="preview-heading">メールの準備ができました</h3><p>まだ送信されていません。以下の方法で送信してください。</p><label class="sr-only" for="mail-preview">相談メールの文面</label><textarea id="mail-preview" rows="9" readonly></textarea><div class="actions"><a id="open-mail" class="button button-primary" href="mailto:{EMAIL}">メールアプリで開く</a><a id="open-gmail" class="button button-secondary" href="https://mail.google.com/" target="_blank" rel="noopener noreferrer">Gmailで開く<span class="sr-only">（新しいタブ）</span></a></div><button class="text-button" id="copy-inquiry" type="button">宛先と文面をコピー</button><p class="small-note">メールアプリが開かない場合は、文面をコピーして {EMAIL} へお送りください。</p><p id="inquiry-status" role="status" aria-live="polite"></p></div></div></div></section>'''
    page('/contact/', 'お問い合わせ・開発のご相談', 'AI導入、DX、フィジカルAI、ハードウェア試作、FDE、アプリ開発のご相談窓口。要件・予算が決まっていない構想段階からお問い合わせいただけます。', body, breadcrumbs=[('お問い合わせ', '/contact/')])


GUIDES = [
 {'slug': 'ai-project-start', 'category': 'AI / DX', 'title': 'AI導入は何から始める？ RAG・AIエージェントを選ぶ前に整理したいこと', 'summary': '対象業務、データ、評価の仕方。技術選定をする前に揃えたい判断材料を整理します。'},
 {'slug': 'physical-ai-prototype', 'category': 'PHYSICAL AI / HARDWARE', 'title': 'フィジカルAIの試作を始める前に。IoTとの違いと実機検証の進め方', 'summary': '認識から動作までをつなぐために、データ・機器・安全条件をどう確かめるか。'}
]


def guide_cards():
    return '<div class="guide-grid">' + ''.join(f'<a class="guide-card" href="/insights/{g["slug"]}/"><p class="eyebrow">{g["category"]}</p><h3>{g["title"]}</h3><p>{g["summary"]}</p><span class="text-link">ガイドを読む</span></a>' for g in GUIDES) + '</div>'


def guides():
    page('/insights/', '開発ガイド', 'AI導入、DX、フィジカルAI、ハードウェア開発を検討する方のための開発ガイド。技術の選び方とプロジェクトを始める前の整理に役立つ情報をお届けします。', '<section class="page-hero wrap"><p class="eyebrow">INSIGHTS</p><h1>つくる前の、<br>判断を助ける。</h1><p class="page-lead">技術の可能性を、プロジェクトの進め方へ。<br>相談前にも役立つ開発ガイドです。</p></section><section class="section compact-top"><div class="wrap">' + guide_cards() + '</div></section>' + contact_band(), breadcrumbs=[('開発ガイド', '/insights/')])
    articles = [
      '''<p class="article-summary">AI導入の最初の一歩は、使うモデルを決めることではなく、改善したい仕事と成果の測り方を決めることです。まず一つの業務に絞り、現在の手順と、AIに任せたい部分を整理すると、必要な技術が見えてきます。</p>
<h2>まず「誰の、どの作業か」を絞る</h2><p>例えば「問い合わせ対応をAI化したい」だけでは、対象が広すぎます。社内の規程に関する質問なのか、顧客ごとの契約確認なのかで、必要なデータも権限も変わります。担当者が実際に受けた質問と、回答するまでの手順をいくつか集めるところから始めます。</p><p>作業時間だけでなく、回答の正しさ、手戻り、利用者の待ち時間も確認します。導入前の状態が分かると、試作の結果を比較できます。</p>
<h2>RAG・ワークフロー・AIエージェントの使い分け</h2><div class="table-scroll"><table><caption>目的から考える構成の目安</caption><thead><tr><th>やりたいこと</th><th>検討する仕組み</th><th>先に確認すること</th></tr></thead><tbody><tr><td>資料を探して根拠付きで回答</td><td>RAG</td><td>資料の品質・更新・閲覧権限</td></tr><tr><td>決まった手順で分類・転記</td><td>ワークフロー・API連携</td><td>例外処理・失敗時の復旧</td></tr><tr><td>状況に合わせてツールを選び処理</td><td>AIエージェント</td><td>実行権限・承認・停止条件</td></tr></tbody></table></div><p>RAGは必要な資料を検索して、回答の根拠として利用する方式です。AIエージェントはツールを使い、状況に応じて次の処理を選びます。両者を組み合わせる場合もありますが、決まった手順で十分なら、処理の流れを明示した構成の方が管理しやすいことがあります。</p>
<h2>データと評価の準備を、開発と一緒に進める</h2><p>古い資料と新しい資料が混在していないか、誰がアクセスできるか、更新をどう反映するかを確認します。MCPやAPIによる接続をつくっても、この整理がなければ正しい情報を扱えるとは限りません。</p><p>評価では、代表的な質問だけでなく、情報が足りない場合や答えてはいけない質問も用意します。根拠の正しさ、回答を控える動作、処理時間、利用コストを確かめ、導入の判断材料にします。</p>
<h2>自動化する範囲と、人が確認する場面を決める</h2><p>下書きの作成と顧客への送信では、失敗の影響が異なります。外部送信やデータ更新は、実行前の確認、操作ログ、やり直しの方法を決めます。最初は人の確認を残し、評価結果を見て自動化する範囲を広げる進め方を検討できます。</p>
<h2>相談前にあると役立つ情報</h2><ul><li>時間がかかる作業と、現在の手順</li><li>利用しているシステムと資料の種類</li><li>利用人数、処理件数、機密情報の有無</li><li>希望時期と、導入後に確認したい成果</li></ul><p>すべて揃っていなくても構いません。<a href="/services/ai-development/">AI構築・導入支援</a>では、対象業務の整理から相談できます。現場に入りながら実装を進めたい場合は、<a href="/services/fde/">FDE・伴走型開発支援</a>も選択肢になります。</p>
<aside class="article-sources"><h2>参考資料</h2><p><a href="https://www.anthropic.com/research/building-effective-agents">Anthropic — Building effective agents</a><br><a href="https://www.anthropic.com/news/model-context-protocol">Anthropic — Introducing the Model Context Protocol</a></p><p>本記事は特定製品の導入を前提とせず、プロジェクトの検討事項を整理したものです。</p></aside>''',
      '''<p class="article-summary">フィジカルAIの試作では、AIモデル単体の精度に加えて、データを取得する機器と、判断の結果を現場へ返す仕組みを一緒に確かめます。まずは動作を小さく分け、現実の条件で何が成立するかを検証します。</p>
<h2>IoTとフィジカルAIは、どこが違う？</h2><p>IoTはセンサーや機器をネットワークに接続し、データを集めたり共有したりする仕組みです。フィジカルAIは、画像やセンサー情報などから現実世界の状態を認識し、判断や動作につなげます。</p><p>例えば、温度を取得して画面に表示する用途なら、IoTの仕組みで十分な場合があります。画像から物体の状態を認識し、状況に応じて機器を動かす用途では、AIによる認識と制御の接続が検討対象になります。</p>
<h2>実機につながる四つの段階</h2><ol><li><strong>取得：</strong>カメラ、センサー、既存設備から必要な情報を取り出す。</li><li><strong>認識：</strong>得られた情報から、対象物や状態を推定する。</li><li><strong>判断：</strong>結果に応じて、通知・確認・動作のどれを行うか決める。</li><li><strong>動作：</strong>機器へ命令し、結果と異常の有無を確認する。</li></ol><p>各段階でログを残すと、うまくいかない原因がデータ取得、認識、通信、制御のどこにあるかを切り分けやすくなります。</p>
<h2>モデルより先に確認したい、現場の条件</h2><p>カメラの角度や照明が変わるだけでも、取得できる画像は変わります。通信が不安定な場所、電源が限られる機器、熱がこもる筐体などでは、クラウドと機器側の処理の分け方も変わります。</p><div class="table-scroll"><table><caption>試作時の確認ポイント</caption><thead><tr><th>観点</th><th>確認すること</th></tr></thead><tbody><tr><td>データ</td><td>通常・異常のサンプル、照明や設置条件</td></tr><tr><td>性能</td><td>必要な応答時間、許容できる誤検知・見逃し</td></tr><tr><td>機器</td><td>電力、発熱、通信方式、寸法、部品の入手性</td></tr><tr><td>安全・運用</td><td>停止条件、手動操作、権限、保守方法</td></tr></tbody></table></div>
<h2>通知から始めて、動作へ段階的に進む</h2><p>人や物に作用する機器では、AIの判断をそのまま動作につなげる前に、認識結果を表示・通知して評価する段階を設けます。誤判断時の影響や停止方法を確認し、安全要件を満たす範囲で実機連携を進めます。</p><p>シミュレーションが役立つ場合もありますが、実際の機器や環境との差を確認する試験は別に必要です。試作品の動作確認と、製品として必要な認証・信頼性試験を分けて計画します。</p>
<h2>一つの動作から、プロトタイプを組み立てる</h2><p>最初からすべての機能を揃える必要はありません。「対象物を一つ認識する」「特定の条件で通知する」など、目的を絞って検証します。その結果をもとに専用基板、筐体、アプリの開発範囲を決めると、不確実なまま設計を進めることを避けられます。</p><p><a href="/services/physical-ai/">フィジカルAI開発</a>と<a href="/services/hardware/">ハードウェア設計・試作</a>では、実現したい動作と利用環境から、検証の進め方を一緒に整理します。</p>
<aside class="article-sources"><h2>参考資料</h2><p><a href="https://www.nvidia.com/en-us/glossary/generative-physical-ai/">NVIDIA — What Is Physical AI?</a></p><p>本記事は技術検証の検討事項を整理したものです。製品の安全性評価や認証への適合を示すものではありません。</p></aside>'''
    ]
    for g, content in zip(GUIDES, articles):
        path = '/insights/' + g['slug'] + '/'
        body = f'<article class="article wrap"><header><p class="eyebrow">{g["category"]}</p><h1>{g["title"]}</h1><p class="article-meta">株式会社DesignCat · <time datetime="2026-12-09">2026年12月9日</time></p></header><div class="article-body">{content}</div></article>' + contact_band()
        schema = [{'@type': 'Article', 'headline': g['title'], 'description': g['summary'], 'datePublished': '2026-12-09T09:00:00+09:00', 'dateModified': '2026-12-09T09:00:00+09:00', 'author': {'@id': BASE + '/#organization'}, 'publisher': {'@id': BASE + '/#organization'}, 'mainEntityOfPage': BASE + path, 'image': BASE + '/assets/social-card.png', 'inLanguage': 'ja'}]
        page(path, g['title'], g['summary'], body, schema, [('開発ガイド', '/insights/'), (g['title'], path)])


def privacy():
    page('/privacy/', 'プライバシーポリシー', '株式会社DesignCatのWebサイトにおける個人情報の取り扱いと、お問い合わせ窓口についてご案内します。', f'''<article class="article wrap"><header><p class="eyebrow">PRIVACY POLICY</p><h1>プライバシーポリシー</h1><p class="article-meta">2026年12月9日制定・2026年12月22日更新</p></header><div class="article-body"><p>株式会社DesignCat（以下「当社」）は、お問い合わせなどを通じてお預かりする個人情報を、以下の方針に沿って取り扱います。</p><h2>取得する情報と利用目的</h2><p>当社は、メールなどでご連絡いただいた氏名、会社・組織名、メールアドレス、ご相談内容を、お問い合わせへの対応、見積もり・提案、関連する連絡のために利用します。</p><h2>相談メール作成機能</h2><p>本サイトの相談メール作成機能は、入力内容をブラウザ内でメール文面に整えるものです。入力した時点では当社へ送信されず、本サイトのサーバーやブラウザの永続ストレージに保存しません。メールアプリまたはGmailを開く操作により、そのサービスに文面が渡されます。実際の送信は利用者ご自身で行っていただきます。</p><h2>管理・第三者提供</h2><p>取得した情報は、利用目的に必要な範囲で取り扱い、不正アクセスや漏えい等を防ぐための適切な管理に努めます。本人の同意がある場合または法令に基づく場合を除き、第三者へ提供しません。業務のため取り扱いを委託する場合は、委託先を適切に管理します。</p><h2>外部サービスについて</h2><p>本サイトはGitHub Pagesで配信しています。ホスティング事業者が、サービスの提供・安全な運用のためにIPアドレス等の通信情報を取り扱う場合があります。一部の実績ページでは、紹介動画の表示にInstagramの埋め込み機能を利用しています。動画の読み込み時にIPアドレスなどがInstagramに送信される場合があります。外部リンク先やメールサービスでの情報の取り扱いは、各サービスの方針をご確認ください。本サイトでは現在、広告用Cookieや外部アクセス解析タグを使用していません。</p><h2>開示・訂正・削除などのご相談</h2><p>当社が保有する個人情報に関する開示、訂正、削除などのご希望は、下記窓口へご連絡ください。ご本人を確認したうえで、法令に従い対応します。</p><h2>事業者・お問い合わせ窓口</h2><p>株式会社DesignCat<br>代表取締役 小宮 慎之介<br>〒206-0824 東京都稲城市若葉台1-23<br><a href="mailto:{EMAIL}">{EMAIL}</a></p><h2>方針の変更</h2><p>取り扱い方法の変更などに応じて本方針を見直し、変更内容を本ページでお知らせします。</p></div></article>''', breadcrumbs=[('プライバシーポリシー', '/privacy/')])


if __name__ == '__main__':
    home()
    service_pages()
    works()
    company()
    contact()
    guides()
    privacy()
    page('/404.html', 'ページが見つかりません', 'お探しのページが見つかりませんでした。DesignCatのトップページからお探しください。', '<section class="page-hero wrap"><p class="eyebrow">PAGE NOT FOUND</p><h1>ページが見つかりません。</h1><p class="page-lead">URLが変更されたか、ページが存在しない可能性があります。</p><div class="actions">' + button('トップページへ戻る', '/') + button('開発の相談をする', '/contact/', True) + '</div></section>', noindex=True)
    updated_paths = {'/', '/works/', '/contact/', '/privacy/'} | {f"/services/{s['slug']}/" for s in SERVICES}
    updated_paths.update('/works/' + w['slug'] + '/' for w in WORKS if w.get('modified') == UPDATED)
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'  <url><loc>{BASE}{path}</loc><lastmod>{UPDATED if path in updated_paths else "2026-12-09"}</lastmod></url>' for path in PAGES) + '\n</urlset>\n')
    print(f'Built {len(PAGES)} indexable pages and 404.html')
