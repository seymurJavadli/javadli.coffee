'use strict';
/* Blog səhifələrinin dil düyməsi. Seçim ana səhifə ilə ortaqdır. */
{
  const key = 'coffee-archive.language';
  const root = document.documentElement;
  const buttons = document.querySelectorAll('.languages button');
  const show = code => {
    root.lang = code === 'en' ? 'en-GB' : 'az';
    document.title = root.dataset[code + 'Title'];
    document.querySelectorAll('[data-az]').forEach(el => el.setAttribute('aria-label', el.dataset[code]));
    buttons.forEach(button => button.setAttribute('aria-pressed', button.lang === root.lang));
  };
  let code = 'az';
  try { if (localStorage.getItem(key) === 'en') code = 'en'; } catch { /* Storage may be unavailable. */ }
  show(code);
  buttons.forEach(button => button.addEventListener('click', () => {
    const next = button.lang.split('-')[0];
    show(next);
    try { localStorage.setItem(key, next); } catch { /* Session only. */ }
  }));
}
