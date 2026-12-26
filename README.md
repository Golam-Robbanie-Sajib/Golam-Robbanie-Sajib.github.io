# grsajib.dev

Personal site of Golam Robbanie Sajib, AI engineer. Plain HTML, CSS and JavaScript: no framework, no build step, no third-party requests.

## What is where

| Path | What it is |
| --- | --- |
| `index.html` | The whole site. Edit copy here. |
| `assets/css/site.css` | Styles. Colours, type and spacing are CSS variables at the top; the dark theme overrides the colour variables. |
| `assets/js/site.js` | Theme switch, the Speech / Language / Systems panel, and play-when-visible for the tile videos. |
| `assets/fonts/` | GRS Signal (custom, drawn for this site) and Instrument Sans (SIL Open Font License, licence included). |
| `assets/video/` | The five result-tile loops as WebM and MP4, each with a poster frame. |
| `assets/img/` | Portrait and the link-preview image (`og.png`, 1200 by 630). |
| `resume.pdf` | Linked from the About section. Replace the file to update it. |
| `404.html`, `projects.html`, `experience.html`, `education.html`, `contact.html` | Not-found page, and redirects from the old site's pages. |
| `CNAME` | Tells GitHub Pages the site lives at `grsajib.dev`. |
| `tools/` | Sources for the typeface and the animations. Not needed to run the site. |

## Editing

- **Copy**: change the text in `index.html`. Each project is one `<article class="row">`.
- **A project under NDA**: keep the product name, the client and the stack out of it. Describe the problem, your part and what you can say about the result.
- **Colours**: change the variables in `:root` and `[data-theme="dark"]` in `site.css`. The tile videos have their colours baked in, so re-render them if the palette changes.
- **Preview locally**: `python3 -m http.server` in this folder, then open `http://localhost:8000`.

## Going live on grsajib.dev

Do these in order, so the site is never unreachable.

1. At the domain registrar, add DNS records for `grsajib.dev`:
   - four `A` records for host `@`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - one `CNAME` record for host `www` pointing to `golam-robbanie-sajib.github.io`
2. Wait until `grsajib.dev` resolves to those addresses.
3. Merge this branch into `main`. The `CNAME` file sets the custom domain.
4. In the repository, open Settings, then Pages. Check that the custom domain reads `grsajib.dev`, wait for the certificate, and tick **Enforce HTTPS**. A `.dev` domain only works over HTTPS.

## Behaviour worth knowing

- The theme follows the visitor's system setting until they use the switch; their choice is then remembered on their device.
- The hero panel advances by itself until someone touches it. The tile videos play only while visible.
- With Reduce Motion switched on, nothing moves: the panel stays on Speech and the videos show their poster frame.
- Without JavaScript the page still reads in full; the three panel views are shown one under another.
- A Content-Security-Policy in each page allows only this site's own files. If you add an outside script, font or image host, add it there too.

## Regenerating the typeface and the animations

```sh
pip install fonttools brotli shapely cairocffi
python3 tools/build_font.py tools/out          # GRSSignal-Regular/Bold .ttf and .woff2
python3 tools/anim.py preview /tmp/stills      # three stills per animation, to check a change
python3 tools/anim.py render assets/video      # needs ffmpeg
```

## Rights

Site content, the GRS Signal typeface and the animations: © Golam Robbanie Sajib, all rights reserved. Instrument Sans is licensed under the SIL Open Font License 1.1.
