// A fragment is client-only; keep just the brief when changing a service's language.
(() => {
  const service = document.querySelector('[data-service-contact-alternate]');
  const link = document.querySelector('[data-header] a.language-toggle');
  const original = link?.getAttribute('href');
  if (!service?.querySelector('#contact[role="region"][tabindex="-1"]') ||
      !original || original !== service.dataset.serviceContactAlternate ||
      link.origin !== location.origin || original.includes('#')) return;

  const brief = original + '#contact';
  const sync = () => {
    const current = link.getAttribute('href');
    if (current !== original && current !== brief) return;
    const next = location.hash === '#contact' ? brief : original;
    if (current !== next) link.setAttribute('href', next);
  };
  sync();
  window.addEventListener('hashchange', sync);
  window.addEventListener('pageshow', sync);
  link.addEventListener('click', sync);
  link.addEventListener('auxclick', sync);
})();
