# grsajib.dev

Personal site of Golam Robbanie Sajib, AI engineer. Plain HTML, CSS and JavaScript: no framework, no build step, no third-party requests.

## What is where

| Path | What it is |
| --- | --- |
| `index.html` | The whole site. Edit copy here. |
| `assets/css/site.css` | Styles. Colours, type and spacing are CSS variables at the top; the dark theme overrides the colour variables. |
| `assets/js/site.js` | Theme switch, the Speech / Language / Systems panel, and the selected-work stage (swipe, index, arrows, keys). |
| `assets/js/journey.js` | The journey: a road down the page, a car that drives it as you scroll, and section stops that light up. The car is an original drawing. |
| `assets/js/lenis.min.js` | Lenis 1.3, the smooth-scrolling library (MIT, licence beside it). Off when the visitor asks for reduced motion. |
| `assets/js/tiles.js` | The five result-tile animations, drawn live as SVG. Each scene is a function of time; the page carries a still of each for when motion is off. |
| `assets/fonts/` | GRS Signal (custom, drawn for this site) and Instrument Sans (SIL Open Font License, licence included). |
| `assets/img/` | Portrait and the link-preview image (`og.png`, 1200 by 630). |
| `resume.pdf` | Linked from the About section. Replace the file to update it. |
| `404.html`, `projects.html`, `experience.html`, `education.html`, `contact.html` | Not-found page, and redirects from the old site's pages. |
| `vercel.json` | Security headers Vercel sends with every page. |
| `.vercelignore` | Keeps this README and `tools/` out of the deployed site. |
| `tools/` | Sources for the typeface and the animations. Not needed to run the site. |

## Editing

- **Copy**: change the text in `index.html`. Each project is one `<article class="row">`.
- **A project under NDA**: keep the product name, the client and the stack out of it. Describe the problem, your part and what you can say about the result.
- **Colours**: change the variables in `:root` and `[data-theme="dark"]` in `site.css`. The tile animations take their colours from the list at the top of `tiles.js`.
- **Preview locally**: `python3 -m http.server` in this folder, then open `http://localhost:8000`.

## Going live on grsajib.dev

The site is hosted on Vercel. There is no build step: Vercel serves this folder as it is.

1. In Vercel, create a project from this repository. Its production branch is `main`, so the site goes live when this branch is merged into `main`.
2. In the project's Settings, then Domains, add `grsajib.dev` and `www.grsajib.dev`, and set `www` to redirect to `grsajib.dev`.
3. At the domain registrar, add the records Vercel shows on that page. At the time of writing they are:
   - one `A` record for host `@`: `76.76.21.21`
   - one `CNAME` record for host `www` pointing to `cname.vercel-dns.com`
4. Vercel issues the HTTPS certificate once the records resolve. A `.dev` domain only works over HTTPS.

Leave the registrar's `MX` and `TXT` records alone: they forward mail for `me@grsajib.dev`.

## Behaviour worth knowing

- The theme follows the visitor's system setting until they use the switch; their choice is then remembered on their device.
- The hero panel advances by itself until someone touches it. The tile animations run only while visible.
- With Reduce Motion switched on, nothing moves: the panel stays on Speech and each tile shows its still.
- Without JavaScript the page still reads in full; the three panel views are shown one under another.
- A Content-Security-Policy in each page allows only this site's own files. If you add an outside script, font or image host, add it there too.

## Regenerating the typeface, and exporting the animations as video

The site draws its animations live from `assets/js/tiles.js`. `tools/anim.py` holds the same five scenes for rendering to video, for use outside the site.

```sh
pip install fonttools brotli shapely cairocffi
python3 tools/build_font.py tools/out          # GRSSignal-Regular/Bold .ttf and .woff2
python3 tools/anim.py preview /tmp/stills      # stills per animation, to check a change
python3 tools/anim.py render /tmp/video        # MP4, WebM and animated WebP; needs ffmpeg
```

## Rights

Site content, the GRS Signal typeface and the animations: © Golam Robbanie Sajib, all rights reserved. Instrument Sans is licensed under the SIL Open Font License 1.1.
