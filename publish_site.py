"""Publish reviewed content after the WordPress importer builds the source pages."""
from collections import defaultdict
from datetime import date
from functools import lru_cache
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote, quote_plus, urlsplit, unquote
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from PIL import Image
import catalog
import guide_picks
import storefront
from product_photos import LAUNCHES
import editorial
import publisher
import ui

HERE = Path(__file__).resolve().parent
BASE = 'https://airpurify.ing'
UPDATED = '2026-12-30T18:00:00+00:00'
ICON = '/assets/uploads/2024/01/airpurifying-fav-icon.svg'
GUIDE = '/air-purifier-buying-guide/'

def revision_time(path):
    if path in ('/hepa-air-purifiers-for-commercial-use/', '/hepa-air-purifiers-with-activated-carbon-filters/'):
        return '2027-01-01T01:00:00+00:00'
    if path in guide_picks.PICKS or path in guide_picks.EQUIPMENT:
        return guide_picks.REVISED
    return UPDATED

def revision(path):
    return revision_time(path).split('T')[0]

# Only replace identified product placements with the matching product in the US catalog.
# Unidentified short URLs are removed. A new search link must be explicitly labelled.
SHORT_IDS = {
    '3MFyA0c':'B07VVK39F7', '3N598RP':'B07VVK39F7', '3SepycX':'B01D8DAYII',
    '3TGzk8o':'B01D8DAYII', '48A9vxa':'B01D8DAYII', '48KkELo':'B0BN2MGV5H',
    '3uBdw5L':'B08LSC9HLS', '4b3Qpkr':'B0B252LDH7', '3xrYwYS':'B08L73QL1V',
}
SEARCH_MODELS = {
    '/iqair-healthpro-plus-vs-alen-breathesmart-75i/':['IQAir HealthPro Plus','Alen BreatheSmart 75i'],
    '/coway-ap-1512hh-mighty-air-purifier-in-depth-review/':['Coway AP-1512HH Mighty'],
    '/in-depth-review-of-the-coway-airmega-ap-1512hhs-a-smart-air-purifier-for-cleaner-air/':['Coway Airmega AP-1512HHS'],
    '/levoit-lv-h132-air-purifier-review/':['Levoit LV-H132'],
    '/iqair-gc-multigas-review/':['IQAir GC MultiGas'],
    '/the-best-medify-air-purifiers-a-comprehensive-guide/':['Medify MA-40','Medify MA-25'],
}
# These comparison entries have model names but no confirmed product ID.
ROUNDUP_SEARCHES = {
    '/the-10-highest-rated-air-purifiers-on-amazon/': (
        'Levoit LV-H132', 'Coway AP-1512HHS', 'Coway Mighty AP-1512HH',
        'Medify MA-40', 'IQAir HealthPro Plus XE', 'IQAir GC MultiGas XE',
    ),
    '/the-best-5-air-purifiers-in-may-2025/': ('Coway AP-1512HHS',),
}

def search_url(label):
    return 'https://www.amazon.com/s?k=' + quote_plus(label) + '&tag=homemag-20'

SEARCHES = {search_url(name): name for names in (SEARCH_MODELS | ROUNDUP_SEARCHES).values()
            for name in names}

def room_panel():
    picks = ''.join(f'<a href="{catalog.ROUTES[a]}" data-room-area="{area}">{name} · {area} ft²</a>'
        for a,name,_,area,*_ in sorted(catalog.MODELS.values(), key=lambda row:row[3]))
    return publisher.fragment(f"""<section class="guide-tools" id="room-size" data-room-panel>
<h2>What size purifier fits your room?</h2>
<p>For one enclosed room, multiply its volume in cubic feet by 4.8 and divide by 60. A 12 × 15 ft room with an 8 ft ceiling needs about 116 cubic feet per minute (CFM) of clean air for that comparison target.</p>
<div class="room-inputs" data-room-fields hidden>
<label>Length (ft)<input type="number" value="12" min="1" max="200" step="any" required inputmode="decimal"></label>
<label>Width (ft)<input type="number" value="15" min="1" max="200" step="any" required inputmode="decimal"></label>
<label>Height (ft)<input type="number" value="8" min="1" max="100" step="any" required inputmode="decimal"></label></div>
<output aria-live="polite"></output><div data-matches hidden>{picks}</div>
<p>We compare published room ratings using an 8 ft ceiling and adjust for your room volume. This is a sizing estimate for particles. Actual delivery depends on fan speed and layout. See the <a href="https://www.epa.gov/indoor-air-quality-iaq/guide-air-cleaners-home">EPA guide to room air cleaners</a>.</p></section>""")

