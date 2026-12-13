(() => {
  const button = document.querySelector('.copy-llm');
  const data = document.querySelector('#llm-copy-data');
  if (!button || !data) return;

  const markdownByLanguage = JSON.parse(data.textContent);
  const status = document.querySelector('#copy-status');
  const dialog = document.querySelector('#copy-markdown-dialog');
  const field = dialog.querySelector('textarea');
  let resetStatus;
  button.hidden = false;

  const translate = (key, fallback) => window.siteLanguage?.translate(key, fallback) || fallback;
  const showManualCopy = (markdown, language) => {
    field.value = markdown;
    field.lang = language;
    status.textContent = '';
    dialog.showModal();
    field.focus();
    field.select();
  };

  button.addEventListener('click', async () => {
    const language = document.documentElement.lang;
    const markdown = markdownByLanguage[language];
    clearTimeout(resetStatus);
    if (!navigator.clipboard?.writeText) return showManualCopy(markdown, language);
    button.disabled = true;
    try {
      await navigator.clipboard.writeText(markdown);
      if (document.documentElement.lang !== language) return;
      status.textContent = translate('copy.success', 'Markdown copied.');
      resetStatus = setTimeout(() => { status.textContent = ''; }, 3000);
    } catch {
      if (document.documentElement.lang === language) showManualCopy(markdown, language);
    } finally {
      button.disabled = false;
    }
  });
  dialog.querySelector('[data-copy-close]').addEventListener('click', () => dialog.close());
  dialog.querySelector('[data-copy-select]').addEventListener('click', () => {
    field.focus();
    field.select();
  });
  addEventListener('site:languagechange', () => { status.textContent = ''; });
})();
