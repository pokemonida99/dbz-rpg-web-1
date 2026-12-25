#!/usr/bin/env python3
"""Home-screen icons from the game's own logo (assets/ui/logo_hd.png): DRAGON BALL over a big Z, on a dragon ball in space.

Writes assets/icons/dbz_180.png (iPhone), dbz_192/512.png (rounded, gold rim) and dbz_mask_512.png (Android cuts it
to its own shape, so no rim and everything inside the middle 80%).   python3 tools/icon.py   (needs Pillow and numpy)
"""
import math, pathlib, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

root = pathlib.Path(__file__).resolve().parent.parent
N, P = 1024, 8  # drawn at 1024, the background in 8 px "pixels"

# the logo in two pieces: Z is the one opaque blob that holds (930, 100)
logo = Image.open(root / 'assets/ui/logo_hd.png').convert('RGBA').crop((0, 0, 1080, 240))
a = np.array(logo)
opaque = a[..., 3] > 128
t = Image.fromarray((opaque * 255).astype('uint8')).copy()
ImageDraw.floodfill(t, (930, 100), 128)
isz = np.array(t) == 128

def cut(m):
    k = a.copy(); k[..., 3] = np.where(m & opaque, 255, 0)
    i = Image.fromarray(k)
    return i.crop(i.getbbox())

def fit(i, w): return i.resize((round(w), round(i.height * w / i.width)), Image.LANCZOS)

Z, WORDS = fit(cut(isz), 640), fit(cut(~isz), 830)

def space():
    n = N // P
    y = np.linspace(0, 1, n)[:, None, None]
    c = np.round((np.array([4, 4, 16]) * (1 - y) + np.array([14, 20, 84]) * y) / 6) * 6
    im = Image.fromarray(np.broadcast_to(c, (n, n, 3)).astype('uint8').copy())
    random.seed(5)
    for _ in range(60):
        im.putpixel((random.randrange(n), random.randrange(n)), random.choice([(120, 170, 255), (255, 255, 255), (70, 110, 220)]))
    return im.resize((N, N), 0)

def ball(size):
    n = size // P
    im = Image.new('RGBA', (n, n)); px = im.load()
    cols = [(255, 244, 170), (255, 222, 84), (255, 198, 44), (246, 168, 24), (214, 122, 12)]
    for y in range(n):
        for x in range(n):
            u, v = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1
            d, q = math.hypot(u, v), math.hypot(u + .35, v + .4)
            if d <= 1: px[x, y] = (90, 30, 0, 255) if d > .93 else cols[sum(q >= s for s in (.35, .7, 1.05, 1.3))] + (255,)
    return im.resize((n * P, n * P), 0)

def art():
    """ball, glow and logo on a clear layer"""
    c = Image.new('RGBA', (N, N))
    def shape(i, y, grow, blur=0):
        m = Image.new('L', (N, N)); m.paste(i.getchannel('A'), ((N - i.width) // 2, y))
        m = m.filter(ImageFilter.MaxFilter(grow * 2 + 1))
        return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
    def lay(i, y, col, m):
        c.alpha_composite(Image.composite(Image.new('RGBA', (N, N), col + (255,)), Image.new('RGBA', (N, N), col + (0,)), m))
        c.alpha_composite(i, ((N - i.width) // 2, y))
    b = ball(872); y = (N - b.height) // 2
    lay(b, y, (255, 130, 20), shape(b, y, 4, 40))
    lay(Z, 425, (8, 8, 34), shape(Z, 425, 14))
    lay(WORDS, 200, (8, 8, 34), shape(WORDS, 200, 12))
    return c

def rounded(q, r):  # inset q, corner r
    i = Image.new('L', (N * 2, N * 2))
    ImageDraw.Draw(i).rounded_rectangle((q * 2, q * 2, N * 2 - 1 - q * 2, N * 2 - 1 - q * 2), r * 2, fill=255)
    return i.resize((N, N), Image.LANCZOS)

R, W = 229, 44  # an iPhone icon's corner (22.4%), the rim's width
def framed(im):
    c = Image.new('RGB', (N, N), (96, 48, 4))
    for f, col in [(.14, (255, 236, 150)), (.34, (248, 190, 48)), (.66, (196, 120, 16)), (.86, (90, 42, 2))]:
        c.paste(col, (0, 0), rounded(f * W, R - f * W))
    c.paste(im, (0, 0), rounded(W, R - W))
    return c

out = root / 'assets/icons'
top, bg = art(), space()
full = bg.copy(); full.paste(top, (0, 0), top); full = framed(full)
full.resize((180, 180), Image.LANCZOS).save(out / 'dbz_180.png', optimize=True)  # iPhone rounds it itself: no clear corners
clear = full.copy(); clear.putalpha(rounded(0, R))
for n in (192, 512): clear.resize((n, n), Image.LANCZOS).save(out / f'dbz_{n}.png', optimize=True)
s = round(N * .84); small = top.resize((s, s), Image.LANCZOS)
mask = bg.copy(); mask.paste(small, ((N - s) // 2, (N - s) // 2), small)
mask.resize((512, 512), Image.LANCZOS).save(out / 'dbz_mask_512.png', optimize=True)
