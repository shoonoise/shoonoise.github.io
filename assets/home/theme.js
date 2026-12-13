(() => {
  try {
    const saved = localStorage.getItem('homepage-theme');
    if (saved === 'light' || saved === 'dark') document.documentElement.dataset.theme = saved;
  } catch { /* The page works with browser storage disabled. */ }
})();
