#!/usr/bin/env python3
"""Build the Guides blog: /guides and one page per article.

Sources:
  content/medium/*.md   articles also published on Medium (front matter + Markdown)
  content/site/*.html   guides written only for this site (META comment + HTML body)

Run from the repo root:  python3 tools/blog.py
Writes guides/index.html, guides/<slug>.html, and updates sitemap.xml.
"""
import html, json, os, re, datetime, glob
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://dhowpartners.com'
MEDIUM_PROFILE = 'https://dhowpartners.medium.com'
CALL = 'https://calendly.com/hello-dhowpartners/dhow-partners-30-minute-call'
CSS_V = '3'


def esc(s):
    return html.escape(s or '', quote=True)


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s or '')


def medium_img(img_id, width=1600):
    return f'https://miro.medium.com/v2/resize:fit:{width}/{img_id}'


def read_minutes(text):
    words = len(strip_tags(text).split())
    return max(2, round(words / 230))


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.day} {d.strftime("%B %Y")}'


def short_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.day} {d.strftime("%b %Y")}'


def load():
    posts = []
    for path in glob.glob(os.path.join(ROOT, 'content/medium/*.md')):
        raw = open(path, encoding='utf-8').read()
        fm, body = re.match(r'---\n(.*?)\n---\n(.*)', raw, re.S).groups()
        meta = {}
        for line in fm.splitlines():
            k, v = line.split(':', 1)
            meta[k.strip()] = v.strip()
        body_html = markdown.markdown(body, extensions=['sane_lists'])
        posts.append({
            'slug': meta['slug'], 'title': meta['title'], 'seo_title': meta.get('seo_title') or meta['title'],
            'dek': meta['dek'], 'description': meta.get('description') or meta['dek'],
            'date': meta['date'], 'category': meta['category'],
            'cover': medium_img(meta['cover']), 'thumb': medium_img(meta['cover'], 800),
            'og': medium_img(meta['cover'], 1200), 'medium': meta['medium'],
            'body': body_html, 'minutes': read_minutes(body_html), 'ld': None,
        })
    for path in glob.glob(os.path.join(ROOT, 'content/site/*.html')):
        raw = open(path, encoding='utf-8').read()
        meta_json, body = re.match(r'<!--META (.*?) -->\n(.*)', raw, re.S).groups()
        m = json.loads(meta_json)
        posts.append({
            'slug': m['slug'], 'title': m['title'], 'seo_title': m['seo_title'], 'dek': m['dek'],
            'description': m['description'], 'date': m['date'], 'category': m['category'],
            'cover': m['cover'], 'thumb': m['cover'], 'og': SITE + m['cover'], 'medium': None,
            'body': body, 'minutes': read_minutes(body), 'ld': m.get('ld'),
        })
    posts.sort(key=lambda p: (p['date'], p['title']), reverse=True)
    return posts


ARROW = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="square" aria-hidden="true"><line x1="6" y1="18" x2="18" y2="6"></line><polyline points="8 6 18 6 18 16"></polyline></svg>'
MEDIUM_ICON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="6.5" cy="12" r="5.5"/><ellipse cx="16.5" cy="12" rx="2.8" ry="5.2"/><ellipse cx="22" cy="12" rx="1" ry="4.6"/></svg>'


def head(title, desc, url, image, ld, og_type='article', extra=''):
    return f'''<!doctype html>
<html lang="en-KE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Dhow Partners">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{esc(image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#00395F">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/favicon-180.png">
<link rel="alternate" type="application/rss+xml" title="Dhow Partners on Medium" href="{MEDIUM_PROFILE}/feed">
<link rel="preconnect" href="https://api.fontshare.com">
<link rel="preconnect" href="https://miro.medium.com">
<link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@500,700&f[]=switzer@400,500&display=swap">
<link rel="stylesheet" href="/assets/guide.css?v={CSS_V}">
<link rel="stylesheet" href="/assets/blog.css?v={CSS_V}">
{extra}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="g-top"><div class="g-bar">
  <a class="g-brand" href="/" aria-label="Dhow Partners home"><span class="g-mark">Dh<span class="g-dot"></span>w</span><span class="g-mark-2">Partners</span></a>
  <nav class="g-nav" aria-label="Main"><a href="/services">Services</a><a href="/about">About</a><a href="/guides" aria-current="page">Guides</a><a href="/apply">Membership</a><a href="/contact">Contact</a></nav>
  <a class="g-cta" href="https://workspace.dhowpartners.com/start">Start a project<span class="g-cta-arrow" aria-hidden="true">{ARROW}</span></a>
  <details class="g-menu"><summary aria-label="Menu"><span></span><span></span></summary><nav class="g-menu-list" aria-label="Menu"><a href="/services">Services</a><a href="/about">About</a><a href="/guides" aria-current="page">Guides</a><a href="/apply">Membership</a><a href="/contact">Contact</a><a class="g-btn" href="https://workspace.dhowpartners.com/start">Start a project</a></nav></details>
</div></header>
'''


