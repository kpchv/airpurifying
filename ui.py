"""Static markup and progressive enhancements for Air Purifying's generated templates."""


def update_dom(doc, route: str) -> None:
    """Keep the original navigation and all cards usable before JavaScript loads."""
    main = doc.select_one("main")
    if main and not doc.select_one(".skip-link"):
        main.attrs.setdefault("id", "main-content")
        main["tabindex"] = "-1"
        link = doc.new_tag("a", href="#" + main["id"], attrs={"class": "skip-link"})
        link.string = "Skip to content"
        doc.body.insert(0, link)

    for link in doc.select(".main-nav > a, .nav-dropdown > a"):
        if link.get("href") == route:
            link["aria-current"] = "page"

    dropdown = doc.select_one(".nav-dropdown")
    if dropdown and not dropdown.select_one(".menu-toggle"):
        menu, link = dropdown.select_one(".mega-menu"), dropdown.find("a")
        if menu and link:
            link.attrs.pop("aria-haspopup", None)
            link.attrs.pop("aria-expanded", None)
            menu["hidden"] = ""
            menu["id"] = "recommendation-menu"
            menu["role"] = "region"
            button = doc.new_tag("button", type="button", attrs={
                "class": "menu-toggle", "aria-label": "Recommendation topics",
                "aria-controls": menu["id"], "aria-expanded": "false", "hidden": "",
            })
            menu.insert_before(button)

    # These are inert without the client script. Leave all topic links visible.
    for el in doc.select("[data-site-search], .product-filter-controls, .rec-search-label, [data-rec-search]"):
        el["hidden"] = ""
    for el in doc.select("[data-site-search-input]"):
        el["placeholder"] = "Search site"
    for el in doc.select("[data-rec-search]"):
        el["aria-label"] = "Filter recommendation topics"
        el["placeholder"] = "Try bedroom, allergy or Wi-Fi"
    for el in doc.select("[data-rec-item]"):
        # The WordPress export gives every sibling every other topic's keywords.
        el["data-rec-text"] = el.get_text(" ", strip=True)
    for el in doc.select("[data-product-summary], [data-rec-empty], [data-site-search-results]"):
        el["aria-live"] = "polite"
    for card in doc.select(".product-card, .rec-product-card, .related-article-card, .article-card"):
        if not card.select_one("figure img") and "no-media" not in card.get("class", []):
            card["class"].append("no-media")
        heading = card.select_one("h3")
        if heading:
            for action in card.select("a.btn, a.section-link"):
                label = action.get("aria-label") or action.get_text(" ", strip=True)
                name = heading.get_text(" ", strip=True)
                if name and name not in label:
                    action["aria-label"] = f"{label} — {name}"


def update_css(css: str) -> str:
    """Use a real disclosure button rather than opening a 42-link panel on focus."""
    if "/* Air Purifying navigation and cards */" in css:
        return css
    css = css.replace(".nav-dropdown.is-open .mega-menu,\n.nav-dropdown:focus-within .mega-menu", ".nav-dropdown.is-open .mega-menu")
    css = css.replace(".mega-menu {\n    display: none !important;\n  }", "")
    return css.rstrip() + "\n\n" + UI_CSS


