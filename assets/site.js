(() => {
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


// Analytics never redirects a visitor, delays a purchase or modifies an Amazon URL.
(() => {
  const key = 'airpurify-counts';
  const blocked = () => navigator.globalPrivacyControl === true || navigator.doNotTrack === '1' || window.doNotTrack === '1';
  const read = () => {
    try {
      const value = localStorage.getItem(key);
      return ['allow','deny'].includes(value) ? value : 'default';
    } catch { return 'deny'; }
  };
  const display = document.querySelector('[data-counts-status]');
  const choices = document.querySelector('[data-counts-options]');
  if (display && choices) {
    const show = () => {
      const mode = read();
      display.textContent = blocked() ? 'Click counts are off because your browser sends a privacy signal.' :
        mode === 'deny' ? 'Click counts are off in this browser.' :
        mode === 'allow' ? 'Click counts are allowed in this browser.' :
        'Default settings apply. Only US visits are eligible for optional click counts.';
      for (const button of choices.querySelectorAll('button')) {
        button.disabled = blocked();
        button.setAttribute('aria-pressed',String(mode === button.value && !blocked()));
      }
    };
    choices.hidden = false;
    show();
    choices.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button || blocked()) return;
      try {
        localStorage.setItem(key, button.value);
        show();
      } catch { display.textContent = 'Your browser blocked saving preferences. Check your browser privacy settings.'; }
    });
    window.addEventListener('storage', show);
  }
  function count(event) {
    if (!event.isTrusted || event.defaultPrevented || blocked()) return;
    if (event.button !== (event.type === 'auxclick' ? 1 : 0)) return;
    const link = event.target.closest('a[data-offer][data-position], #manufacturer-news a[data-news-key]');
    if (!link || link.hostname !== 'www.amazon.com') return;
    const news = link.dataset.newsKey;
    const surface = event.target.closest?.('img, picture') ? 'photo' : 'action';
    const automation = navigator.webdriver === true;
    const choice = read();
    if (choice === 'deny' || (choice !== 'allow' && !document.body.hasAttribute('data-counts-default'))) return;
    const payload = {page:location.pathname, product:news || link.dataset.offer,
      placement:news ? 'announcement' : link.dataset.position, choice, surface, automation};
    fetch('/events/affiliate', {
      method:'POST', credentials:'omit', referrerPolicy:'no-referrer', keepalive:true,
      headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)
    }).catch(() => {});
  }
  document.addEventListener('click',count);
  document.addEventListener('auxclick',count);
})();

(() => {
  const panel = document.querySelector('[data-room-panel]');
  if (!panel) return;
  const [length, width, ceiling] = panel.querySelectorAll('input');
  const output = panel.querySelector('output');
  const list = panel.querySelector('[data-matches]');
  const choices = [...panel.querySelectorAll('[data-room-area]')];
  panel.querySelector('[data-room-fields]').hidden = false;
  function show() {
    list.hidden = true;
    if ([length,width,ceiling].some(field => !field.validity.valid || !(field.valueAsNumber > 0))) {
      output.textContent = 'Enter a length, width and ceiling height in feet within the limits shown.';
      return;
    }
    const area = length.valueAsNumber * width.valueAsNumber;
    const volume = area * ceiling.valueAsNumber;
    const cfm = Math.ceil(volume * 4.8 / 60);
    // Compare the equivalent floor area with an 8 ft ceiling, rounding up.
    const options = choices.filter(link => +link.dataset.roomArea >= Math.ceil(volume / 8)).slice(0,2);
    output.textContent = Math.round(area * 10) / 10 + ' ft² · About ' + cfm + ' CFM for 4.8 air changes per hour. ' +
      (options.length ? 'Start with these models and check the pollutant-specific CADR.' :
        'This exceeds the coverage of the models compared here. Consider a larger unit or compare multiple units.');
    for (const link of choices) link.hidden = !options.includes(link);
    list.hidden = options.length === 0;
  }
  panel.addEventListener('input',show);
  show();
})();

