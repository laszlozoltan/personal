# WaspBeeScapes – László Zoltán

Personal academic website of László Zoltán (Babeș-Bolyai University, Cluj-Napoca): ecology of solitary wasps and bees.
Live at <https://laszlozoltan.github.io/personal/>. Hungarian, English and Romanian. Served by GitHub Pages from the `main` branch, root folder.

## Structure

| Path | What it is |
|---|---|
| `index.html` | The whole site: styles, texts (`T` object, one block per language) and scripts in one file. Pages are routes such as `#research`, `#team`, `#publications`. Also the Hungarian home page. |
| `hu/`, `en/`, `ro/` | Generated automatically: static copies of `index.html`, one per page and language (e.g. `en/research/index.html`). Each has its own title, description, canonical URL, `hreflang` links and the page text already in the HTML, so search engines can index it without running JavaScript. **Do not edit by hand.** |
| `sitemap.xml` | Generated list of all static addresses with their language alternates. Submit it in Google Search Console. |
| `blog/` | Blog posts as Markdown: `YYYY-MM-DD-slug.hu.md`, `.en.md`, `.ro.md` (first line `# Title`). Pictures in `blog/images/`. See `blog/README.md`. |
| `images/` | Logo, favicon, header, species photos; `images/team/` portraits. |
| `rambling/` | RoseGall Rambling trip diaries, photos, maps and GPX files. |
| `lectures/` | Password-protected course materials, encrypted (PBKDF2-SHA256 → AES-256-GCM). Only encrypted `.enc`/`.bin` files are in the repository; sources and passwords are kept offline. |
| `lib/` | Self-hosted libraries: PDF.js (course viewer), marked (blog Markdown). |
| `stats/` | Visit statistics, updated by a scheduled GitHub Action from GoatCounter. |

## How a change is published

- **Blog post:** upload the three `.md` files to `blog/` and the picture to `blog/images/`. Nothing else needs rebuilding; the blog list is read from the GitHub API.
- **Anything in `index.html`** (texts, menu, pages): upload only `index.html`. The GitHub Action **Build static pages** (`.github/workflows/build-static.yml`) then regenerates `hu/`, `en/`, `ro/`, the prerendered home page and `sitemap.xml` with `.github/scripts/build_static.py` (headless browser) and commits them as "Rebuild static pages". It takes a few minutes; progress and errors are on the repository's **Actions** tab, where it can also be started by hand ("Run workflow").

## Notes

- The publication list loads from the public ORCID API. The last successful list is kept in the visitor's browser; if ORCID cannot be reached, the saved list (with its date) or the static selection is shown with a note.
- Language: `?lang=en` / `?lang=ro`, or the static addresses `/en/…`, `/ro/…`. The choice is remembered in the browser.
- A `robots.txt` only works at the domain root (`laszlozoltan.github.io/robots.txt`), not under `/personal/`, so none is kept here.