def filter_panel():
    return publisher.fragment("""<section class="guide-tools" id="filter-cost" data-filter-cost>
<h2>How much will filters cost each year?</h2>
<p>Enter the price of one complete replacement set for your model, the replacement interval from its manual and the number of identical purifiers. Divide a multipack price by the number of complete sets first.</p>
<div class="room-inputs" data-filter-fields hidden>
<label>Set price (USD)<input type="number" min="0.01" max="99999" step="0.01" required inputmode="decimal"></label>
<label>Months per set<input type="number" min="1" max="60" step="any" required inputmode="decimal"></label>
<label>Purifiers<input type="number" value="1" min="1" max="100" step="1" required inputmode="numeric"></label></div>
<output aria-live="polite"></output>
<p>Annual average = set price × 12 ÷ months per set × purifiers. This spreads the cost over the filter’s life. Your actual purchase dates and filter life may vary. Electricity and separately replaced parts are excluded.</p></section>""")

def pathways(doc, path):
    if path == '/blog/':
        doc.h1.string = 'Article archive'
    if path == '/':
        doc.select_one('.hero-lead').string = 'Start with your room dimensions. Compare six purifiers at the same air change rate and check the filter each one needs.'
        panel=doc.select_one('.hero-panel')
        panel.clear()
        panel['aria-label']='Room sizing example'
        panel.append(publisher.fragment(f'<p class="hero-panel-title">How much airflow do you need?</p><p>A 12 × 15 ft bedroom with an 8 ft ceiling needs about 116 CFM for 4.8 air changes per hour.</p><a class="section-link" href="{GUIDE}#room-size">Calculate for your room →</a>'))
    if path == GUIDE:
        # Keep the calculator directly accessible from the first screen of the guide.
        doc.select_one('.article-intro').append(publisher.fragment(' <a href="#room-size">Size your room</a> or <a href="#filter-cost">estimate filter costs</a>'))
        doc.select_one('main .prose').insert(0,room_panel())
        doc.select_one('main .prose').insert(1,filter_panel())
    if path in ROUNDUP_SEARCHES:
        pending = set(ROUNDUP_SEARCHES[path])
        for p in doc.select('.prose > p'):
            subject = re.sub(r'^\d+\. ', '', text(p))
            model = next((name for name in pending if subject.startswith((name+' ', name+'.'))), None)
            if model:
                p.append(publisher.fragment(
                    f' <a href="{escape(search_url(model))}">Search Amazon for {escape(model)}</a>'))
                pending.remove(model)
                continue
            for asin,name,*_ in catalog.MODELS.values():
                if subject.startswith(name+' ') or subject.startswith(name+'.'):
                    p.append(publisher.fragment(f' <a href="{catalog.ROUTES[asin]}">Read the {name} specifications</a> · '
                        f'<a href="https://www.amazon.com/dp/{asin}?tag=homemag-20">See {name} on Amazon</a>'))
                    break
        if pending:
            raise ValueError(f'Check missing model names on {path}: {sorted(pending)}')
    extra = {
        '/hepa-air-purifiers-for-commercial-use/': ('For a single office, compare room purifiers', '/hepa-air-purifiers-for-offices/'),
        '/hepa-air-purifiers-with-activated-carbon-filters/': ('Compare the gas filter packages in the IQAir and Alen ranges', '/iqair-healthpro-plus-vs-alen-breathesmart-75i/'),
        '/what-is-an-ulpa-filter/': ('Compare ULPA and HEPA filtration for your room', '/ulpa-vs-hepa-filter-whats-the-difference/'),
        '/ulpa-vs-hepa-filter-whats-the-difference/': ('Calculate the airflow needed for your room', GUIDE+'#room-size'),
        '/how-often-should-you-change-your-air-purifier-filter/': ('Find replacement filters by model', '/products/#use=filter'),
        '/the-best-medify-air-purifiers-a-comprehensive-guide/': ('How to identify a Medify MA-112 variant', catalog.HELD),
    }
    if path in extra:
        label,href=extra[path]
        doc.select_one('main .prose').append(publisher.fragment(f'<p><a href="{href}">{label}</a></p>'))
    if path in SEARCH_MODELS:
        items = []
        for label in SEARCH_MODELS[path]:
            items.append(f'<a href="{escape(search_url(label))}">Find {escape(label)} on Amazon</a>')
        doc.select_one('main .prose').append(publisher.fragment(
            '<h2>Check current listings</h2><p>These links open Amazon search results. Match the exact model and filter bundle before ordering.</p><p class="buying-path">'+''.join(items)+'</p>'))
    if path in guide_picks.PICKS:
        # Document the specification behind each recommendation alongside the guide's sources.
        heading = doc.select_one('main .prose').find(['h2','h3'], string=re.compile('^Sources?$'))
        sources = heading.find_next_sibling('ul')
        heading.string = 'Sources'
        for key in guide_picks.PICKS[path][1]:
            _, name, _, _, url, *_ = catalog.MODELS[key]
            if not sources.find('a', href=url):
                sources.append(publisher.fragment(
                    f'<li><a href="{escape(url)}">{escape(name)} specifications</a></li>'))
    if doc.select_one('.recommendation-page') and not doc.select_one('.recommendation-products') and path not in guide_picks.EQUIPMENT:
        doc.select_one('.recommendation-page').append(publisher.fragment(
            f'<p class="buying-path"><a href="{GUIDE}#room-size">Estimate room airflow</a><a href="/products/">Compare room purifiers and replacement filters</a></p>'))
    if path=='/404.html':
        doc.main.p.string='This page could not be found. Try the search or browse the buying guides.'

