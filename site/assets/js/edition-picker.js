// Links and native disclosure work without scripts; add light dismissal.
(() => {
  const panel = document.querySelector('[data-edition-picker] details');
  if (!panel) return;
  // The host updates the alternate RU/EN link on the filter button itself.
  // Mirror its sanitized query after that click bubbles up, not tracking params.
  const picker = panel.closest('[data-edition-picker]');
  const current = picker.querySelector('.edition-main[aria-current]');
  const alternate = picker.querySelector('.language-toggle');
  const catalog = document.querySelector('[data-project-catalog]');
  if (catalog && current && alternate) {
    catalog.addEventListener('click', ({ target }) => {
      if (target.closest('[data-filter]')) {
        current.setAttribute('href', current.pathname + alternate.search);
      }
    });
  }
  const closeOutside = ({ target }) => {
    if (panel.open && !panel.contains(target)) panel.open = false;
  };
  document.addEventListener('click', closeOutside);
  document.addEventListener('focusin', closeOutside);
  panel.addEventListener('keydown', (event) => {
    if (panel.open && event.key === 'Escape') {
      event.stopPropagation(); // Leave the mobile navigation open until the next Escape.
      panel.open = false;
      panel.querySelector('summary').focus();
    }
  });
})();