(() => {
  const panel = document.querySelector('[data-filter-cost]');
  if (!panel) return;
  const fields = [...panel.querySelectorAll('input')];
  const output = panel.querySelector('output');
  const usd = new Intl.NumberFormat('en-US', {style: 'currency', currency: 'USD'});
  const show = () => {
    if (fields.some(input => !input.validity.valid || !(input.valueAsNumber > 0))) {
      output.textContent = 'Enter a positive price, 1 to 60 months and a whole number of purifiers (1 to 100).';
      return;
    }
    const [set, months, units] = fields.map(input => input.valueAsNumber);
    const annual = set * 12 * units / months;
    output.textContent = usd.format(annual) + ' per year · ' + usd.format(annual / 12) + ' per month on average';
  };
  panel.querySelector('[data-filter-fields]').hidden = false;
  panel.addEventListener('input', show);
  show();
})();

(() => {
  const panel = document.querySelector('[data-supplement]');
  if (!panel) return;
  const fields = [...panel.querySelectorAll('input')];
  const output = panel.querySelector('output');
  function show() {
    if (fields.some(field => !field.validity.valid || !Number.isFinite(field.valueAsNumber))) {
      output.textContent = 'Enter a positive floor area and ceiling height, and 0 to 60 additional air changes per hour.';
      return;
    }
    const [area, height, changes] = fields.map(field => field.valueAsNumber);
    const cfm = Math.ceil(area * height * changes / 60);
    output.textContent = area + ' ft² × ' + height + ' ft × ' + changes +
      ' extra ACH ÷ 60 → ' + cfm.toLocaleString('en-US') + ' CFM of additional clean air (rounded up).';
  }
  panel.querySelector('[data-room-fields]').hidden = false;
  panel.addEventListener('input', show);
  show();
})();

/* Progressive enhancement. Every product and shopping URL works without JS. */
(() => {
  const selector = document.querySelector('.room-options');
  if (selector) {
    const buttons = Array.from(selector.querySelectorAll('button'));
    const choose = active => {
      for (const button of buttons) {
        const panel = document.getElementById(button.getAttribute('aria-controls'));
        button.setAttribute('aria-pressed', String(active === button));
        panel.hidden = active !== button;
      }
    };
    for (const button of buttons) button.addEventListener('click', () => choose(button));
    choose(selector.querySelector('[aria-pressed="true"]'));
    selector.hidden = false;
    selector.closest('.chooser').classList.add('interactive');
  }

  for (const frame of document.querySelectorAll('[data-gallery]')) {
    const controls = frame.querySelector('.gallery-controls');
    const images = Array.from(frame.querySelectorAll('img'));
    let current = images[0];
    const show = step => {
      const index = (images.indexOf(current) + step + images.length) % images.length;
      current = images[index];
      const media = frame.querySelector('.mn-gallery') || frame;
      media.hidden = !current;
      for (const img of images) img.hidden = img !== current;
      if (controls) {
        controls.hidden = images.length < 2;
        controls.querySelector('span').textContent = (index + 1) + ' / ' + images.length;
      }
      if (!current) {
        frame.parentElement.classList.remove('with-gallery');
        frame.dispatchEvent(new Event('galleryempty', { bubbles:true }));
      }
    };
    for (const img of [...images]) {
      const failed = () => {
        const index = images.indexOf(img);
        if (index < 0) return;
        images.splice(index, 1);
        img.remove();
        if (img === current) current = images[index] || images[0];
        show(0);
      };
      img.addEventListener('error', failed, {once:true});
      if (img.complete && !img.naturalWidth) failed();
    }
    if (!controls) continue;
    controls.addEventListener('click', e => {
      const button = e.target.closest('button');
      if (button) show(Number(button.dataset.step));
    });
    frame.addEventListener('keydown', e => {
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      e.preventDefault();
      show(e.key === 'ArrowLeft' ? -1 : 1);
    });
    show(0);
  }
})();
(() => {
  const toggle = document.querySelector('.filter-toggle');
  if (!toggle) return;
  toggle.hidden = false;
  const expand = state => toggle.setAttribute('aria-expanded', String(state));
  const params = new URLSearchParams(location.hash.slice(1));
  if (['feature','room','use'].some(key => params.has(key))) expand(true);
  toggle.addEventListener('click', () => expand(toggle.getAttribute('aria-expanded') !== 'true'));
})();

// Keep the original shopping links usable when no fresh US offer is available.
if (location.hostname === "airpurify.ing" && document.querySelector('a[href^="https://www.amazon.com/dp/"]')) {
    const prices = document.createElement("script");
    prices.src = "/affiliate-prices.js?page=" + encodeURIComponent(location.pathname);
    prices.referrerPolicy = "no-referrer";
    document.head.append(prices);
}
