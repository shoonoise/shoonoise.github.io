(() => {
  const button = document.querySelector('.copy-llm');
  const data = document.querySelector('#llm-copy-data');
  if (!button || !data) return;

  const markdown = JSON.parse(data.textContent);
  const status = document.querySelector('#copy-status');
  const dialog = document.querySelector('#copy-markdown-dialog');
  const field = dialog.querySelector('textarea');
  let resetStatus;
  field.value = markdown;
  button.hidden = false;

  const translate = (key, fallback) => window.siteLanguage?.translate(key, fallback) || fallback;
  const showManualCopy = () => {
    status.textContent = '';
    dialog.showModal();
    field.focus();
    field.select();
  };

  button.addEventListener('click', async () => {
    clearTimeout(resetStatus);
    if (!navigator.clipboard?.writeText) return showManualCopy();
    button.disabled = true;
    try {
      await navigator.clipboard.writeText(markdown);
      status.textContent = translate('copy.success', 'English Markdown copied.');
      resetStatus = setTimeout(() => { status.textContent = ''; }, 3000);
    } catch {
      showManualCopy();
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