def text(el):
    return ' '.join(el.stripped_strings) if el else ''

def commerce(doc, path):
    for image in list(doc.select('main img[src]')):
        if urlsplit(image['src']).netloc:
            image.decompose()
    for a in list(doc.select('main a[href]')):
        url = urlsplit(a['href'])
        if url.hostname not in ('amzn.to','www.amazon.com','amazon.com'):
            continue
        if a.img:
            a.unwrap()
            continue
        if not text(a):
            a.decompose()
            continue
        if a['href'] in SEARCHES:
            product = 'search-' + re.sub('[^a-z0-9]+','-',SEARCHES[a['href']].lower())
        else:
            match = re.search(r'/(?:dp|gp/product)/([A-Z0-9]{10})\b', url.path)
            product = match[1] if match else SHORT_IDS.get(url.path.strip('/'))
            if not product or product not in catalog.NAMES:
                if re.search(r'Amazon|check (?:exact )?price|buy here|shop now|purchase here|>>>',text(a),re.I):
                    a.decompose()
                else:
                    a.unwrap()
                continue
            a['href'] = f'https://www.amazon.com/dp/{product}?tag=homemag-20'
        a['rel'] = ['sponsored','nofollow','noopener']
        a['target'] = '_blank'
        a['data-offer'] = product
        a['data-position'] = ('home' if path=='/' else 'catalog' if path=='/products/' else
            'detail' if path.startswith('/products/') else 'comparison' if a.find_parent(class_='rec-product-card') else 'article')
    for el in list(doc.select('main figure,main p,main a.image-link')):
        if el.parent and not text(el) and not el.select_one('img,video,iframe,button,input,svg'):
            el.decompose()

@lru_cache(maxsize=None)
def sources(root, src):
    """Reuse local WordPress variants, skipping crops and unrelated ratios."""
    p = root / unquote(src).lstrip('/')
    if p.suffix.lower() not in {'.jpeg','.jpg','.png','.webp','.gif'} or not p.is_file():
        return None
    with Image.open(p) as original:
        w,h = original.size
    matches = {w: p}
    for other in p.parent.glob(p.stem+'-*'):
        if not re.fullmatch(re.escape(p.stem)+r'-\d+x\d+\.(jpg|jpeg|png|webp)(\.webp)?', other.name, re.I):
            continue
        with Image.open(other) as pic:
            a,b = pic.size
        if 125 <= a <= 1280 and abs((a/b)/(w/h)-1)<.02 and (a not in matches or other.stat().st_size < matches[a].stat().st_size):
            matches[a] = other
    return w,h,{k:'/'+quote(str(v.relative_to(root)),safe='/_.-~()') for k,v in sorted(matches.items())}

