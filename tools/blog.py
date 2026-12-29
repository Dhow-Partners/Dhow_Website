#!/usr/bin/env python3
"""Build the blog: /blog and one page per article (old /guides URLs redirect here).

Sources:
  content/medium/*.md   articles also published on Medium (front matter + Markdown)
  content/site/*.html   guides written only for this site (META comment + HTML body)

Run from the repo root:  python3 tools/blog.py
Writes blog/index.html, blog/<slug>.html, and updates sitemap.xml.
"""
import html, json, os, re, datetime, glob
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://dhowpartners.com'
MEDIUM_PROFILE = 'https://dhowpartners.medium.com'
CALL = 'https://calendly.com/hello-dhowpartners/dhow-partners-30-minute-call'
CSS_V = '9'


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
<link rel="preconnect" href="https://cdn.fontshare.com" crossorigin>
<link rel="preconnect" href="https://miro.medium.com">
<link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@500,700&display=swap" media="print" onload="this.media='all'"><noscript><link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@500,700&display=swap"></noscript><link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=switzer@400,500&display=swap" media="print" onload="this.media='all'"><noscript><link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=switzer@400,500&display=swap"></noscript><link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=zodiak@400,700,800&display=swap" media="print" onload="this.media='all'"><noscript><link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=zodiak@400,700,800&display=swap"></noscript>
<link rel="stylesheet" href="/assets/guide.css?v={CSS_V}">
<link rel="stylesheet" href="/assets/blog.css?v={CSS_V}">
{extra}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="g-top"><div class="g-bar">
  <a class="g-brand" href="/" aria-label="Dhow Partners home"><span class="g-mark">Dh<span class="g-dot"></span>w</span><span class="g-mark-2">Partners</span></a>
  <nav class="g-nav" aria-label="Main"><a href="/services">Services</a><a href="/about">About</a><a href="/apply">Membership</a><a href="/contact">Contact</a></nav>
  <a class="bk bk-sm g-cta-bk" href="https://calendly.com/hello-dhowpartners/dhow-partners-30-minute-call" target="_blank" rel="noopener" aria-label="Book a call"><span class="bk-rest">Book a call<span class="bk-arr">{ARROW}</span></span><span class="bk-a" aria-hidden="true"><svg viewBox="4 5 90 90"><path fill="#FFFFFF" fill-rule="evenodd" d="M30 14 H54 A36 36 0 0 1 54 86 H30 Z M42 26 H54 A24 24 0 0 1 54 74 H42 Z M30 40 H42 V60 H30 Z"></path><path class="bk-dart" fill="#63B8A8" d="M8 46 H52 V36 L70 50 L52 64 V54 H8 Z"></path></svg></span><span class="bk-plus" aria-hidden="true">+</span><span class="bk-b" aria-hidden="true"><img src="/assets/call-person.svg" alt="" width="50" height="50"></span><span class="bk-talk" aria-hidden="true">Let's talk!</span></a>
  <details class="g-menu"><summary aria-label="Menu"><span></span><span></span></summary><nav class="g-menu-list" aria-label="Menu"><a href="/services">Services</a><a href="/about">About</a><a href="/apply">Membership</a><a href="/contact">Contact</a><a class="g-btn" href="https://calendly.com/hello-dhowpartners/dhow-partners-30-minute-call" target="_blank" rel="noopener">Book a call</a></nav></details>
