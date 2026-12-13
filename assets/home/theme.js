(() => {
  const system = matchMedia('(prefers-color-scheme: dark)');
  let preference = 'system';
  try {
    const saved = localStorage.getItem('homepage-theme');
    if (saved === 'light' || saved === 'dark') preference = saved;
  } catch { /* System preferences still work when storage is disabled. */ }

  const apply = () => {
    document.documentElement.dataset.theme = preference === 'system'
      ? (system.matches ? 'dark' : 'light') : preference;
  };
  let toggle;
  const syncToggle = () => {
    toggle?.setAttribute('aria-pressed', String(document.documentElement.dataset.theme === 'dark'));
  };

  system.addEventListener('change', () => {
    if (preference !== 'system') return;
    apply();
    syncToggle();
  });
  apply();

  document.addEventListener('DOMContentLoaded', () => {
    toggle = document.querySelector('.theme-picker');
    if (!toggle) return;
    syncToggle();
    toggle.hidden = false;
    toggle.addEventListener('click', () => {
      preference = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      try {
        localStorage.setItem('homepage-theme', preference);
      } catch { /* The selected mode still works for the current page. */ }
      apply();
      syncToggle();
    });
  });
})();
