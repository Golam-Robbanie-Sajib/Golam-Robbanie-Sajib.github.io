# grsajib.dev

Personal site of Golam Robbanie Sajib, AI engineer. A manga that wakes into anime as you scroll. Plain HTML, CSS and JavaScript: no framework, no build step on the host, no third-party requests.

## What is where

| Path | What it is |
| --- | --- |
| `index.html` | The whole site. All text is here. |
| `assets/m1/site.css` | Styles. Colours and spacing are variables at the top. |
| `assets/m1/wake.js` | The drawing engine: paints each panel as ink and dots, then lets the dots swell into colour. WebGL, a few surfaces shared by all scenes. |
| `assets/m1/page.js` | Smooth scrolling (Lenis, MIT), scene loading, captions, speech bubbles, menu, the approve button, and the scene settings. |
| `assets/m1/d-*.avif`, `p-*.avif` | The drawings for computers (`d`) and phones (`p`). `map-d.js` and `map-p.js` say where each one sits. |
| `assets/m1/base-*.webp` | The first picture of every panel, shown before the engine starts and when it cannot run. |
| `assets/fonts/` | GRS Signal (drawn for this site) and Atkinson Hyperlegible Next (SIL Open Font License). |
| `resume.pdf` | Replace the file to update the résumé. |
| `vercel.json`, `.vercelignore` | Security and cache headers, and what stays out of the deployed site. |
| `tools/manga/` | How the scenes were modelled, lit, inked, packed and built. Not needed to run the site. |
| `assets/css`, `assets/js`, `assets/img/scene`, other `tools/` | The previous version of the site. Kept for reference, not deployed. |

## Editing

- **Text**: change it in `index.html`.
- **A project under NDA**: keep the product name, the client and the stack out of it. Describe the problem, your part, and what can be said about the result.
- **Pictures**: image files in `assets/m1` are cached for a year. If you replace one, put the new set in a new folder (`m2`) and update the paths.
- **Inline script**: the first script in `index.html` is allowed by its hash in the Content-Security-Policy. Change one and you must update the other.
- **Preview**: `python3 -m http.server` in this folder, then open `http://localhost:8000`.

## Behaviour worth knowing

- Only the cover loads at first. Each next scene is fetched while you read, and scenes far away are released.
- With Reduce Motion on, or after Pause motion, every scene is a finished colour still.
- Without WebGL the panels stay as manga drawings. Without JavaScript the page still reads in full.

## Rights

Site content, characters, scenes and the GRS Signal typeface: © Golam Robbanie Sajib, all rights reserved. The hero was posed from a CC0 base model. Lenis is MIT. Baloo Da 2 (sound effects) and Atkinson Hyperlegible Next are under the SIL Open Font License.
