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
  window.siteTheme = {
    get preference() { return preference; },
    setPreference(next) {
      preference = ['light', 'dark'].includes(next) ? next : 'system';
      try {
        if (preference === 'system') localStorage.removeItem('homepage-theme');
        else localStorage.setItem('homepage-theme', preference);
      } catch { /* The selected mode still works for the current page. */ }
      apply();
      dispatchEvent(new Event('site:themechange'));
    },
  };
  system.addEventListener('change', () => {
    if (preference !== 'system') return;
    apply();
    dispatchEvent(new Event('site:themechange'));
  });
  apply();
})();