def images(root,doc):
    for image in doc.select('img[src]'):
        src = image['src']
        if not src.startswith('/assets/'):
            continue
        sizes = sources(root, src)
        if not sizes:
            continue
        w,h,variants = sizes
        image['width'],image['height'] = str(w),str(h)
        small = bool(image.find_parent(class_=['product-card','article-card','related-article-card','rec-product-card']))
        if not small and image.find_parent(class_='featured'):
            image['loading']='eager'
        if len(variants)>1:
            if image.find_parent(class_='model-gallery'):
                small = False
            options = {k:v for k,v in variants.items() if k<= (640 if small else 1280)}
            if not options:
                continue
            image['srcset'] = ', '.join(f'{v} {k}w' for k,v in options.items())
            image['sizes'] = '(max-width: 700px) 140px, 250px' if small else '(max-width: 740px) 90vw, 630px'
            if image.find_parent(class_=['shop-card','comparison-row']):
                image['sizes']='(max-width: 700px) 90vw, 370px'
            image['src'] = options[max(options)]

def summary(doc,path):
    title = text(doc.h1)
    if path == '/':
        return title, doc.select_one('meta[name=description]')['content']
    first = doc.select_one('.article-intro, .recommendation-intro, .spot-intro, .prose p, .articles-hero .section-intro')
    body = text(first).removesuffix(' Use the room calculator') or doc.select_one('meta[name=description]')['content']
    if path == '/products/':
        body='Compare published coverage and features for six air purifiers. Browse the separate equipment and replacement filter directories by name or listing ID.'
    if path.startswith('/products/') and path != '/products/':
        body = title + '. ' + body
    desc = re.sub(r'\s+',' ',body).strip().replace(' .', '.')
    if len(desc)>163:
        desc=desc[:159].rsplit(' ',1)[0].rstrip(' ,.-')+'…'
    return title,desc

def metadata(doc,path,info,updated):
    title,desc = info[path]
    long_title = title
    if len(title) <= 50 and publisher.SITE_NAME not in title:
        long_title = f'{title} | {publisher.SITE_NAME}'
    doc.title.string = long_title
    for el in doc.select('meta[property="og:title"],meta[name="twitter:title"]'):
        el['content'] = long_title
    for el in doc.select('meta[name=description],meta[property="og:description"],meta[name="twitter:description"]'):
        el['content'] = desc
    for el in doc.select('.breadcrumbs [aria-current=page]'):
        el.string = title
    photo = doc.select_one('#pick-blue img') or doc.select_one('main .model-gallery img,main .featured img,main .product-card img,main .article-card img')
    for el in doc.select('meta[property="og:image"],meta[name="twitter:image"]'):
        el['content'] = BASE + (photo['src'] if photo else ICON)
    for el in doc.select('script[type="application/ld+json"]'):
        schema = json.loads(el.string)
        kind = schema['@type']
        if kind == 'ItemList':
            # Avoid stale or hidden product lists. Only describe visible page content.
            el.decompose()
            continue
        if kind == 'Product':
            schema = {'@context':'https://schema.org','@type':'WebPage','url':BASE+path}
            kind='WebPage'
        if kind=='Organization':
            schema.pop('sameAs',None)
        if kind=='BreadcrumbList':
            schema['itemListElement'][-1]['name']=title
        if kind in ('WebPage','Article','CollectionPage','WebSite'):
            schema['description']=desc
            if kind!='WebSite':
                schema['headline' if kind=='Article' else 'name']=title
            if kind=='CollectionPage':
                schema.pop('mainEntity',None)
            if kind=='Article':
                if updated:
                    schema['dateModified']=revision_time(path)
                if photo:
                    schema['image']=BASE+photo['src']
                else:
                    schema.pop('image',None)
        el.string = json.dumps(schema, ensure_ascii=False).replace('<',r'\u003c')

def sync_links(doc,info):
    for a in doc.select('a[href]'):
        u = urlsplit(a['href'])
        if u.netloc not in ('','airpurify.ing') or u.path not in info:
            continue
        title,desc=info[u.path]
        if a.has_attr('data-rec-item') or a.find_parent(class_='use-case-chips'):
            a.string=a.get('data-short',title)
        article=a.find_parent(class_=['article-card','related-article-card'])
        if article:
            if a.img: a.img['alt']=title
            if a.find_parent('h3'): a.string=title
            summary=article.select_one('.article-excerpt, .related-article-copy > p:not(.related-article-meta)')
            if summary: summary.string=desc
            for old in article.select('.article-card-meta span+span'):
                old.decompose()