FOOT = '''<footer class="g-foot"><div class="g-wrap g-wrap-wide">
  <p><b>Dhow Partners</b> · Your way in.</p>
  <p>519 Embassy House, Nairobi, Kenya · <a href="tel:+254716688988">+254 716 688 988</a> · <a href="mailto:hello@dhowpartners.com">hello@dhowpartners.com</a></p>
  <p class="g-small">General information only, not legal or tax advice.</p>
  <p><a href="/privacy">Privacy</a> · <a href="/terms">Terms</a> · <a href="/guides">Guides</a> · <a href="''' + MEDIUM_PROFILE + '''" target="_blank" rel="noopener">Medium</a> · <a href="/status">Status</a></p>
</div></footer>
</body>
</html>
'''

HELP = f'''<aside class="b-cta"><div><p class="b-eyebrow">Want it done for you?</p><h2>One team, one plan, every step in the right order.</h2><p>Our team registers your company, sets up tax and applies for your permits. You get a written plan within 48 hours of a free 30-minute call.</p></div><p class="b-cta-actions"><a class="b-btn b-btn-light" href="{CALL}" target="_blank" rel="noopener">Book a free call<span class="b-btn-arrow">{ARROW}</span></a><a class="b-link-light" href="/services">See our services</a></p></aside>'''


def chip(cat):
    return f'<span class="b-chip">{esc(cat)}</span>'


def meta_line(p):
    return f'<time datetime="{p["date"]}">{short_date(p["date"])}</time><span aria-hidden="true">·</span><span>{p["minutes"]} min read</span>'


def card(p, eager=False):
    medium = (f'<a class="b-card-medium" href="{esc(p["medium"])}" target="_blank" rel="noopener" aria-label="Read “{esc(p["title"])}” on Medium">{MEDIUM_ICON}<span>Medium</span></a>') if p['medium'] else ''
    return f'''<li class="b-card" data-cat="{esc(p["category"])}">
  <a class="b-card-img" href="/guides/{p["slug"]}" tabindex="-1" aria-hidden="true"><img src="{esc(p["thumb"])}" alt="" width="800" height="500" loading="{'eager' if eager else 'lazy'}" decoding="async"></a>
  <div class="b-card-body">
    <div class="b-card-top">{chip(p["category"])}<span class="b-meta">{meta_line(p)}</span></div>
    <h3><a href="/guides/{p["slug"]}">{esc(p["title"])}</a></h3>
    <p>{esc(p["dek"])}</p>
    <div class="b-card-foot"><a class="b-read" href="/guides/{p["slug"]}">Read guide<span aria-hidden="true">→</span></a>{medium}</div>
  </div>
</li>'''


