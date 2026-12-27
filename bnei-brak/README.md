# המסע לבני ברק

קומיקס אינטראקטיבי: שישה עמודים ושתי כריכות על עומר, שיצא לקנות גמרא ונעלי שבת.
לקריאה: https://royc4515.github.io/china-comic-book/bnei-brak/

It uses the same reader as the China book in the parent folder, turned right to left. No build step: plain HTML, CSS and JS.

| To change | Edit | Then run |
|---|---|---|
| Any text in the story | `js/lettering.js` | `npm run thumbs` |
| Titles, synopses, music and calls per page | `js/data.js` | |
| A page's art | `assets/clean/page_0N.png` | `npm run optimize` |
| A Yiddish call | `assets/voices/<call>-<a or b>.wav` | `npm run voices` |
| The niggunim | `scripts/make_music.py` | `npm run music` |

After changing images or music, bump `VERSION` in `sw.js`. Otherwise returning readers see the old ones on their first visit.

`npm start` serves it locally, `npm test` runs the unit tests.

`scripts/clean_pages.py` made `assets/clean` from the first drawings. Those are not in this repository because one of them shows private details, so the script is here as a record.

Credits: traditional Hasidic tunes, arranged for this book. Instruments from FluidR3 GM by Frank Wen (MIT). The Yiddish calls are computer-generated voices. Fonts: Heebo, Karantina and Frank Ruhl Libre (SIL Open Font License).