def publish_xml(root,docs,info,changed):
    listed = {path for path,doc in docs.items() if 'noindex' not in doc.select_one('meta[name=robots]')['content'] and doc.select_one('link[rel=canonical]')['href']==BASE+path}
    urlset = ET.parse(root/'sitemap.xml')
    for el in list(urlset.getroot()):
        url=el.find('{*}loc').text
        path=urlsplit(url).path
        if path not in listed:
            urlset.getroot().remove(el)
        elif path in changed:
            el.find('{*}lastmod').text=revision(path)
    remaining={urlsplit(el.find('{*}loc').text).path for el in urlset.getroot()}
    assert listed==remaining,listed ^ remaining
    ET.register_namespace('','http://www.sitemaps.org/schemas/sitemap/0.9')
    urlset.write(root/'sitemap.xml',xml_declaration=True,encoding='utf-8')
    imgmap=ET.Element('urlset',{'xmlns':'http://www.sitemaps.org/schemas/sitemap/0.9','xmlns:image':'http://www.google.com/schemas/sitemap-image/1.1'})
    for route in sorted(listed):
        photos=sorted({img['src'] for img in docs[route].select('main img[src^="/assets/"]')})
        if photos:
            row=ET.SubElement(imgmap,'url')
            ET.SubElement(row,'loc').text=BASE+route
            for src in photos:
                ET.SubElement(ET.SubElement(row,'image:image'),'image:loc').text=BASE+src
    ET.indent(imgmap)
    ET.ElementTree(imgmap).write(root/'sitemap-images.xml',encoding='utf-8',xml_declaration=True)
    atom='http://www.w3.org/2005/Atom'
    ET.register_namespace('',atom)
    feed=ET.parse(root/'articles/feed.xml')
    for item in feed.findall('{*}entry'):
        path=urlsplit(item.find('{*}id').text).path
        item.find('{*}title').text,item.find('{*}summary').text=info[path]
        if path in changed:
            item.find('{*}updated').text=revision_time(path)
    feed.getroot().find('{*}updated').text=max(e.find('{*}updated').text for e in feed.findall('{*}entry'))
    feed.write(root/'articles/feed.xml',encoding='utf-8',xml_declaration=True)
    index=[]
    for row in json.loads((root/'search-index.json').read_text()):
        path=row['url']
        if path in publisher.REGIONAL or path in catalog.DUPLICATES:
            continue
        title,desc=info[path]
        row.update(title=title,search=' '.join((title,desc,catalog.ASINS.get(path,''))).lower())
        index.append(row)
    (root/'search-index.json').write_text(json.dumps(sorted(index,key=lambda row:row['title'].casefold()),ensure_ascii=False)+'\n')
    return len(listed)

def worker(root,docs):
    allowed = {'/assets/site.js','/assets/styles.css','/robots.txt','/sitemap.xml','/sitemap-images.xml','/search-index.json','/articles/feed.xml',ICON}
    redirects = {s:d for s,d,_ in (line.split() for line in (root/'_redirects').read_text().splitlines() if line.startswith('/') and '*' not in line)}
    redirects.update({'/sitemap_index.xml':'/sitemap.xml','/wp-sitemap.xml':'/sitemap.xml','/favicon.ico':ICON})
    # Coway launch coverage is injected by the separately deployed news Worker.
    allowed.update(src for photos in LAUNCHES.values() for src in photos)
    clicks=defaultdict(set)
    for path,doc in docs.items():
        if path == '/404.html' or path in redirects:
            continue
        allowed.add(path)
        for img in doc.select('img[src]'):
            allowed.add(img['src'])
            for item in img.get('srcset','').split(','):
                if item.strip(): allowed.add(item.split()[0])
        for a in doc.select('a[href^="/assets/"]'):
            allowed.add(a['href'])
        for a in doc.select('a[data-offer]'):
            clicks[path].add(a['data-offer']+'/'+a['data-position'])
    for url in allowed:
        if not url.startswith('/') or '..' in url or not (root / unquote(url).lstrip('/')).exists():
            raise ValueError(f'Unresolved public asset {url}')
    source=(HERE/'edge.mjs').read_text()
    for placeholder,value in [
        ('/* ROUTES */ {}',redirects),('/* ASSETS */ []', sorted(allowed)),
        ('/* OFFERS */ {}',{k:sorted(v)for k,v in clicks.items()}),
        ("/* NOT_FOUND */ ''",str(docs['/404.html'])),
    ]:
        assert source.count(placeholder)==1
        source=source.replace(placeholder,json.dumps(value,ensure_ascii=False,sort_keys=True))
    (root/'_worker.js').write_text(source)
    (root/'wrangler.toml').write_text((HERE/'wrangler.toml').read_text())