UI_CSS = """/* Air Purifying navigation and cards */
:root { --muted: #4a607d; }
.affiliate-notice { color: var(--muted); }
html { scroll-padding-top: 6rem; }
.skip-link {
  position: absolute;
  z-index: 50;
  top: 0;
  left: 1rem;
  transform: translateY(-110%);
  background: white;
  padding: .65rem 1rem;
}
.skip-link:focus { transform: none; }
body :focus-visible { outline: 3px solid #265ab6; outline-offset: 2px; }
.main-nav > a, .nav-dropdown > a, .mega-links a, .rec-links a, .section-link,
.btn, .use-case-chips a, .article-link, .breadcrumbs a, .search-hit,
.product-filter-select, .rec-search-input {
  min-height: 44px;
}
.main-nav > a, .nav-dropdown > a, .mega-links a, .rec-links a, .section-link,
.btn, .use-case-chips a, .article-link, .breadcrumbs a {
  display: inline-flex;
  align-items: center;
}
.btn { justify-content: center; text-align: center; max-width: 100%; }
button { cursor: pointer; }
.nav-dropdown { display: flex; align-items: center; }
.nav-dropdown > a::after { content: none; }
.menu-toggle {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  padding: 0;
  color: var(--brand);
  background: transparent;
  border: none;
  border-radius: 50%;
}
.menu-toggle:hover, .menu-toggle[aria-expanded="true"], .search-hit:focus-visible {
  background: var(--brand-soft);
}
.menu-toggle::before {
  content: "";
  width: 8px;
  height: 8px;
  border: solid currentColor;
  border-width: 0 2px 2px 0;
  transform: translateY(-2px) rotate(45deg);
}
.menu-toggle[aria-expanded="true"]::before { transform: translateY(2px) rotate(225deg); }
.mega-menu { max-height: min(68vh, 640px); overflow: auto; }
.mega-groups { max-height: none; overflow: visible; grid-template-columns: repeat(auto-fit,minmax(min(100%,230px),1fr)); }
.mega-links, .rec-links { gap: .15rem; }
.mega-links a:hover, .rec-links a:hover { text-decoration: underline; }
.site-search input, .product-filter-select, .product-filter-controls input.rec-search-input {
  width: 100%;
  min-width: 0;
  font-size: 1rem;
}
.rec-search-input::placeholder { color: var(--muted); opacity: 1; }
.hero-links { display: flex; flex-wrap: wrap; gap: .5rem; }
main.shell, .search-hit-title { overflow-wrap: anywhere; }
.rec-product-copy, .related-article-copy, .article-copy, .article-page > *, .review-article > * { min-width: 0; }
.product-grid, .rec-product-grid, .related-article-grid {
  grid-template-columns: repeat(auto-fit,minmax(min(100%,285px),1fr));
}
.product-card h3 { display: block; overflow: visible; -webkit-line-clamp: unset; }
.product-card .btn { font-size: .9rem; }
.product-card.no-media { grid-template-rows: 1fr auto auto; align-items: start; }
.recommendation-page .recommendation-products .rec-product-card.no-media,
.article-card.is-featured.no-media { grid-template-columns: minmax(0,1fr); }
.review-article { grid-template-areas: "crumbs crumbs" "media header" "media body"; }
.review-article > .breadcrumbs, .article-page > .breadcrumbs { grid-area: crumbs; margin: 0; }
.article-page { grid-template-areas: "crumbs crumbs" "header media" "body body" "actions actions"; }
.review-article:not(:has(> .featured:not([hidden]))), .article-page.no-featured {
  grid-template-columns: minmax(0,1fr);
  grid-template-areas: "crumbs" "header" "body" "actions";
}
.review-article .featured { align-self: start; }
@media (max-width: 980px) {
  .article-page {
    grid-template-columns: minmax(0,1fr);
    grid-template-areas: "crumbs" "header" "media" "body" "actions";
  }
}
@media (max-width: 1150px) {
  .main-nav { gap: .5rem; }
  .site-search { width: auto; flex: 1 1 150px; min-width: 135px; max-width: 360px; }
  .site-search .search-results { left: auto; width: min(92vw, 370px); }
}
@media (max-width: 850px) {
  html { scroll-padding-top: .75rem; }
  .site-header { position: static; }
  .topbar {
    display: grid;
    grid-template-columns: auto minmax(0,1fr);
    gap: .2rem .75rem;
    align-items: center;
    padding: .5rem 0;
  }
  .header-tools { display: contents; }
  .brand img { display: block; width: clamp(94px,27vw,140px); }
  .site-search { grid-column: 2; grid-row: 1; width: 100%; max-width: none; position: static; }
  .site-search .search-results { width: 100%; top: 100%; }
  .main-nav {
    grid-column: 1 / -1;
    grid-row: 2;
    justify-content: space-between;
    gap: .2rem;
    font-size: clamp(.8125rem,3.8vw,1rem);
  }
  .main-nav > a[href="/"] { display: none; }
  .nav-dropdown .mega-menu { display: block !important; }
  .nav-dropdown .mega-menu[hidden] { display: none !important; }
  .review-article, .recommendation-page { grid-template-columns: minmax(0,1fr); }
  .review-article { grid-template-areas: "crumbs" "header" "media" "body"; }
  .review-article .featured { max-width: 240px; justify-self: center; }
  .product-filter-reset { font: inherit; }
}
@media (max-width: 520px) {
  .rec-product-card, .recommendation-page .recommendation-products .rec-product-card {
    display: block;
    padding: .8rem;
  }
  .rec-product-card figure, .recommendation-page .recommendation-products .rec-product-card figure {
    float: left;
    width: 76px;
    height: 76px;
    margin: 0 .7rem .4rem 0;
  }
  .rec-product-copy { display: block; }
  .rec-product-copy .rec-product-info { clear: both; padding-top:.35rem; }
  .rec-product-copy p { margin-block: .5rem; }
  .rec-product-copy .btn { width: 100%; }
  .product-card:not(.no-media) { grid-template-columns: 76px minmax(0,1fr); }
  .product-card figure { width: 76px; height: 76px; min-height: 76px; align-self: start; }
  .product-card > p:last-child { grid-column: 1/-1; }
  .product-card .btn { width: 100%; }
}
@media (max-width: 359px) {
  .rec-product-card figure, .recommendation-page .recommendation-products .rec-product-card figure {
    float: none;
    margin: 0 auto .65rem;
  }
}
"""