def build_index(posts):
    feat, side = posts[0], posts[1:6]
    cats = []
    for p in posts:
        if p['category'] not in cats:
            cats.append(p['category'])
    chips = '<button type="button" class="b-filter is-on" data-f="all" aria-pressed="true">All</button>' + ''.join(
        f'<button type="button" class="b-filter" data-f="{esc(c)}" aria-pressed="false">{esc(c)}</button>' for c in cats)
    side_html = ''.join(f'''<li><a href="/guides/{p["slug"]}"><img src="{esc(p["thumb"])}" alt="" width="160" height="110" loading="lazy" decoding="async"><span><b>{esc(p["title"])}</b><span class="b-meta">{meta_line(p)}</span></span></a></li>''' for p in side)
    feat_medium = f'<a class="b-pill" href="{esc(feat["medium"])}" target="_blank" rel="noopener">{MEDIUM_ICON}Read on Medium</a>' if feat['medium'] else ''
    url = SITE + '/guides'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Blog", "name": "Dhow Partners Guides", "url": url, "description": "Plain-English guides to setting up, staying compliant and growing a business in Kenya.",
         "publisher": {"@type": "Organization", "name": "Dhow Partners", "url": SITE + "/", "logo": {"@type": "ImageObject", "url": SITE + "/assets/favicon-512.png"}},
         "blogPost": [{"@type": "BlogPosting", "headline": p['title'], "url": f"{SITE}/guides/{p['slug']}", "datePublished": p['date'], "image": p['og']} for p in posts]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Dhow Partners", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "Guides", "item": url}]}]}
    out = head('Guides to Doing Business in Kenya: Company Setup, Tax & Permits | Dhow Partners',
               'Plain-English guides to registering a company in Kenya, KRA PIN and eTIMS, work permits, data protection and business permits, from Dhow Partners in Nairobi.',
               url, feat['og'], ld, og_type='website')
    out += f'''<main id="main" class="b-main">
  <section class="g-wrap g-wrap-wide b-hero">
    <nav class="g-crumb" aria-label="Breadcrumb"><a href="/">Home</a> / Guides</nav>
    <div class="b-hero-row">
      <div><p class="b-eyebrow">Guides &amp; insights</p><h1>Doing business in Kenya, explained.</h1></div>
      <p class="b-hero-lead">Step-by-step guides to company setup, tax, permits and compliance, written by the team that does this work every week. Every fact links to an official source.</p>
    </div>
  </section>

  <section class="g-wrap g-wrap-wide b-top" aria-label="Featured guide">
    <article class="b-feature">
      <a class="b-feature-img" href="/guides/{feat["slug"]}" tabindex="-1" aria-hidden="true"><img src="{esc(feat["cover"])}" alt="" width="1600" height="900" fetchpriority="high" decoding="async"></a>
      <div class="b-feature-body">
        <div class="b-card-top">{chip(feat["category"])}<span class="b-new">Latest</span></div>
        <h2><a href="/guides/{feat["slug"]}">{esc(feat["title"])}</a></h2>
        <p>{esc(feat["dek"])}</p>
        <div class="b-feature-foot"><span class="b-meta">{meta_line(feat)}</span><span class="b-feature-actions"><a class="b-btn" href="/guides/{feat["slug"]}">Read guide<span class="b-btn-arrow">{ARROW}</span></a>{feat_medium}</span></div>
      </div>
    </article>
    <aside class="b-side" aria-label="Recent guides"><h2 class="b-side-h">Recent</h2><ul>{side_html}</ul></aside>
  </section>

  <section class="g-wrap g-wrap-wide b-all" aria-labelledby="all-h">
    <div class="b-all-head"><h2 id="all-h">All guides</h2><div class="b-filters" role="group" aria-label="Filter by topic">{chips}</div></div>
    <ul class="b-grid">{''.join(card(p, i < 3) for i, p in enumerate(posts))}</ul>
  </section>

  <section class="g-wrap g-wrap-wide">
    <div class="b-medium-band"><div><p class="b-eyebrow">Also on Medium</p><h2>Follow Dhow Partners on Medium</h2><p>New guides every week. Read, clap and follow along on Medium, or read them here first.</p></div><a class="b-btn b-btn-light" href="{MEDIUM_PROFILE}" target="_blank" rel="noopener">{MEDIUM_ICON}Follow on Medium</a></div>
    {HELP}
  </section>
</main>
<script>
(function(){{var b=document.querySelectorAll('.b-filter'),c=document.querySelectorAll('.b-grid .b-card');
b.forEach(function(x){{x.addEventListener('click',function(){{var f=x.getAttribute('data-f');
b.forEach(function(y){{var on=y===x;y.classList.toggle('is-on',on);y.setAttribute('aria-pressed',on)}});
c.forEach(function(k){{k.hidden=!(f==='all'||k.getAttribute('data-cat')===f)}});}});}});}})();
</script>
''' + FOOT
    open(os.path.join(ROOT, 'guides/index.html'), 'w', encoding='utf-8').write(out)


