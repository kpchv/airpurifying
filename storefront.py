"""Generate photo-led model comparisons with working links before JS loads."""
import re
from copy import deepcopy
from html import escape
from urllib.parse import parse_qs, urlsplit

from bs4 import BeautifulSoup
import catalog
import guide_picks
from product_photos import CAPTIONS, CLOROX, KENMORE, PHOTOS, SEARCH_PHOTOS


def html(markup):
    return BeautifulSoup(markup, "html.parser").find()


def remove(parent, selector):
    for el in parent.select(selector):
        el.decompose()


def name_for(link):
    offer = link['data-offer']
    if offer.startswith('search-'):
        return parse_qs(urlsplit(link['href']).query)['k'][0]
    return catalog.NAMES[offer]


def photo_link(link):
    """Clone the already qualified and tagged destination. Controls stay outside."""
    target = deepcopy(link)
    target.clear()
    target['class'] = ['photo-link']
    target['data-photo-link'] = ''
    # Keep the image description available alongside the destination.
    target.attrs.pop('aria-label', None)
    destination = 'Amazon search' if link['data-offer'].startswith('search-') else 'Amazon'
    target.append(html(f'<span class="photo-action">View price on {destination} in a new tab. </span>'))
    return target


def gallery(link, hero=False, eager=False):
    key = link['data-offer']
    name = escape(name_for(link))
    photos = PHOTOS.get(key) or SEARCH_PHOTOS.get(key)
    if not photos:
        return None
    photos = list(photos)
    if hero and key == 'B0BN2MGV5H':
        photos.insert(0, photos.pop(1))
    frame = html(f'<figure class="model-gallery" data-gallery aria-label="{name} photos"></figure>')
    dest = photo_link(link)
    frame.append(dest)
    for i, url in enumerate(photos):
        view = ' class="room-photo"' if 'Blue211i-Gallery' in url or 'Blue211i-Body' in url else ''
        loading = 'eager' if not i and eager else 'lazy'
        alt = escape(CAPTIONS.get(url, name_for(link) + (f', view {i+1} of {len(photos)}' if len(photos)>1 else '')))
        dest.append(html(f'<img src="{escape(url)}" data-asin="{key}" alt="{alt}" '
                         f'decoding="async" loading="{loading}"{view}{" hidden" if i else ""}>'))
    if len(photos) > 1:
        frame.append(html(f"""<div class="gallery-controls" hidden>
          <button type="button" aria-label="Previous photo of {name}" data-step="-1">‹</button>
          <span aria-live="polite" aria-atomic="true">1 / {len(photos)}</span>
          <button type="button" aria-label="Next photo of {name}" data-step="1">›</button>
        </div>"""))
    if photos[0].startswith('/assets/models/coway-'):
        frame.append(html('<figcaption>Photo by Coway</figcaption>'))
    if key in CLOROX:
        frame['class'].append('clorox')
        frame.append(html('<figcaption>Clorox Home Appliances</figcaption>'))
    if key == KENMORE['asin']:
        frame['class'].append('kenmore')
        frame.append(html('<figcaption>Kenmore · 2023</figcaption>'))
    return frame


def action(link):
    name = name_for(link)
    search = link['data-offer'].startswith('search-')
    destination = 'in Amazon search results' if search else 'on Amazon'
    link.clear()
    link['class'] = ['btn','shop-button']
    link['aria-label'] = f'View price {destination} for {name} (opens a new tab)'
    caption = 'View on Amazon · search results' if search else 'View on Amazon'
    link.append(html('<span class="price-face">View price</span>'))
    link.append(html(f'<small>{caption}</small>'))
    return link.extract()


def area(key):
    size = catalog.MODELS[catalog.BY_ID[key]][3]
    return html(f'<p class="capacity"><strong>{size} ft²</strong> at 4.8 air changes per hour</p>')


def add_photo(card, link, **opts):
    photo = gallery(link, **opts)
    if photo:
        card.insert(0, photo)
        card['class'].append('with-gallery')
        if 'no-media' in card['class']:
            card['class'].remove('no-media')
    return photo


