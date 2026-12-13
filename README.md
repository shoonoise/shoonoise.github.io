# Sasha Kushnarev — personal homepage

A small, buildless GitHub Pages site. Plain HTML, CSS, and a little JavaScript for the theme preference and section navigation. The homepage makes no third-party network requests. IBM Plex Mono is hosted locally under its included SIL Open Font License.

## Edit

- `index.html`: introduction, selected projects, highlights, links and metadata.
- `cv/index.html`: separate CV page reproducing the October 9 CV content; update this alongside the PDF.
- `assets/home/style.css`: theme tokens, typography and responsive layout.
- `assets/home/cv.pdf`: downloadable CV.
- `assets/home/theme.js` and `navigation.js`: optional progressive enhancements.

Preview with `python3 -m http.server 8765` and open `http://localhost:8765`.

GitHub Pages serves the root of `master`. Existing blog posts, archives, assets, feed and URLs are retained.
