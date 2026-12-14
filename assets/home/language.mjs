import { translations } from './translations.mjs?v=be4ba810b5';

const supported = ['en', 'fr', 'ru'];
const baseLanguage = value => String(value || '').trim().toLowerCase().split('-')[0];

export function resolveLanguage({ query, stored, languages = [] } = {}) {
  for (const candidate of [query, stored, ...languages]) {
    const language = baseLanguage(candidate);
    if (supported.includes(language)) return language;
  }
  return 'en';
}

function initializeLanguage() {
  const elements = [...document.querySelectorAll('[data-i18n]')];
  const attributeElements = [...document.querySelectorAll('[data-i18n-aria-label]')];
  const originals = new Map(elements.map(element => [element.dataset.i18n, element.textContent]));
  const buttons = [...document.querySelectorAll('[data-language]')];
  const page = document.body.dataset.page || 'home';
  const originalTitle = document.title;
  const description = document.querySelector('meta[name="description"]');
  const originalDescription = description?.content || '';
  const internalLinks = [...document.querySelectorAll('a[href]')]
    .filter(link => ['/', '/cv/'].includes(link.getAttribute('href')))
    .map(link => ({ link, path: link.getAttribute('href') }));
  const modal = document.querySelector('#language-notice');
  let language = 'en';
  let stored;
  try { stored = localStorage.getItem('homepage-language'); } catch { /* Optional preference storage. */ }

  const translate = (key, fallback = '') => translations[language]?.[key]
    ?? originals.get(key) ?? translations.en[key] ?? fallback;

  const acknowledge = () => {
    if (!modal?.dataset.language) return;
    try { sessionStorage.setItem('language-notice-' + modal.dataset.language, 'seen'); } catch { /* Optional session storage. */ }
  };

  const showNotice = explicit => {
    if (language === 'en' || !modal) return;
    let alreadySeen = false;
    try { alreadySeen = sessionStorage.getItem('language-notice-' + language) === 'seen'; } catch { /* Show the notice when session storage is unavailable. */ }
    if (alreadySeen && !explicit) return;
    modal.dataset.language = language;
    modal.querySelector('#language-notice-title').textContent = translate('noticeTitle');
    modal.querySelector('#language-notice-body').textContent = translate('noticeBody');
    modal.querySelector('#language-notice-continue').textContent = translate('noticeContinue');
    modal.querySelector('#language-notice-english').textContent = translate('noticeEnglish');
    if (!modal.open) modal.showModal();
  };

  const selectLanguage = (next, { explicit = false } = {}) => {
    language = supported.includes(next) ? next : 'en';
    document.documentElement.lang = language;
    for (const element of elements) element.textContent = translate(element.dataset.i18n);
    for (const element of attributeElements) element.setAttribute('aria-label', translate(element.dataset.i18nAriaLabel));
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.language === language));
    for (const { link, path } of internalLinks) link.setAttribute('href', path + '?lang=' + language);
    for (const tooltip of document.querySelectorAll('[data-tooltip-languages]')) {
      const enabled = tooltip.dataset.tooltipLanguages.split(' ').includes(language);
      tooltip.dataset.tooltipEnabled = String(enabled);
      const trigger = tooltip.querySelector('.tip-trigger');
      trigger.tabIndex = enabled ? 0 : -1;
      if (enabled) trigger.setAttribute('aria-describedby', tooltip.querySelector('[role="tooltip"]').id);
      else trigger.removeAttribute('aria-describedby');
    }
    document.title = translate('page.' + page + '.title', originalTitle);
    if (description) description.content = translate('page.' + page + '.description', originalDescription);
    for (const [property, value] of [['og:title', document.title], ['og:description', description?.content || '']]) {
      const meta = document.querySelector('meta[property="' + property + '"]');
      if (meta) meta.content = value;
    }
    if (explicit) {
      try { localStorage.setItem('homepage-language', language); } catch { /* Links also carry the selected language. */ }
      const url = new URL(location.href);
      url.searchParams.set('lang', language);
      history.replaceState(null, '', url);
    }
    dispatchEvent(new CustomEvent('site:languagechange', { detail: { language } }));
    showNotice(explicit);
  };

  window.siteLanguage = { translate };
  for (const button of buttons) button.addEventListener('click', () => selectLanguage(button.dataset.language, { explicit: true }));
  for (const group of document.querySelectorAll('.language-switcher')) group.hidden = false;
  if (modal) {
    modal.addEventListener('close', acknowledge);
    modal.querySelector('#language-notice-continue').addEventListener('click', () => modal.close());
    modal.querySelector('#language-notice-english').addEventListener('click', () => {
      modal.close();
      selectLanguage('en', { explicit: true });
    });
    modal.addEventListener('click', event => {
      const box = modal.getBoundingClientRect();
      if (event.target === modal && (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom)) modal.close();
    });
  }
  const tooltips = document.querySelectorAll('.with-tip');
  for (const tooltip of tooltips) {
    const trigger = tooltip.querySelector('.tip-trigger');
    trigger.addEventListener('click', () => {
      if (trigger.tabIndex < 0) return;
      delete tooltip.dataset.dismissed;
      trigger.focus({ preventScroll: true });
    });
    tooltip.addEventListener('focusin', () => {
      delete tooltip.dataset.dismissed;
    });
    tooltip.addEventListener('pointerenter', event => {
      if (event.pointerType === 'mouse' && !tooltip.matches(':focus-within')) delete tooltip.dataset.dismissed;
    });
  }
  const dismissTooltips = target => {
    for (const tooltip of tooltips) {
      if (!tooltip.contains(target) && tooltip.matches(':hover, :focus-within')) tooltip.dataset.dismissed = 'true';
    }
  };
  document.addEventListener('pointerdown', event => dismissTooltips(event.target), { capture: true });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') dismissTooltips(null);
  });
  selectLanguage(resolveLanguage({
    query: new URLSearchParams(location.search).get('lang'),
    stored,
    languages: navigator.languages?.length ? navigator.languages : [navigator.language],
  }));
}

if (typeof document !== 'undefined') initializeLanguage();