def home(doc):
    hero = html("""<section class="chooser" aria-label="Find an air purifier">
      <div class="chooser-head">
        <h1>Find an air purifier for your room</h1>
        <div class="room-options" role="group" aria-label="Choose a room size" hidden></div>
      </div>
    </section>""")
    cards = {a['data-offer']:a for a in doc.select('.home-products a[data-offer]')}
    for code, size in [('core','Small'),('vital','Medium'),('blue','Large')]:
        key, name, _, feet, _, advice, *_ = catalog.MODELS[code]
        hero.select_one('.room-options').append(html(
            f'<button type="button" aria-pressed="{str(code=="blue").lower()}" aria-controls="pick-{code}">'
            f'{size}<span>Up to {feet} ft²</span></button>'))
        panel = html(f"""<article id="pick-{code}" class="room-pick">
          <div class="pick-info">
            <h2><a href="{catalog.ROUTES[key]}">{escape(name)}</a></h2>
            <p class="pick-note">{escape(advice.split('. ')[0])}.</p>
            <div class="shop-actions"><a class="detail-link" href="{catalog.ROUTES[key]}">Model details</a></div>
          </div></article>""")
        link = action(cards[key])
        panel.h2.insert_after(area(key))
        panel.select_one('.shop-actions').insert(0, link)
        add_photo(panel, link, hero=True, eager=code=='blue')
        hero.append(panel)
    hero.append(html("""<div class="chooser-more"><a href="/products/">Compare all models →</a>
      <a href="/air-purifier-buying-guide/#room-size">Room calculator</a></div>"""))
    doc.select_one('.hero-home').replace_with(hero)
    remove(doc, '.home-products, .home-latest .section-intro')
    use = doc.select_one('.home-use-cases')
    use.h2.string = 'Shop by need'
    # Keep useful deep links in the HTML without a wall of category chips.
    chips = use.select_one(".use-case-chips")
    chips.clear()
    key_topics = {'bedrooms':'Bedrooms','pets':'Pets','allergies':'Allergies','dust':'Dust',
                  'smoke':'Smoke','large-rooms':'Large rooms','small-rooms':'Small rooms'}
    for slug, title in key_topics.items():
        chips.append(html(f'<a href="/hepa-air-purifiers-for-{slug}/" data-short="{title}">{title}</a>'))
    for card in doc.select('.home-latest .article-card')[3:]:
        card.decompose()


def model_card(card, link, compact=False, eager=False, note=None):
    key = link['data-offer']
    title = card.h3.extract()
    button = action(link)
    card.clear()
    card['class'] = ['shop-card', 'row-card' if compact else 'feature-card',
                     'product-card' if card.has_attr('data-product-item') else 'rec-product-card']
    add_photo(card, button, eager=eager)
    info = html('<div class="shop-copy"></div>')
    info.append(title)
    if key in catalog.BY_ID:
        info.append(area(key))
        line = note or catalog.MODELS[catalog.BY_ID[key]][5].split('. ')[0] + '.'
        info.append(html(f'<p class="pick-note">{escape(line)}</p>'))
    card.append(info)
    card.append(button)


def directory(doc):
    root = doc.select_one('[data-product-filter-root]')
    root.find_previous_sibling('p').decompose()
    search = root.select_one('.is-search')
    search.find('input')['placeholder'] = 'Brand, model or ID'
    search.insert_after(html('<button hidden type="button" class="filter-toggle" aria-expanded="false">Filters</button>'))
    root.select_one('[data-product-heading]').string = 'Compare room coverage'
    summary = root.select_one('[data-product-summary]')
    bar = html('''<div class="catalog-display">
      <label class="photo-choice" hidden><input type="checkbox" data-with-photos> With photos</label>
    </div>''')
    summary.insert_before(bar)
    bar.append(summary.extract())
    empty = root.select_one('[data-product-empty]')
    empty.string = 'No products match these filters. '
    empty.append(html('<button type="button" class="reset-inline" data-clear-all>Show all products</button>'))
    for i, grid in enumerate(doc.select('.product-grid')):
        grid['class'].append('shop-list' if i else 'shop-grid')
        for j, card in enumerate(grid.select('.product-card')):
            model_card(card, card.select_one('a[data-offer]'), compact=bool(i), eager=i==0 and j<3)


def detail(doc, link):
    article = doc.select_one('.review-article')
    prose = article.select_one('.prose')
    heading = article.select_one('.content-header')
    remove(article, 'figure.featured')
    key = link['data-offer']
    panel = html('<section class="product-spotlight"><div class="spot-info"></div></section>')
    heading.insert_before(panel)
    info = panel.div
    info.append(heading.extract())
    if key in catalog.BY_ID:
        info.append(area(key))
    intro = prose.p
    intro['class'] = ['spot-intro']
    info.append(intro.extract())
    old = link.parent
    info.append(action(link))
    old.decompose()
    add_photo(panel, link, eager=True)
    for h in list(prose.find_all('h2', recursive=False)):
        disclosure = html('<details class="spec-panel"><summary></summary></details>')
        disclosure.summary.string = h.get_text(strip=True)
        h.insert_before(disclosure)
        while h.find_next_sibling() and h.find_next_sibling().name == 'p':
            p = h.find_next_sibling()
            if p.get_text(strip=True).startswith('Compare with'):
                break
            disclosure.append(p.extract())
        h.decompose()
    if not prose.get_text(strip=True):
        prose.decompose()


