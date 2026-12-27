#!/usr/bin/env python3
"""assets/clean/page_0N.png (made by clean_pages.py) -> the files the reader loads. Run again after replacing a page.

  assets/web/page_0N.webp   full page
  assets/web/thumb_0N.webp  small thumb: page grid, scrubber, blurred backdrop
  icons/*.png, assets/og-image.jpg   cropped from the front cover (page_00)
Needs: pip install pillow
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, WEB, ICONS = ROOT / 'assets/clean', ROOT / 'assets/web', ROOT / 'icons'
FULL_W, THUMB_W = 1400, 220


def shrink(im, width):
    return im if im.width <= width else im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


for d in (WEB, ICONS):
    d.mkdir(parents=True, exist_ok=True)
for f in sorted(SRC.glob('page_*.png')):
    im = Image.open(f).convert('RGB')
    n = f.stem.split('_')[1]
    shrink(im, FULL_W).save(WEB / f'page_{n}.webp', quality=86, method=6)
    # thumbs of the story pages carry the lettering too, so bake_thumbs.js makes them afterwards
    if n in ('00', '07'):
        shrink(im, THUMB_W).save(WEB / f'thumb_{n}.webp', quality=72, method=6)
    print(f.name, im.size, (WEB / f'page_{n}.webp').stat().st_size // 1024, 'KB')

cover = Image.open(SRC / 'page_00.png').convert('RGB')
k = cover.width / 864                                   # crop boxes below are measured on an 864px wide cover
face = cover.crop([round(v * k) for v in (292, 385, 562, 655)])
for name, size in (('icon-192.png', 192), ('icon-512.png', 512), ('apple-touch-icon.png', 180)):
    face.resize((size, size), Image.LANCZOS).save(ICONS / name, optimize=True)
# maskable: launchers crop to a circle, so the face stays inside the central 80%
mask = Image.new('RGB', (512, 512), '#f6b04e')
mask.paste(face.resize((410, 410), Image.LANCZOS), (51, 51))
mask.save(ICONS / 'icon-maskable-512.png', optimize=True)
og = cover.crop([round(v * k) for v in (24, 45, 840, 473)]).resize((1200, 630), Image.LANCZOS)
og.save(ROOT / 'assets/og-image.jpg', quality=86)