</div></header>
'''


FOOT = '''<footer class="f-foot"><div class="g-wrap g-wrap-wide">
  <div class="f-grid">
    <div class="f-brand">
      <a class="g-brand f-logo" href="/" aria-label="Dhow Partners home"><span class="g-mark">Dh<span class="g-dot"></span>w</span><span class="g-mark-2">Partners</span></a>
      <p class="f-tag">Your way in.</p>
      <p class="f-addr">519 Embassy House, Nairobi, Kenya</p>
      <div class="f-social"><a href="https://www.linkedin.com/company/dhowpartners" aria-label="Dhow Partners on LinkedIn" target="_blank" rel="noopener"><svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor"><path d="M4.98 3.5A2.5 2.5 0 1 1 0 3.5a2.5 2.5 0 0 1 4.98 0zM.5 8h4V24h-4V8zM8 8h3.8v2.2h.05c.53-1 1.83-2.2 3.77-2.2 4.03 0 4.78 2.65 4.78 6.1V24h-4v-7.1c0-1.7-.03-3.9-2.38-3.9-2.38 0-2.74 1.86-2.74 3.78V24H8V8z"></path></svg></a><a href="https://www.instagram.com/dhowpartners" aria-label="Dhow Partners on Instagram" target="_blank" rel="noopener"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"></rect><circle cx="12" cy="12" r="4"></circle><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"></circle></svg></a><a href="https://www.facebook.com/dhowpartners" aria-label="Dhow Partners on Facebook" target="_blank" rel="noopener"><svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor"><path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.4v7A10 10 0 0 0 22 12z"></path></svg></a><a href="https://x.com/dhowpartners" aria-label="Dhow Partners on X" target="_blank" rel="noopener"><svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor"><path d="M18.9 2H22l-7.3 8.3L23 22h-6.6l-5.2-6.8L5.3 22H2l7.8-8.9L1.5 2h6.8l4.7 6.2L18.9 2zm-1.2 18h1.8L7.1 3.8H5.2L17.7 20z"></path></svg></a><a href="https://www.tiktok.com/@dhow.partners" aria-label="Dhow Partners on TikTok" target="_blank" rel="noopener"><svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor"><path d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"></path></svg></a><a href="https://www.youtube.com/@dhowpartners" aria-label="Dhow Partners on YouTube" target="_blank" rel="noopener"><svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"></path></svg></a></div>
    </div>
    <div><p class="f-head">Company</p><div class="f-col"><a href="/about">About</a><a href="/services">Services</a><a href="/work-with-us">Careers</a><a href="/blog">Blog</a><a href="/contact">Contact</a></div></div>
    <div><p class="f-head">Guides</p><div class="f-col"><a href="/blog/company-registration-kenya">Register a company</a><a href="/blog/kra-pin-etims-new-company-kenya">KRA PIN and eTIMS</a><a href="/blog/work-permit-kenya">Work permits</a><a href="/blog/data-protection-registration-kenya">Data protection</a><a href="/blog/business-permit-nairobi">Nairobi business permit</a></div></div>
    <div><p class="f-head">Talk to us</p><div class="f-col"><a href="mailto:hello@dhowpartners.com">hello@dhowpartners.com</a><a href="tel:+254716688988">+254 716 688 988</a><a href="https://wa.me/message/HJAYDBSILGGWM1">WhatsApp</a><a href="''' + MEDIUM_PROFILE + '''" target="_blank" rel="noopener">Medium</a></div></div>
  </div>
  <div class="f-bottom"><span>© 2026 Dhow Partners Ltd</span><div><a href="https://brandfetch.com/dhowpartners.com" target="_blank" rel="noopener">Brand kit</a><a href="/blog">Guides</a><a href="/status">Status</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="/refunds">Refunds</a></div></div>
  <p class="f-note">General information only, not legal or tax advice.</p>
