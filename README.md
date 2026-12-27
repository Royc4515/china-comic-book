# הקומיקסים של רועי

כל הקומיקסים במקום אחד. לקריאה: https://royc4515.github.io/china-comic-book/

| Folder | Comic |
|---|---|
| [`china/`](china/) | Roy's China Adventure, 12 chapters |
| [`bnei-brak/`](bnei-brak/) | המסע לבני ברק, 6 pages |
| `hub/` | Style, fonts and icons of the opening page |

Each comic is complete inside its own folder: reader, art, sound, tests and README. The opening page is `index.html`.

## Adding a comic

1. Put it in a new folder with its own `index.html`. Copying `bnei-brak/` is the quickest start.
2. In its `sw.js` and `js/store.js`, give it its own cache name and settings prefix. All the comics share one address, so equal names would mix them up.
3. Copy one `<li>` in `index.html` and change the link, cover, title and text.
4. Replace `hub/og-image.jpg`, the picture shown when the link is shared. It is a 1200x630 screenshot of the opening page.

`npm start` serves everything at http://localhost:8000, `npm test` runs the tests of all the comics.
