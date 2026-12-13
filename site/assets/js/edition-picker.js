// Links and native disclosure work without scripts; add light dismissal.
(() => {
  const panel = document.querySelector('[data-edition-picker] details');
  if (!panel) return;
  const closeOutside = ({ target }) => {
    if (panel.open && !panel.contains(target)) panel.open = false;
  };
  document.addEventListener('click', closeOutside);
  document.addEventListener('focusin', closeOutside);
  panel.addEventListener('keydown', (event) => {
    if (panel.open && event.key === 'Escape') {
      panel.open = false;
      panel.querySelector('summary').focus();
    }
  });
})();
