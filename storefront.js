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
