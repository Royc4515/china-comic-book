#!/usr/bin/env python3
"""assets/originals -> assets/clean: takes the lettering out of the art (js/lettering.js writes it back live)
and repairs what was wrong in the drawing. All coordinates are pixels of the 864x1152 originals.
Needs: pip install pillow numpy scipy opencv-python-headless
"""
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / 'assets/originals', ROOT / 'assets/clean'
SERIF = str(ROOT / 'scripts/FrankRuhlLibre-900-hebrew.ttf')      # SIL Open Font License
PANELS = [(440, 24, 841, 567), (24, 24, 423, 567), (440, 586, 841, 1128), (24, 586, 423, 1128)]
S = 6   # repairs are drawn this much larger and scaled down, so their edges are as soft as the art


def inpaint(im, mask, radius=3):
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(bgr, mask.astype('uint8') * 255, radius, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB))


def text_shapes(im):
    """Finds the caption box / bubble of each panel: the light area with ink inside. Returns {panel: (mask, x, y)}."""
    low = np.array(im).min(2)
    found = {}
    for k, (x0, y0, x1, y1) in enumerate(PANELS, 1):
        c = low[y0 + 3:y1 - 3, x0 + 3:x1 - 3]
        lab, _ = nd.label(c > 222)
        best = 0
        for i, s in enumerate(nd.find_objects(lab), 1):
            r = lab[s] == i
            h, w = r.shape
            if r.sum() < 4000 or not 120 <= w <= 380 or h > 200:
                continue
            filled = nd.binary_fill_holes(r)
            if ((c[s] < 90) & filled).sum() > 800 and r.sum() > best:
                best = r.sum()
                found[k] = (filled, s[1].start + x0 + 3, s[0].start + y0 + 3)
    return found


def blank_text(im):
    a = np.array(im)
    boxes = {}
    for k, (m, x, y) in text_shapes(im).items():
        h, w = m.shape
        region = a[y:y + h, x:x + w]
        inner = nd.binary_erosion(m, iterations=2, border_value=0)
        # JPEG leaves a pale halo around letters, so the paper colour is sampled far from any ink and painted flat
        far = inner & ~nd.binary_dilation(region.min(2) < 200, iterations=7)
        region[inner] = np.median(region[far], axis=0)
        rows = np.where(m.sum(1) > w * 0.55)[0]                    # leaves the bubble's tail out of the text area
        boxes[k] = [int(x), int(y + rows[0]), int(w), int(rows[-1] - rows[0] + 1)]
    return Image.fromarray(a), boxes


def draw(im, box, paint):
    """Runs paint(draw, P) on an enlarged copy of box; P maps page coordinates to that copy."""
    x0, y0, x1, y1 = box
    big = im.crop(box).resize(((x1 - x0) * S, (y1 - y0) * S), Image.LANCZOS)
    paint(ImageDraw.Draw(big), lambda *pts: [((x - x0) * S, (y - y0) * S) for x, y in pts])
    im.paste(big.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))


