(() => {
  const header = document.querySelector('.site-header');
  const dropdown = document.querySelector('.nav-dropdown[data-behavior="recommendations"]');
  if (header && dropdown) {
    const trigger = dropdown.querySelector(':scope > a');
    const openMenu = () => {
      dropdown.classList.add('is-open');
      if (trigger) {
        trigger.setAttribute('aria-expanded', 'true');
      }
    };
    const closeMenu = () => {
      dropdown.classList.remove('is-open');
      if (trigger) {
        trigger.setAttribute('aria-expanded', 'false');
      }
    };

    let armed = false;
    const armAndOpen = () => {
      armed = true;
      openMenu();
    };

    if (trigger) {
      trigger.addEventListener('mouseenter', armAndOpen);
      trigger.addEventListener('focus', armAndOpen);
    }
    dropdown.addEventListener('mouseenter', armAndOpen);
    header.addEventListener('mouseenter', () => {
      if (armed) {
        openMenu();
      }
    });

    const maybeClose = (event) => {
      const next = event.relatedTarget;
      if (next && (header.contains(next) || dropdown.contains(next))) {
        return;
      }
      armed = false;
      closeMenu();
    };
    header.addEventListener('mouseleave', maybeClose);
    dropdown.addEventListener('mouseleave', maybeClose);

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') {
        armed = false;
        closeMenu();
      }
    });
    document.addEventListener('click', (event) => {
      if (!dropdown.contains(event.target)) {
        armed = false;
        closeMenu();
      }
    });
  }

  const filterRoots = document.querySelectorAll('[data-rec-filter-root]');
  for (const root of filterRoots) {
    const input = root.querySelector('[data-rec-search]');
    if (!input) {
      continue;
    }
    const items = Array.from(root.querySelectorAll('[data-rec-item]'));
    const groups = Array.from(root.querySelectorAll('[data-rec-group]'));
    const empty = root.querySelector('[data-rec-empty]');
    const applyFilter = () => {
      const query = (input.value || '').trim().toLowerCase();
      let visibleCount = 0;
      for (const item of items) {
        const haystack = (item.getAttribute('data-rec-text') || item.textContent || '').toLowerCase();
        const matches = !query || haystack.includes(query);
        item.hidden = !matches;
        if (matches) {
          visibleCount += 1;
        }
      }
      for (const group of groups) {
        const visibleInGroup = group.querySelectorAll('[data-rec-item]:not([hidden])').length;
        group.hidden = visibleInGroup === 0;
      }
      if (empty) {
        empty.hidden = visibleCount > 0;
      }
    };
    input.addEventListener('input', applyFilter);
    applyFilter();
  }

  const parseFilterValues = (raw) =>
    String(raw || '')
      .split('|')
      .map((value) => value.trim().toLowerCase())
      .filter(Boolean);

  const featuredProductsGrid = document.querySelector('[data-featured-products]');
  if (featuredProductsGrid) {
    const featuredProductCount = 12;
    fetch('/products/', { cache: 'force-cache' })
      .then((response) => {
        if (!response.ok) {
          throw new Error('Unable to load product catalog');
        }
        return response.text();
      })
      .then((catalogHtml) => {
        const catalog = new DOMParser().parseFromString(catalogHtml, 'text/html');
        const products = Array.from(catalog.querySelectorAll('.product-grid [data-product-item]'));
        for (let index = products.length - 1; index > 0; index -= 1) {
          const randomIndex = Math.floor(Math.random() * (index + 1));
          [products[index], products[randomIndex]] = [products[randomIndex], products[index]];
        }
        const featuredProducts = products
          .slice(0, featuredProductCount)
          .map((product) => document.importNode(product, true));
        if (featuredProducts.length) {
          featuredProductsGrid.replaceChildren(...featuredProducts);
        }
      })
      .catch(() => {});
  }

  const productFilterRoots = document.querySelectorAll('[data-product-filter-root]');
  for (const root of productFilterRoots) {
    const searchInput = root.querySelector('[data-product-search]');
    const useCaseSelect = root.querySelector('[data-product-use-case]');
    const roomSelect = root.querySelector('[data-product-room]');
    const featureSelect = root.querySelector('[data-product-feature]');
    const resetButton = root.querySelector('[data-product-reset]');
    const items = Array.from(root.querySelectorAll('[data-product-item]'));
    const empty = root.querySelector('[data-product-empty]');
    const summary = root.querySelector('[data-product-summary]');

    if (!items.length) {
      continue;
    }

    const totalCount = items.length;
    const applyProductFilter = () => {
      const query = (searchInput?.value || '').trim().toLowerCase();
      const useCase = (useCaseSelect?.value || '').trim().toLowerCase();
      const room = (roomSelect?.value || '').trim().toLowerCase();
      const feature = (featureSelect?.value || '').trim().toLowerCase();
      let visibleCount = 0;

      for (const item of items) {
        const haystack = (item.getAttribute('data-product-search') || '').toLowerCase();
        const useCases = parseFilterValues(item.getAttribute('data-product-use-cases'));
        const rooms = parseFilterValues(item.getAttribute('data-product-rooms'));
        const features = parseFilterValues(item.getAttribute('data-product-features'));

        const matchesQuery = !query || haystack.includes(query);
        const matchesUseCase = !useCase || useCases.includes(useCase);
        const matchesRoom = !room || rooms.includes(room);
        const matchesFeature = !feature || features.includes(feature);
        const matches = matchesQuery && matchesUseCase && matchesRoom && matchesFeature;
        item.hidden = !matches;
        if (matches) {
          visibleCount += 1;
        }
      }

      if (empty) {
        empty.hidden = visibleCount > 0;
      }
      if (summary) {
        summary.textContent =
          visibleCount === totalCount
            ? `Showing all ${totalCount} products.`
            : `Showing ${visibleCount} of ${totalCount} products.`;
      }
    };

    for (const control of [searchInput, useCaseSelect, roomSelect, featureSelect]) {
      if (!control) {
        continue;
      }
      const eventName = control.tagName === 'SELECT' ? 'change' : 'input';
      control.addEventListener(eventName, applyProductFilter);
    }

    if (resetButton) {
      resetButton.addEventListener('click', () => {
        if (searchInput) {
          searchInput.value = '';
        }
        if (useCaseSelect) {
          useCaseSelect.value = '';
        }
        if (roomSelect) {
          roomSelect.value = '';
        }
        if (featureSelect) {
          featureSelect.value = '';
        }
        applyProductFilter();
      });
    }

    applyProductFilter();
  }

  const searchBoxes = document.querySelectorAll('[data-site-search]');
  let searchDataPromise = null;
  const loadSearchData = async () => {
    if (!searchDataPromise) {
      searchDataPromise = fetch('/search-index.json', { cache: 'force-cache' })
        .then((response) => (response.ok ? response.json() : []))
        .catch(() => []);
    }
    const data = await searchDataPromise;
    return Array.isArray(data) ? data : [];
  };

  const escapeHtml = (value) =>
    String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');

  for (const box of searchBoxes) {
    const input = box.querySelector('[data-site-search-input]');
    box.addEventListener('submit', (event) => event.preventDefault());
    const results = box.querySelector('[data-site-search-results]');
    if (!input || !results) {
      continue;
    }

    const hideResults = () => {
      results.hidden = true;
      results.innerHTML = '';
      box.classList.remove('has-results');
    };

    const renderNoMatches = () => {
      results.innerHTML = '<p class="search-empty">No matching pages found.</p>';
      results.hidden = false;
      box.classList.add('has-results');
    };

    const renderMatches = (matches) => {
      const html = matches
        .map((match) => {
          const title = escapeHtml(match.title || 'Untitled');
          const type = escapeHtml(match.type || 'Page');
          const url = escapeHtml(match.url || '/');
          return `<a class="search-hit" href="${url}"><span class="search-hit-title">${title}</span><span class="search-hit-meta">${type}</span></a>`;
        })
        .join('');
      results.innerHTML = html;
      results.hidden = false;
      box.classList.add('has-results');
    };

    const runSearch = async () => {
      const rawQuery = (input.value || '').trim().toLowerCase();
      if (rawQuery.length < 2) {
        hideResults();
        return;
      }
      const query = rawQuery
        .replace(/\bheath\b/g, 'health')
        .replace(/\bwi[\s-]?fi\b/g, 'wifi');
      const queryTokens = query.split(/\s+/).filter((token) => token.length > 1);

      const data = await loadSearchData();
      const scored = [];
      for (const item of data) {
        if (typeof item?.url !== 'string' || !/^\/(?:[a-z0-9-]+\/)*$/.test(item.url)) continue;
        const haystack = String(item.search || '').toLowerCase();
        const phraseMatch = haystack.includes(query);
        const tokenMatch = queryTokens.length > 0 && queryTokens.every((token) => haystack.includes(token));
        if (!phraseMatch && !tokenMatch) {
          continue;
        }
        const title = String(item.title || '').toLowerCase();
        let score = 0;
        if (title.startsWith(query)) {
          score += 10;
        } else if (title.includes(query)) {
          score += 6;
        } else {
          score += 2;
        }
        if (phraseMatch) {
          score += 3;
        }
        if (tokenMatch) {
          score += Math.min(4, queryTokens.length);
        }
        scored.push({ score, item });
      }

      scored.sort((a, b) => b.score - a.score);
      const topMatches = scored.slice(0, 8).map((entry) => entry.item);

      if (topMatches.length === 0) {
        renderNoMatches();
        return;
      }
      renderMatches(topMatches);
    };

    input.addEventListener('input', runSearch);
    input.addEventListener('focus', runSearch);
    input.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') {
        hideResults();
        return;
      }
      if (event.key !== 'Enter') {
        return;
      }
      const firstMatch = results.querySelector('.search-hit');
      if (firstMatch) {
        event.preventDefault();
        window.location.assign(firstMatch.getAttribute('href') || '/');
      }
    });

    results.addEventListener('click', () => {
      hideResults();
    });
    document.addEventListener('click', (event) => {
      if (!box.contains(event.target)) {
        hideResults();
      }
    });
  }

  const cardMediaImages = document.querySelectorAll('.article-card img, .product-card img, .rec-product-card img, .related-article-card img');
  for (const img of cardMediaImages) {
    const collapseCardMedia = () => {
      const figure = img.closest('figure');
      if (figure) {
        figure.classList.add('is-empty');
      }
      const card = img.closest('.article-card, .product-card, .rec-product-card, .related-article-card');
      if (card) {
        card.classList.add('no-media');
      }
    };
    img.addEventListener('error', collapseCardMedia);
    if (img.complete && img.naturalWidth === 0) {
      collapseCardMedia();
    }
  }
})();