def publish(root):
    # Read only pages emitted by the importer. Exclude upload-directory placeholders.
    files={'/'+str(p.parent.relative_to(root)).strip('.').strip('/')+'/':p for p in sorted(root.glob('*/index.html')) if p.parent.name!='assets'}
    files.update({'/'+str(p.parent.relative_to(root))+'/':p for p in sorted(root.glob('product*/*/index.html'))})
    files.update({'/':root/'index.html','/404.html':root/'404.html'})
    docs={path:BeautifulSoup(f.read_text(),'html.parser') for path,f in files.items()}
    catalog.prepare(docs)
    changed={'/','/products/','/recommendations/','/articles/'} | set(publisher.PAGES)
    for path,doc in docs.items():
        before=text(doc.select_one('main .prose'))
        editorial.update_dom(doc,path)
        catalog.update_dom(doc,path)
        pathways(doc,path)
        commerce(doc,path)
        publisher.apply(doc,path)
        storefront.apply(doc,path)
        if path in ('/hepa-air-purifiers-for-commercial-use/', '/hepa-air-purifiers-with-activated-carbon-filters/'):
            results = doc.select_one('.model-results')
            results.insert_after(filter_panel())
            if path.endswith('commercial-use/'):
                doc.select_one('.recommendation-header').append(publisher.fragment("""
<details class="guide-tools" data-supplement>
<summary><strong>Estimate extra airflow for one room</strong></summary>
<p>Use the additional air changes per hour (ACH) specified by your building team after accounting for existing ventilation. The values below are an example, not a workplace standard.</p>
<div class="room-inputs" data-room-fields hidden>
<label>Floor area (ft²)<input type="number" value="600" min="1" max="100000" step="any" required inputmode="decimal"></label>
<label>Ceiling (ft)<input type="number" value="10" min="1" max="100" step="any" required inputmode="decimal"></label>
<label>Extra ACH<input type="number" value="2" min="0" max="60" step="any" required inputmode="decimal"></label></div>
<output aria-live="polite">600 ft² × 10 ft × 2 extra ACH ÷ 60 = 200 CFM.</output>
<p>Compare the result with clean air delivery rates for the same particle and fan setting. Only combine units in the same room. <a href="#filter-cost">Compare annual filter costs</a> for one or more machines.</p>
</details>"""))
            else:
                doc.select_one('.recommendation-header').append(publisher.fragment(
                    '<p><a href="#filter-cost">Compare annual filter costs</a> before choosing a replacement schedule. Ask which carbon layer comes in the box and whether you can replace it separately.</p>'))
        images(root,doc)
        if doc.select_one('.recommendation-page,.review-article') or before!=text(doc.select_one('main .prose')):
            changed.add(path)
        if doc.select_one('.article-tax'):
            doc.select_one('.article-tax').decompose()
        stamp = date.fromisoformat(revision(path)).strftime('%B %d, %Y')
        meta=doc.select_one('.article-meta-line')
        if meta:
            spans=meta.select('span')
            if len(spans)>1:
                spans[1].string=f'{max(1,round(len(text(doc.select_one(".prose")).split())/210))} min read'
            if path in changed:
                meta.append(publisher.fragment(f'<span>Revised {stamp}</span>'))
        elif path in changed and doc.select_one('.content-header p.meta'):
            doc.select_one('.content-header p.meta').string=f'Updated {stamp}'
    info={path:summary(doc,path) for path,doc in docs.items()}
    for path,doc in docs.items():
        metadata(doc,path,info,path in changed)
        sync_links(doc,info)
        ui.update_dom(doc,path)
        files[path].write_text(str(doc).rstrip()+'\n')
    count=publish_xml(root,docs,info,changed)
    css=root/'assets/styles.css'
    css.write_text(ui.update_css(css.read_text())+'\n'+catalog.CSS+(HERE/'publisher.css').read_text()+(HERE/'storefront.css').read_text())
    css.write_text('\n'.join(line.rstrip() for line in css.read_text().splitlines())+'\n')
    js=ui.update_js('')+'\n'+(HERE/'clicks.js').read_text()+'\n'+(HERE/'room.js').read_text()+'\n'+(HERE/'storefront.js').read_text()
    (root/'assets/site.js').write_text(js)
    worker(root,docs)
    return count