def curve(pts, n=14):
    """Catmull-Rom through the points, for hand-drawn looking outlines."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = map(np.array, p[i - 1:i + 3])
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)))
    return out + [pts[-1]]


def lid(im, cx, cy, rx, ry, clip_x):
    """Closes an open soup bowl. clip_x: the bag handle passes in front of the bowl from there on."""
    keep = im.crop((clip_x, int(cy - ry - 6), clip_x + 12, int(cy + ry + 8)))

    def paint(d, P):
        def e(x, y, a, b, **kw):
            d.ellipse(P((x - a, y - b), (x + a, y + b)), **kw)
        e(cx, cy, rx, ry, fill='#efe6d8', outline='#1d1512', width=int(S * rx / 22 + 2))
        e(cx, cy - ry * .08, rx * .82, ry * .74, fill='#faf5ec', outline='#a89a88', width=int(S * .5))
        e(cx, cy - ry * .08, rx * .22, ry * .2, fill='#e4d9c8', outline='#a89a88', width=int(S * .4))
    draw(im, (int(cx - rx - 4), int(cy - ry - 4), int(cx + rx + 6), int(cy + ry + 6)), paint)
    im.paste(keep, (clip_x, int(cy - ry - 6)))


def gemara(im, cx, cy, size, angle, area):
    """Rewrites the misspelled title on the book. area: polygon that holds the old letters."""
    m = Image.new('1', im.size)
    ImageDraw.Draw(m).polygon(area, fill=1)
    a = np.array(im).astype(int)
    gold = (a[..., 0] > 150) & (a[..., 1] > 100)
    im = inpaint(im, nd.binary_dilation(gold & np.array(m), iterations=2))
    t = Image.new('L', (size * S * 5, size * S * 3))
    ImageDraw.Draw(t).text((t.width / 2, t.height / 2), 'גמרא', font=ImageFont.truetype(SERIF, size * S), fill=255, anchor='mm')
    t = t.rotate(angle, Image.BICUBIC)
    t = t.resize((t.width // S, t.height // S), Image.LANCZOS)
    im.paste(Image.new('RGB', t.size, '#efc36a'), (round(cx - t.width / 2), round(cy - t.height / 2)), t)
    return im


# Omer drives a Renault Megane. The redrawn pages have it, but they are softer and their shop signs came out as
# gibberish, so only the cars are taken from them. Outlines run through background that is the same in both versions.
CARS = {
    2: [[(574, 384), (604, 361), (678, 361), (706, 384), (704, 440), (700, 466), (694, 474), (568, 476), (569, 420)]],
    6: [[(442, 303), (500, 303), (545, 311), (572, 328), (585, 380), (583, 450), (560, 457), (530, 482), (506, 514),
         (480, 523), (455, 516), (442, 507)],
        [(130, 940), (150, 896), (290, 896), (314, 935), (314, 975), (285, 1006), (130, 1006)]],
}


def renault(im, n):
    old = im.copy()
    new = Image.open(SRC / 'renault' / f'page_0{n}.jpg').convert('RGB')
    if n == 2:
        new = new.filter(ImageFilter.UnsharpMask(1.2, 60, 2))      # this one was saved much softer than the page around it

    def patch(src, poly, soft):
        m = Image.new('L', im.size)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        im.paste(src, (0, 0), m.filter(ImageFilter.GaussianBlur(soft)))
    for poly in CARS[n]:
        patch(new, poly, 1.6)
    if n == 2:                                                      # the redrawn driver no longer looked like Omer
        patch(old, [(653, 369), (668, 369), (674, 386), (676, 397), (647, 397), (650, 384)], 1.2)
    else:                                                           # gibberish instead of the model name on the boot
        m = Image.new('1', im.size)
        ImageDraw.Draw(m).rectangle((169, 952, 198, 958), fill=1)
        im = inpaint(im, np.array(m), 3)
    return im


def fix_cover(im):
    lid(im, 512, 875, 28.5, 15, 541)
    return im


def fix_2(im):
    return gemara(im, 340.5, 969.5, 15, 27, [(320, 962), (350, 953), (362, 964), (356, 972), (328, 986)])


def fix_4(im):
    # 1. the kippah that went missing at the synagogue door
    top = curve([(331, 333.2), (337, 330.6), (344, 331.2), (350, 335), (354.4, 342.5)])
    low = curve([(354.4, 342.5), (348.5, 339.6), (340, 336), (331, 333.2)])

    def kippah(d, P):
        d.polygon(P(*(top + low)), fill='#20283a')
        d.line(P(*curve([(338, 332.6), (344, 333.4), (349.5, 337.4)])), fill='#343f55', width=int(S * .8))
        d.line(P(*top), fill='#10100f', width=int(S * 1.2), joint='curve')
        d.line(P(*low), fill='#10100f', width=int(S * .8), joint='curve')
    draw(im, (322, 322, 364, 352), kippah)

    # 2. the bag with the Gemara was standing on the synagogue floor
    bag = [(677, 1002), (688, 1002), (699, 1012), (705, 1027), (711.5, 1058), (711.5, 1073), (690, 1083), (680, 1079),
           (670, 1073), (663, 1066), (659, 1063), (657.5, 1039), (662, 1018), (670, 1004)]
    m = Image.new('L', im.size)
    ImageDraw.Draw(m).polygon(bag, fill=255)
    m = np.array(m) > 0
    a = np.array(im).astype(float)
    ys, xs = np.where(m)
    light, dark = np.array([222, 192, 153.]), np.array([205, 172, 134.])
    k = np.clip((ys - 1002) / 80, 0, 1)[:, None]
    grain = np.random.default_rng(4).normal(0, 2.2, (len(ys), 1))
    a[ys, xs] = light * (1 - k) + dark * k + grain
    # soft seam, but only towards the floor: blurring towards the leg would smear its outline
    soft = nd.gaussian_filter(a, (1.6, 1.6, 0))
    seam = nd.binary_dilation(m, iterations=2) & ~nd.binary_erosion(m, iterations=2)
    seam[:, :672] = False
    seam[:1030, :] = False
    a[seam] = soft[seam]
    im = Image.fromarray(a.clip(0, 255).astype('uint8'))

    def floor(d, P):
        d.line(P(*curve([(664, 1031), (680, 1035), (697, 1037), (711, 1042)])), fill='#a98a68', width=int(S * .7))
        d.line(P(*curve([(694, 1038), (699, 1056), (701, 1078)])), fill='#b4946f', width=int(S * .6))
        # rest of the shoe and trouser leg that the bag was hiding
        d.polygon(P((679.5, 996), (697.5, 996), (698.5, 1006), (703, 1012), (702.5, 1017), (690, 1015), (680, 1008)), fill='#6b6259')
        d.line(P(*curve([(679.5, 996), (680, 1008), (690, 1015), (702.5, 1017)])), fill='#3d3631', width=int(S * .9))
        d.line(P(*curve([(661.8, 1008), (660, 1019), (659.2, 1031), (659, 1040), (657.8, 1048), (658.8, 1064)])), fill='#15110f', width=int(S * 1.7), joint='curve')
    draw(im, (650, 990, 716, 1086), floor)

    # 3. the clock showed about 11 in the morning during the afternoon prayer
    def clock(d, P):
        d.ellipse(P((783.5, 685.5), (798.5, 702.5)), fill='#efe3c8')
        d.line(P((791, 694), (796.6, 698.2)), fill='#5a3b22', width=int(S * 1.3))
        d.line(P((791, 694), (799.5, 689.6)), fill='#5a3b22', width=int(S * .8))
        d.ellipse(P((790, 693), (792.2, 695.2)), fill='#5a3b22')
    draw(im, (770, 675, 815, 716), clock)
    return im


def fix_5(im):
    # the sign said "for Shabbat" on a weekday; the board is left empty for live text
    m = Image.new('1', im.size)
    ImageDraw.Draw(m).polygon([(476, 134), (560, 146), (640, 163), (724, 186), (724, 216), (600, 203), (476, 178)], fill=1)
    a = np.array(im).astype(int)
    brown = (a[..., 0] < 190) & (a[..., 0] - a[..., 2] > 35)
    im = inpaint(im, nd.binary_dilation(brown & np.array(m), iterations=2), 4)
    return gemara(im, 817, 1111, 11, 17, [(803, 1106), (828, 1098), (831, 1112), (807, 1124)])


def fix_6(im):
    lid(im, 683.3, 433.8, 13.6, 6.8, 697)
    im = gemara(im, 625.5, 331.5, 9, -9, [(608, 322), (640, 326), (639, 334), (630, 337), (608, 337)])
    # chat header: the full name, the photo and the clock go
    m = Image.new('1', im.size)
    d = ImageDraw.Draw(m)
    d.polygon([(518, 659), (554, 655), (556, 670), (520, 674)], fill=1)
    d.polygon([(558, 676), (674, 662), (676, 682), (560, 698)], fill=1)
    white = nd.binary_dilation((np.array(im).astype(int)[..., 0] > 60) & np.array(m), iterations=2)
    d.rectangle((0, 0) + im.size, fill=0)
    d.ellipse((528, 674, 558, 704), fill=1)
    im = inpaint(im, white | np.array(m), 4)

    # green bubbles mean "sent by the owner of this phone"; these were received, so they are redrawn white, without ticks
    def chat(d, P):
        def bubble(q, r=7):
            c = np.mean(q, axis=0)
            for grow, dy, col in ((3.2, 0, '#e2dbd2'), (1, 1.3, '#cfc6bb'), (1, 0, '#ffffff')):
                z = [tuple(np.array(v) + (np.sign(np.array(v) - c) * (grow - r)) + (0, dy)) for v in q]
                d.polygon(P(*z), fill=col)
                for i in range(4):
                    d.line(P(z[i], z[(i + 1) % 4]), fill=col, width=int(2 * r * S))
                    d.ellipse(P((z[i][0] - r, z[i][1] - r), (z[i][0] + r, z[i][1] + r)), fill=col)
        bubble([(537, 730), (727, 709), (736, 817), (552, 838)])
        bubble([(564, 847), (736, 827), (744, 884), (571, 904)])
        d.polygon(P((583, 859), (597, 865.5), (585, 875)), fill='#6d7a75')
        d.ellipse(P((606, 860), (616, 870)), fill='#3f97c4')
        for i, h in enumerate([1, 1, 2, 4, 9, 6, 11, 5, 8, 3, 6, 12, 15, 9, 13, 10, 5, 8, 4, 7, 11, 6, 9, 3, 5, 8, 4, 2]):
            x = 621 + i * 3.8
            y = 865 - (x - 611) * .115
            d.line(P((x, y - h / 1.6), (x, y + h / 1.6)), fill='#a9a49c', width=int(S * 1.5))
    draw(im, (528, 700, 752, 912), chat)
    return im


FIX = {0: fix_cover, 2: fix_2, 4: fix_4, 5: fix_5, 6: fix_6}


def main():
    OUT.mkdir(exist_ok=True)
    for n in range(8):
        im = Image.open(SRC / f'page_0{n}.jpg').convert('RGB')
        if n in CARS:
            im = renault(im, n)
        boxes = {}
        if 1 <= n <= 6:
            im, boxes = blank_text(im)
        if n in FIX:
            im = FIX[n](im)
        im.save(OUT / f'page_0{n}.png')
        print(n, json.dumps(boxes))


if __name__ == '__main__':
    main()
