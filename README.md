# Aleksandr Kushnarev — personal homepage

A small, buildless GitHub Pages site. Plain HTML, CSS, and a little JavaScript for the theme preference and section navigation. The homepage makes no third-party network requests. IBM Plex Mono is hosted locally under its included SIL Open Font License.

## Edit

- `index.html`: introduction, selected projects, highlights, links and metadata.
- `cv/index.html`: separate CV page reproducing the October 9 CV content; update this alongside the PDF.
- `assets/home/style.css`: theme tokens, typography and responsive layout.
- `assets/home/cv.pdf`: downloadable CV.
- `assets/home/theme.js`, `navigation.js`, and `scrolling.js`: optional progressive enhancements.

Preview with `python3 -m http.server 8765` and open `http://localhost:8765`.

Wheel momentum uses [Lenis 1.3.30](https://github.com/darkroomengineering/lenis/releases/tag/v1.3.30), served locally under `assets/home/vendor/` with its MIT license. Touch, keyboard, and reduced-motion scrolling use the browser’s native behavior.

GitHub Pages serves the root of `master`. Existing blog posts, archives, assets, feed and URLs are retained.

## Languages and profile

The new pages support English, French and Russian, including localized pronouns. Language selection uses the URL (`?lang=fr`), an explicit saved choice, then browser preferences. French and Russian show the requested work-language notices; automatic notices are remembered for the current tab session. The original downloadable PDF remains English.

- `assets/home/language.mjs`: detection, switching, notices, and tooltips.
- `assets/home/translations.mjs`: French/Russian copy and shared control labels. English page text is the fallback.
- `index.html`: work preferences, employer projects, personal projects, mentoring and the Next Hop recording.

The name is plain black in the light theme, or light text in the dark theme, while idle. After a 10-second initial pause, two aurora ribbons sweep left to right over 14 seconds, return over 14 seconds, then rest for 10 seconds. The ribbons blend into the idle text color at both ends of the sweep. Link chrome runs on interaction. Both honor reduced-motion preferences. Asset query versions are content hashes to prevent stale cached styling or scripts after publication.

The color theme follows the operating system by default, including changes while the page is open. The theme icon toggles between light and dark and saves the chosen theme. Without JavaScript, the CSS also follows the system.

## AI-readable static content

GitHub Pages serves `/llms.txt`, `/index.md`, and `/cv/index.md` directly. Both HTML pages advertise their Markdown counterpart and `/llms.txt` and include Schema.org Person JSON-LD. These files improve access to the profile for tools that use them; they do not run an LLM or guarantee discovery by a particular AI service.

English HTML is the source. After editing it, run `python3 scripts/export-profile.py`; use `python3 scripts/export-profile.py --check` to verify the generated Markdown, guide and structured data stay in sync. Translations are in `assets/home/translations.mjs`.

The top-right copy button labeled **for LLM** copies Markdown in the selected language (profile on the homepage, full CV on the CV page). The exporter uses the website translations to generate and embed the Markdown for an immediate clipboard write; no network request or LLM call is needed. A manual selection dialog is available if clipboard access is blocked.
