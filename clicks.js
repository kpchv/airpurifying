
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