def build_post(p, posts):
    url = f"{SITE}/guides/{p['slug']}"
    related = [q for q in posts if q['slug'] != p['slug'] and q['category'] == p['category']]
    related += [q for q in posts if q['slug'] != p['slug'] and q not in related]
    related = related[:3]
    article = {"@type": "BlogPosting", "headline": p['title'], "description": p['description'], "url": url,
               "datePublished": p['date'], "dateModified": p['date'], "inLanguage": "en-KE", "image": p['og'],
               "articleSection": p['category'], "wordCount": len(strip_tags(p['body']).split()),
               "author": {"@type": "Organization", "name": "Dhow Partners", "url": SITE + "/"},
               "publisher": {"@type": "Organization", "name": "Dhow Partners", "url": SITE + "/", "logo": {"@type": "ImageObject", "url": SITE + "/assets/favicon-512.png"}},
               "mainEntityOfPage": url}
    if p['medium']:
        article["sameAs"] = p['medium']
    graph = [article, {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Dhow Partners", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "/guides"},
        {"@type": "ListItem", "position": 3, "name": p['title'], "item": url}]}]
    if p['ld']:
        graph += [g for g in p['ld'].get('@graph', []) if g.get('@type') == 'FAQPage']
    ld = {"@context": "https://schema.org", "@graph": graph}
    medium_top = f'<a class="b-pill" href="{esc(p["medium"])}" target="_blank" rel="noopener">{MEDIUM_ICON}Read on Medium</a>' if p['medium'] else ''
    medium_box = (f'<aside class="b-onmedium">{MEDIUM_ICON}<p><b>Prefer Medium?</b> This guide is also published on our Medium page, where you can clap, highlight and follow for new guides.</p><a class="b-btn" href="{esc(p["medium"])}" target="_blank" rel="noopener">Read on Medium<span class="b-btn-arrow">{ARROW}</span></a></aside>') if p['medium'] else ''
    note = '' if p['medium'] else '<p class="g-note">Prices may not be exact. Check the official portal before you pay.</p>'
    body = p['body']
    # Medium articles: give the Sources list its own small style
    body = re.sub(r'<h2>Sources</h2>\s*<ol>', '<h2>Sources</h2><ol class="b-sources">', body)
    body = re.sub(r'<a href="(https?://(?!dhowpartners\.com)[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', body)
    out = head(p['seo_title'] + ' | Dhow Partners', p['description'], url, p['og'], ld,
               extra=f'<meta property="article:published_time" content="{p["date"]}"><meta property="article:section" content="{esc(p["category"])}">\n')
    out += f'''<main id="main" class="b-main">
  <article class="b-post">
    <header class="g-wrap b-post-head">
      <a class="b-back" href="/guides"><span aria-hidden="true">←</span> All guides</a>
      {chip(p["category"])}
      <h1>{esc(p["title"])}</h1>
      <p class="b-dek">{p["dek"] if not p["medium"] else esc(p["dek"])}</p>
      <div class="b-byline">
        <span class="b-author"><img src="/assets/dp-icon.png" alt="" width="36" height="36"><span><b>Dhow Partners</b><span class="b-meta">{meta_line(p)}</span></span></span>
        {medium_top}
      </div>
    </header>
    <figure class="b-cover"><img src="{esc(p["cover"])}" alt="{esc(p["title"])}" width="1600" height="900" fetchpriority="high" decoding="async"></figure>
    <div class="g-wrap b-prose">
      {note}
      {body}
      {medium_box}
    </div>
  </article>
  <section class="g-wrap g-wrap-wide">{HELP}</section>
  <section class="g-wrap g-wrap-wide b-next" aria-labelledby="next-h">
    <div class="b-all-head"><h2 id="next-h">Read next</h2><a class="b-read" href="/guides">All guides<span aria-hidden="true">→</span></a></div>
    <ul class="b-grid">{''.join(card(q) for q in related)}</ul>
  </section>
</main>
''' + FOOT
    open(os.path.join(ROOT, f"guides/{p['slug']}.html"), 'w', encoding='utf-8').write(out)


def update_sitemap(posts):
    path = os.path.join(ROOT, 'sitemap.xml')
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'\n\s*<url><loc>https://dhowpartners\.com/guides/[^<]+</loc>.*?</url>', '', s)
    newest = max(p['date'] for p in posts)
    s = re.sub(r'(<loc>https://dhowpartners\.com/guides</loc><lastmod>)[^<]+', lambda m: m.group(1) + newest, s)
    block = ''.join(f'\n  <url><loc>{SITE}/guides/{p["slug"]}</loc><lastmod>{p["date"]}</lastmod><changefreq>monthly</changefreq><priority>0.9</priority></url>' for p in posts)
    s = re.sub(r'(<loc>https://dhowpartners\.com/guides</loc>.*?</url>)', lambda m: m.group(1) + block, s, count=1)
    open(path, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    posts = load()
    build_index(posts)
    for p in posts:
        build_post(p, posts)
    update_sitemap(posts)
    for p in posts:
        print(f"{p['date']}  {p['minutes']:>2} min  /guides/{p['slug']}")
