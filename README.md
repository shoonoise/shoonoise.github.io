# Aleksandr Kushnarev — personal homepage

A small, buildless GitHub Pages site. Plain HTML, CSS, and a little JavaScript for the theme preference and section navigation. The homepage makes no third-party network requests. IBM Plex Mono is hosted locally under its included SIL Open Font License.

## Edit

- `index.html`: introduction, selected projects, highlights, links and metadata.
- `cv/index.html`: separate CV page reproducing the October 9 CV content; update this alongside the PDF.
- `assets/home/style.css`: theme tokens, typography and responsive layout.
- `assets/home/cv.pdf`: downloadable CV.
- `assets/home/theme.js` and `navigation.js`: optional progressive enhancements.

Preview with `python3 -m http.server 8765` and open `http://localhost:8765`.

GitHub Pages serves the root of `master`. Existing blog posts, archives, assets, feed and URLs are retained.

## Languages and profile

The new pages support English, French and Russian, including localized pronouns. Language selection uses the URL (`?lang=fr`), an explicit saved choice, then browser preferences. French and Russian show the requested work-language notices; automatic notices are remembered for the current tab session. The original downloadable PDF remains English.

- `assets/home/language.mjs`: detection, switching, notices, and tooltips.
- `assets/home/translations.mjs`: French/Russian copy and shared control labels. English page text is the fallback.
- `index.html`: work preferences, employer projects, personal projects, mentoring and the Next Hop recording.

The name is plain black in the light theme, or light text in the dark theme, while idle. After a 10-second initial pause, a narrow monochrome highlight sweeps left to right over 6 seconds, returns over 6 seconds, then rests for 10 seconds. The highlight appears only during movement; link hovers retain their chrome colors. Link chrome runs on interaction. Both honor reduced-motion preferences. Asset query versions are content hashes to prevent stale cached styling or scripts after publication.

The color theme follows the operating system by default, including changes while the page is open. The theme selector offers System, Light and Dark; an explicit choice is saved, and selecting System removes the override. Without JavaScript, the CSS also follows the system.

## AI-readable static content

GitHub Pages serves `/llms.txt`, `/index.md`, and `/cv/index.md` directly. Both HTML pages advertise their Markdown counterpart and `/llms.txt` and include Schema.org Person JSON-LD. These files improve access to the profile for tools that use them; they do not run an LLM or guarantee discovery by a particular AI service.

English HTML is the source. After editing it, run `python3 scripts/export-profile.py`; use `python3 scripts/export-profile.py --check` to verify the generated Markdown, guide and structured data stay in sync. Translations are in `assets/home/translations.mjs`.

The top-right **Copy for LLM** button copies the English source Markdown for the current page (profile on the homepage, full CV on the CV page). Generated JSON embeds the same Markdown for an immediate clipboard write; no network request or LLM call is needed. A manual selection dialog is available if clipboard access is blocked.