</div>
<div class="f-mark" aria-hidden="true"><img src="/assets/wordmark-watermark.webp" alt="" width="1400" height="142" loading="lazy" decoding="async"></div>
</footer>
</body>
</html>
'''

HELP = f'''<aside class="np-help"><h2>Want it done for you?</h2><p>We register your company, set up tax and handle your permits. Book a free 30-minute call and get a written plan.</p><a class="b-btn" href="{CALL}" target="_blank" rel="noopener">Book a free call<span class="b-btn-arrow">{ARROW}</span></a></aside>'''


def chip(cat):
    return f'<span class="b-chip">{esc(cat)}</span>'


def meta_line(p):
    return f'<time datetime="{p["date"]}">{short_date(p["date"])}</time><span aria-hidden="true">·</span><span>{p["minutes"]} min read</span>'


def card(p, eager=False):
    return f'''<article class="np-col"><a class="np-thumb" href="/blog/{p["slug"]}" tabindex="-1" aria-hidden="true"><img src="{esc(p["thumb"])}" alt="" width="800" height="500" loading="lazy" decoding="async"></a><h3><a href="/blog/{p["slug"]}">{esc(p["title"])}</a></h3><p class="np-by"><span class="b-meta">{meta_line(p)}</span></p></article>'''


def build_index(posts):
    feat = posts[0]
    url = SITE + '/blog'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Blog", "name": "Dhow Partners Blog", "url": url, "description": "Guides to setting up and doing business in Kenya.",
         "publisher": {"@type": "Organization", "@id": SITE + "/#org", "name": "Dhow Partners", "url": SITE + "/", "logo": {"@type": "ImageObject", "url": SITE + "/assets/favicon-512.png"}},
         "blogPost": [{"@type": "BlogPosting", "headline": p['title'], "url": f"{SITE}/blog/{p['slug']}", "datePublished": p['date'], "image": p['og']} for p in posts]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Dhow Partners", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "Blog", "item": url}]}]}
    out = head('Blog: Doing Business in Kenya, Company Setup, Tax & Permits | Dhow Partners',
               'Guides to registering a company in Kenya, KRA PIN and eTIMS, work permits, data protection and business permits, from Dhow Partners in Nairobi.',
               url, feat['og'], ld, og_type='website')
    lead, rail, row, more = posts[0], posts[1:4], posts[4:8], posts[8:]
    lead_medium = f'<a class="np-link" href="{esc(lead["medium"])}" target="_blank" rel="noopener">Also on Medium</a>' if lead['medium'] else ''
    more_html = ''.join(f'''<li><a href="/blog/{p["slug"]}">{esc(p["title"])}</a><time datetime="{p["date"]}">{short_date(p["date"])}</time></li>''' for p in more)
    out += f'''<main id="main" class="b-main">
  <section class="g-wrap g-wrap-wide np" aria-label="Blog">
    <div class="np-top"><span data-today>{nice_date(lead["date"])}</span><span>Nairobi, Kenya</span></div>
    <header class="np-mast"><h1 class="np-title">The Dhow Partners Blog</h1></header>
    <p class="np-sub">Guides to setting up and doing business in Kenya</p>

    <div class="np-front">
      <article class="np-lead">
        <a class="np-img" href="/blog/{lead["slug"]}" tabindex="-1" aria-hidden="true"><img src="{esc(lead["cover"])}" alt="" width="1600" height="900" fetchpriority="high" decoding="async"></a>
        <h2><a href="/blog/{lead["slug"]}">{esc(lead["title"])}</a></h2>
        <p class="np-dek">{esc(lead["dek"])}</p>
        <p class="np-by"><span class="b-meta">{meta_line(lead)}</span></p>
        <p class="np-acts"><a class="np-more" href="/blog/{lead["slug"]}">Read the article</a>{lead_medium}</p>
      </article>
      <div class="np-rail">{''.join(f'''<article class="np-story"><h3><a href="/blog/{p["slug"]}">{esc(p["title"])}</a></h3><p>{esc(strip_tags(p["dek"]))}</p><p class="np-by"><span class="b-meta">{meta_line(p)}</span></p></article>''' for p in rail)}</div>
    </div>

    <div class="np-row">{''.join(card(p) for p in row)}</div>
    {f'<div class="np-archive"><h2>More articles</h2><ul>{more_html}</ul></div>' if more else ''}
  </section>

  <section class="g-wrap g-wrap-wide np-end">
    {HELP}
    <p class="np-medium">Every article is also published on <a href="{MEDIUM_PROFILE}" target="_blank" rel="noopener">Medium</a>.</p>
  </section>
