# varunmurali1.github.io

Personal academic site, built with Jekyll on GitHub Pages (custom lightweight theme, no build step).

## Where things live

| What | File |
| --- | --- |
| Hero, links, research areas, timeline | `_data/profile.yml` |
| FAST group research pages (thrusts, projects, figures, refs) | `_data/research.yml`, figures in `images/research/` |
| News feed (home page shows the latest 5; all at `/news/`) | `_data/news.yml` |
| FAST logo (inline mark; standalone SVG/PNG for slides) | `_includes/fast-logo.html`, `images/fast-logo.svg`, `images/fast-logo-512.png` |
| Bio (home page body) | `_pages/about.md` |
| CV | `_pages/cv.md` |
| Publications (one file per paper) | `_publications/*.md` |
| Styles / scripts | `assets/css/site.css`, `assets/js/site.js` |

## Publications

`.github/workflows/sync_scholar.yml` runs `scripts/sync_scholar.py` weekly. It pulls from
Google Scholar and merges papers by title, so it won't create duplicates. Your hand edits
(title capitalisation, `featured`, `image`, body text) are kept.

Optional front matter you can add by hand to any paper:

```yaml
image: /images/papers/spine.jpg   # thumbnail shown in the list and on the paper page
paperurl: https://...             # link to publisher version
```

To tidy the files without hitting Scholar: `python scripts/sync_scholar.py --offline`.

## Local preview

```bash
bundle install
bundle exec jekyll serve   # http://localhost:4000
```