def roundups(doc):
    for i, link in enumerate(doc.select('.prose a[data-offer]')):
        row = link.parent
        name = name_for(link)
        key = link['data-offer']
        button = action(link)
        box = html('<div class="model-card comparison-row"><div class="round-copy"></div></div>')
        row.insert_before(box)
        # Keep the original editorial paragraphs and internal specification paths.
        if key in catalog.BY_ID:
            internal = row.find('a', href=catalog.ROUTES[key])
            if internal:
                internal.decompose()
            heading = f'<a href="{catalog.ROUTES[key]}">{escape(name)}</a>'
        else:
            heading = escape(name)
        box.div.append(html(f'<h3>{heading}</h3>'))
        if row.contents and isinstance(row.contents[0], str):
            text = re.sub(r'^\d+\. ', '', str(row.contents[0]))
            if text.startswith(name+'. '):
                row.contents[0].replace_with(text[len(name)+2:])
        if row.contents and isinstance(row.contents[-1], str):
            row.contents[-1].replace_with(str(row.contents[-1]).rstrip(' ·'))
        box.div.append(row.extract())
        box.div.append(button)
        add_photo(box, button, eager=i==0)


def article(doc, path):
    rec = doc.select_one('.rec-product-grid')
    search = doc.select_one('.buying-path a[data-offer]')
    if not rec and not search:
        if doc.select_one('.prose a[data-offer]'):
            remove(doc, 'figure.featured')
            roundups(doc)
        return
    remove(doc, 'figure.featured, .recommendation-links')
    header = doc.select_one('.content-header')
    if rec:
        topic = guide_picks.PICKS.get(path)
        for i, card in enumerate(rec.select('.rec-product-card')):
            link = card.select_one('a[data-offer]')
            note = topic[1][catalog.BY_ID[link['data-offer']]] if topic else None
            model_card(card, link, eager=i==0, note=note)
        section = rec.parent
        remove(section, '.section-head,.section-intro')
    else:
        section = html('<section class="model-results"><div class="rec-product-grid"></div></section>')
        rec = section.div
        parent = search.parent
        for i, link in enumerate(parent.select('a[data-offer]')):
            card = html(f'<article class="rec-product-card"><h3>{escape(name_for(link))}</h3></article>')
            model_card(card, link, eager=i==0)
            rec.append(card)
        note = parent.find_previous_sibling('p')
        note.find_previous_sibling('h2').decompose()
        note['class'] = ['match-note']
        note.string = 'Check the exact model and filter bundle before ordering.'
        section.append(note.extract())
        parent.decompose()
    section['class'] = ['model-results']
    rec['class'] = ['shop-grid','count-'+str(len(rec.select('.shop-card')))]
    if len(rec.select('.shop-card')) == 1 and header.select_one('.article-intro') and path not in guide_picks.PICKS:
        # The article title already identifies the product. Place the intro
        # alongside the photograph, ahead of the visible shopping action.
        card = rec.select_one('.shop-card')
        card.select_one('.shop-copy').insert(0, header.select_one('.article-intro').extract())
        if search:
            card.h3.decompose()
        else:
            card.h3.name = 'p'
            card.select_one('a[href^="/"]').string = 'Model specifications'
            remove(card, '.pick-note')
        section['class'].append('review-focus')
        meta = header.select_one('.article-meta-line')
        if meta:
            section.append(meta.extract())
    if path != '/air-purifier-buying-guide/':
        header.insert_after(section.extract())


def equipment(doc, path):
    """Keep specialist equipment separate from the residential shopping links."""
    title, items = guide_picks.EQUIPMENT[path]
    remove(doc, 'figure.featured, .recommendation-links')
    section = html(f'<section class="model-results" aria-labelledby="model-choices">'
                   f'<h2 id="model-choices">{escape(title)}</h2>'
                   f'<div class="shop-grid count-{len(items)}"></div></section>')
    for model, note, url in items:
        section.div.append(html(
            f'<article class="shop-card rec-product-card"><div class="shop-copy">'
            f'<h3>{escape(model)}</h3><p class="pick-note">{escape(note)}</p></div>'
            f'<a class="section-link" href="{escape(url)}" aria-label="{escape(model)} specifications">'
            'Manufacturer specifications →</a></article>'))
    doc.select_one('.content-header').insert_after(section)


def apply(doc, path):
    for tag, attr in [('link[rel=stylesheet]', 'href'), ('script[src="/assets/site.js"]','src')]:
        for el in doc.select(tag):
            if el[attr].startswith('/assets/'):
                el[attr] += '?v=buyer1' if attr == 'src' else '?v=gallery3'
    if path in guide_picks.EQUIPMENT:
        equipment(doc, path)
        return
    if not doc.select_one('a[data-offer]'):
        return
    doc.body['class'].append('with-offers')
    notice = doc.select_one('.affiliate-notice')
    notice.replace_with(html('<p class="affiliate-notice">As an Amazon Associate I earn from qualifying purchases. '
                             '<a href="/disclaimer/">Disclosure</a></p>'))
    if path == '/':
        home(doc)
    elif path == '/products/':
        directory(doc)
    elif doc.select_one('.review-article'):
        detail(doc,doc.select_one('a[data-offer]'))
    else:
        article(doc, path)