</main>
<script>
var d=document.querySelector('[data-today]');if(d){{try{{d.textContent=new Date().toLocaleDateString('en-GB',{{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'Africa/Nairobi'}})}}catch(e){{}}}}
</script>
''' + FOOT
    open(os.path.join(ROOT, 'blog/index.html'), 'w', encoding='utf-8').write(out)


def build_post(p, posts):
    url = f"{SITE}/blog/{p['slug']}"
    related = [q for q in posts if q['slug'] != p['slug'] and q['category'] == p['category']]
    related += [q for q in posts if q['slug'] != p['slug'] and q not in related]
    related = related[:3]
    article = {"@type": "BlogPosting", "headline": p['title'], "description": p['description'], "url": url,
               "datePublished": p['date'], "dateModified": p['date'], "inLanguage": "en-KE", "image": p['og'],
               "articleSection": p['category'], "wordCount": len(strip_tags(p['body']).split()),
               "author": {"@type": "Person", "@id": SITE + "/#samuel-ogera", "name": "Samuel Ogera", "jobTitle": "Co-founder and CEO, Dhow Partners", "url": SITE + "/about", "sameAs": ["https://www.linkedin.com/in/samuelogera/"], "worksFor": {"@id": SITE + "/#org"}},
               "publisher": {"@type": "Organization", "@id": SITE + "/#org", "name": "Dhow Partners", "url": SITE + "/", "logo": {"@type": "ImageObject", "url": SITE + "/assets/favicon-512.png"}},
               "mainEntityOfPage": url}
    if p['medium']:
        article["sameAs"] = p['medium']
    graph = [article, {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Dhow Partners", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog"},
        {"@type": "ListItem", "position": 3, "name": p['title'], "item": url}]}]
    if p['ld']:
        graph += [g for g in p['ld'].get('@graph', []) if g.get('@type') == 'FAQPage']
    ld = {"@context": "https://schema.org", "@graph": graph}
    medium_top = f'<a class="b-pill" href="{esc(p["medium"])}" target="_blank" rel="noopener">{MEDIUM_ICON}Read on Medium</a>' if p['medium'] else ''
    medium_box = (f'<p class="np-onmedium">This article is also published on Medium. <a href="{esc(p["medium"])}" target="_blank" rel="noopener">Read it on Medium</a></p>') if p['medium'] else ''
    note = '' if p['medium'] else '<p class="g-note">Prices may not be exact. Check the official portal before you pay.</p>'
    body = p['body']
    # Medium articles: give the Sources list its own small style
    body = re.sub(r'<h2>Sources</h2>\s*<ol>', '<h2>Sources</h2><ol class="b-sources">', body)
    body = re.sub(r'<a href="(https?://(?!dhowpartners\.com)[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', body)
    out = head(p['seo_title'] + (' | Dhow Partners' if len(p['seo_title']) <= 45 else ''), p['description'], url, p['og'], ld,
               extra=f'<meta property="article:published_time" content="{p["date"]}"><meta property="article:section" content="{esc(p["category"])}">\n')
    out += f'''<main id="main" class="b-main">
  <article class="b-post">
    <header class="g-wrap b-post-head">
      <a class="b-back" href="/blog"><span aria-hidden="true">←</span> Back to the blog</a>
      <h1>{esc(p["title"])}</h1>
      <p class="b-dek">{p["dek"] if not p["medium"] else esc(p["dek"])}</p>
      <div class="b-byline">
        <span class="b-author"><img src="/assets/dp-icon.png" alt="" width="36" height="36"><span><b><a href="/about" rel="author" style="color:inherit;text-decoration:none">Samuel Ogera</a></b><span class="b-meta">{meta_line(p)}</span></span></span>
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
    <div class="np-next-head"><h2 id="next-h">Read next</h2><a class="np-link" href="/blog">All articles</a></div>
    <div class="np-row np-row-3">{''.join(card(q) for q in related)}</div>
  </section>
</main>
''' + FOOT
    open(os.path.join(ROOT, f"blog/{p['slug']}.html"), 'w', encoding='utf-8').write(out)


def update_sitemap(posts):
    path = os.path.join(ROOT, 'sitemap.xml')
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'\n\s*<url><loc>https://dhowpartners\.com/(?:guides|blog)/[^<]+</loc>.*?</url>', '', s)
    newest = max(p['date'] for p in posts)
    s = re.sub(r'(<loc>https://dhowpartners\.com/blog</loc><lastmod>)[^<]+', lambda m: m.group(1) + newest, s)
    block = ''.join(f'\n  <url><loc>{SITE}/blog/{p["slug"]}</loc><lastmod>{p["date"]}</lastmod><changefreq>monthly</changefreq><priority>0.9</priority></url>' for p in posts)
    s = re.sub(r'(<loc>https://dhowpartners\.com/blog</loc>.*?</url>)', lambda m: m.group(1) + block, s, count=1)
    open(path, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    posts = load()
    build_index(posts)
    for p in posts:
        build_post(p, posts)
    update_sitemap(posts)
    for p in posts:
        print(f"{p['date']}  {p['minutes']:>2} min  /blog/{p['slug']}")
