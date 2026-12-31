# Form & Footnotes — Editorial edition

A second, independent version of the Form and Footnotes journal, published at https://aarohim24.github.io/form-and-footnotes-v2/.

The original migration remains available at https://aarohim24.github.io/ishita/.

## Editing and previewing

All 17 pages are generated from source templates and editorial content. The published HTML, CSS, images and JavaScript are committed so GitHub Pages can serve them directly.

- `src/content.py` — writing index, fragments, gallery, architectural studies, archive and editions.
- `src/build.py` — reusable page layouts, navigation, metadata, search index and sitemap.
- `assets/site.css` and `assets/site.js` — visual system and interactive features.
- `assets/images/` — responsive WebP versions of the Wix site's original image files.
- `assets/fonts/` — locally served Gloock, Bodoni Moda, Bricolage Grotesque and Caveat, with their SIL Open Font Licenses.

Build and preview with Python 3.9 or newer, without any third-party dependencies:

```sh
python3 src/build.py
python3 -m http.server 8000
```

Open `http://localhost:8000`. Commit both edited source files and regenerated HTML. GitHub Pages deploys from the root of `main` automatically.

## Editorial details

The public Wix content has been retained, with duplicate essay paragraphs removed. The writing index preserves titles even when no full article was available. Demonstration collections remain labeled, and generic social-media home-page placeholders have been removed. The Gallery, search, fragment filters, study tabs and mobile navigation work without Wix scripts.

The Archive and Club forms prepare a reviewable email draft addressed to the contact email displayed on the original site. Visitors send it themselves and attach photographs in their email app. The Wix CMS, private submission database and unpublished content are separate from the publicly available site and require authorized access for migration.