def update_js(js: str) -> str:
    """Replace the legacy site bundle, including the home-page catalog shuffle."""
    return UI_JS


UI_JS = r"""(() => {
  'use strict';
  // Use one query format everywhere, including model numbers like AP-1512HH.
  const normalize = value => String(value || '').toLowerCase()
    .replace(/\bwi[\s\u2010-\u2015-]*fi\b/g, 'wifi')
    .replace(/\ballerg(?:y|ies)\b/g, 'allergy')
    .replace(/\b(pet|purifier|filter|bedroom|room|article|product)s\b/g, '$1')
    .replace(/\bodours?\b/g, 'odor')
    .replace(/\blow[\s-]+noise\b/g, 'quiet noise')
    .replace(/\bheath\b/g, 'health')
    .replace(/[^a-z0-9]+/g, ' ').trim();

  const matches = (text, query) => {
    if (!query || text.includes(query)) return true;
    const compact = text.replaceAll(' ', '');
    return query.split(' ').every(word =>
      text.includes(word) || (/\d/.test(word) && compact.includes(word))
    );
  };

  const dropdown = document.querySelector('.nav-dropdown');
  const toggle = dropdown?.querySelector('.menu-toggle');
  const menu = dropdown?.querySelector('.mega-menu');
  if (toggle && menu) {
    const expand = open => {
      menu.hidden = !open;
      toggle.setAttribute('aria-expanded', String(open));
      dropdown.classList.toggle('is-open', open);
      if (open) menu.scrollTop = 0;
    };
    toggle.addEventListener('click', () => expand(menu.hidden));
    dropdown.addEventListener('keydown', event => {
      if (event.key === 'Escape' && !menu.hidden) {
        event.preventDefault();
        expand(false);
        toggle.focus();
      }
    });
    for (const type of ['click', 'focusin']) {
      document.addEventListener(type, event => {
        if (!menu.hidden && !dropdown.contains(event.target)) expand(false);
      });
    }
    toggle.hidden = false;
  }

  for (const root of document.querySelectorAll('[data-rec-filter-root]')) {
    const input = root.querySelector('[data-rec-search]');
    if (!input) continue;
    const items = [...root.querySelectorAll('[data-rec-item]')];
    const groups = root.querySelectorAll('[data-rec-group]');
    const empty = root.querySelector('[data-rec-empty]');
    const filter = () => {
      const query = normalize(input.value);
      for (const item of items) item.hidden = !matches(normalize(item.dataset.recText || item.textContent), query);
      for (const group of groups) group.hidden = !group.querySelector('[data-rec-item]:not([hidden])');
      if (empty) empty.hidden = items.some(item => !item.hidden);
    };
    input.addEventListener('input', filter);
    input.hidden = false;
    for (const label of root.querySelectorAll('.rec-search-label')) label.hidden = false;
    filter();
  }

  for (const root of document.querySelectorAll('[data-product-filter-root]')) {
    const controls = root.querySelector('.product-filter-controls');
    if (!controls) continue;
    const fields = {
      q: controls.querySelector('input[data-product-search]'),
      use: controls.querySelector('[data-product-use-case]'),
      room: controls.querySelector('[data-product-room]'),
      feature: controls.querySelector('[data-product-feature]')
    };
    const photos = root.querySelector('[data-with-photos]');
    const empty = root.querySelector('[data-product-empty]');
    const summary = root.querySelector('[data-product-summary]');
    const items = [...root.querySelectorAll('[data-product-item]')].map(card => {
      const tags = {
        use: card.dataset.productUseCases || '',
        room: card.dataset.productRooms || '',
        feature: card.dataset.productFeatures || ''
      };
      const text = normalize([card.querySelector('h3')?.textContent,
        card.dataset.productSearch, ...Object.values(tags)].join(' '));
      return {card, tags, text};
    });
    const grids = root.querySelectorAll('.product-grid');
    const filter = () => {
      const query = normalize(fields.q?.value);
      let count = 0;
      for (const {card, tags, text} of items) {
        card.hidden = (photos?.checked && !card.querySelector('[data-gallery] img')) ||
          !matches(text, query) || Object.entries(tags).some(([key, tags]) => {
          const value = fields[key]?.value;
          return value && !tags.split('|').includes(value);
        });
        if (!card.hidden) count++;
      }
      for (const grid of grids) {
        if (grid.classList.contains('shop-list')) {
          grid.classList.toggle('shop-grid', !!photos?.checked);
          grid.classList.toggle('photo-results', !!photos?.checked);
        }
        grid.hidden = !grid.querySelector('[data-product-item]:not([hidden])');
        const heading = grid.previousElementSibling;
        if (heading?.matches('[data-product-heading]')) heading.hidden = grid.hidden;
      }
      if (empty) empty.hidden = count > 0;
      if (summary) summary.textContent = `Showing ${count} of ${items.length} products.`;
    };

    // Fragments survive a reload or a trip to a detail page without sending
    // filter terms to the server.
    const restore = () => {
      const params = new URLSearchParams(location.hash.slice(1));
      if (photos) photos.checked = params.get('photos') === '1';
      for (const [key, field] of Object.entries(fields)) {
        if (!field) continue;
        field.value = params.get(key) || '';
        if (field.tagName === 'SELECT' && field.selectedIndex < 0) field.selectedIndex = 0;
      }
      filter();
    };
    const change = () => {
      filter();
      const params = new URLSearchParams();
      if (photos?.checked) params.set('photos', '1');
      for (const [key, field] of Object.entries(fields)) {
        if (field?.value.trim()) params.set(key, field.value.trim());
      }
      const url = new URL(location.href);
      url.hash = params.toString();
      if (url.href !== location.href) history.replaceState(history.state, '', url.href);
    };
    for (const field of Object.values(fields)) {
      if (field) field.addEventListener(field.tagName === 'SELECT' ? 'change' : 'input', change);
    }
    if (photos) {
      photos.addEventListener('change', change);
      photos.closest('label').hidden = false;
      root.addEventListener('galleryempty', filter);
    }
    const reset = () => {
      if (photos) photos.checked = false;
      for (const field of Object.values(fields)) if (field) field.value = '';
      change();
      fields.q?.focus({preventScroll:true});
      controls.scrollIntoView({block:'nearest',behavior:'instant'});
    };
    root.querySelectorAll('[data-product-reset],[data-clear-all]').forEach(button => button.addEventListener('click', reset));
    window.addEventListener('hashchange', restore);
    restore();
    controls.hidden = false;
  }

  const search = document.querySelector('[data-site-search]');
  if (search) {
    const input = search.querySelector('[data-site-search-input]');
    const results = search.querySelector('[data-site-search-results]');
    let index;
    let generation = 0;
    const close = () => {
      generation++;
      results.hidden = true;
      results.replaceChildren();
    };
    const message = text => {
      const p = document.createElement('p');
      p.className = 'search-empty';
      p.textContent = text;
      results.append(p);
    };
    const run = async () => {
      close();
      const query = normalize(input.value);
      if (query.length < 2) return;
      const request = generation;
      try {
        index ??= fetch('/search-index.json').then(response => {
          if (!response.ok) throw new Error('Search unavailable');
          return response.json();
        });
        const pages = await index;
        if (request !== generation) return;
        const hits = [];
        for (const page of pages) {
          if (typeof page?.url !== 'string' || !/^\/(?:[a-z0-9-]+\/)*$/.test(page.url)) continue;
          const title = normalize(page.title);
          // Older topic entries include irrelevant terms from the whole group.
          const topic = page.url.startsWith('/hepa-air-purifiers-');
          const text = topic ? title : title + ' ' + normalize(page.search);
          if (!matches(text, query)) continue;
          const score = (title === query ? 12 : title.startsWith(query) ? 9 :
            title.includes(query) ? 7 : matches(title, query) ? 5 : 1) + (topic ? 2 : 0);
          hits.push({page, score});
        }
        hits.sort((a, b) => b.score - a.score);
        for (const {page} of hits.slice(0, 8)) {
          const link = document.createElement('a');
          link.className = 'search-hit';
          link.href = page.url;
          for (const [key, value] of [['title', page.title], ['meta', page.type]]) {
            const span = document.createElement('span');
            span.className = 'search-hit-' + key;
            span.textContent = value;
            link.append(span);
          }
          results.append(link);
        }
        if (!hits.length) message('No matching pages. Try a model number, room or feature.');
      } catch {
        index = null;
        if (request !== generation) return;
        message('Search is unavailable. Use Products, Recommendations or Articles above.');
      }
      results.hidden = false;
      results.scrollTop = 0;
    };
    search.addEventListener('submit', event => {
      event.preventDefault();
      results.querySelector('a')?.click();
    });
    input.addEventListener('input', run);
    input.addEventListener('focus', run);
    search.addEventListener('keydown', event => {
      if (event.key === 'Escape') {
        event.preventDefault();
        input.focus();
        close();
      } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault();
        const item = event.target.closest('a');
        const next = event.key === 'ArrowDown'
          ? (item ? item.nextElementSibling : results.querySelector('a'))
          : item?.previousElementSibling;
        (next || input).focus();
      }
    });
    for (const type of ['click', 'focusin']) {
      document.addEventListener(type, event => {
        if (!search.contains(event.target)) close();
      });
    }
    search.hidden = false;
  }

  for (const img of document.querySelectorAll('main img')) {
    if (img.closest('[data-gallery]')) continue;
    const unavailable = () => {
      const card = img.closest('.product-card, .rec-product-card, .article-card, .related-article-card');
      const figure = img.closest('figure');
      if (card && figure) card.classList.add('no-media');
      if (figure?.matches('.featured')) figure.closest('.article-page')?.classList.add('no-featured');
      if (figure && (card || figure.matches('.featured'))) figure.hidden = true;
      else (img.closest('a.image-link') || img).hidden = true;
    };
    img.addEventListener('error', unavailable, {once: true});
    if (img.complete && !img.naturalWidth) unavailable();
  }
})();
"""
