"""Paints flood/src/storm-cloud.webp, the cloud used by the flash vs river explainer. Created by Ricky Matthews (@wxrjm)

    python make_cloud.py      (needs numpy and pillow)
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

W, H = 1040, 540
rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def noise(scale, octaves):
    out, amp, total = 0, 1.0, 0
    for _ in range(octaves):
        g = rng.random((int(H / scale) + 3, int(W / scale) + 3)).astype(np.float32)
        im = Image.fromarray(g, "F").resize((int(g.shape[1] * scale), int(g.shape[0] * scale)), Image.BICUBIC)
        out = out + amp * (np.asarray(im)[:H, :W] - .5)
        total, amp, scale = total + amp, amp * .55, max(scale / 2, 2)
    return out / total


def blur(a, r):
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),
                      np.float32) / 255


# cauliflower shape: big domes, each crowned with smaller ones, then smaller again
domes = [(250, 345, 105), (380, 280, 130), (540, 225, 150), (690, 285, 125), (810, 350, 95),
         (330, 370, 100), (480, 345, 130), (640, 355, 120), (160, 390, 60), (900, 392, 55)]
puffs = list(domes)
for gen, count, shrink in ((0, 9, .42), (1, 3, .45)):
    new = []
    for x, y, r in (puffs if gen == 0 else puffs[len(domes):]):
        for a in rng.uniform(np.pi * .95, np.pi * 2.05, count):
            new.append((x + np.cos(a) * r * .86, y + np.sin(a) * r * .86, r * shrink * rng.uniform(.7, 1.15)))
    puffs += new

# warp the coordinates so no edge stays a clean circle
wx = xx + noise(70, 4) * 60 + noise(18, 3) * 22
wy = yy + noise(70, 4) * 60 + noise(18, 3) * 22
height = np.zeros((H, W), np.float32)
for x, y, r in puffs:
    d = r * r - (wx - x) ** 2 - (wy - y) ** 2
    height = np.maximum(height, np.sqrt(np.maximum(d, 0)) + np.where(d > 0, (400 - y) * .12, 0))

base = 405 + noise(60, 4) * 55                       # flat, ragged underside
cut = np.clip((base - yy) / 42, 0, 1)
alpha = blur(np.clip(height / 34, 0, 1), 3) * cut
alpha = np.clip(alpha * (1 + noise(26, 4) * .9 * (1 - alpha)), 0, 1)

# light from the upper left, soft shadows between the domes, dark heavy base
soft = blur(height / 260, 5) * 260 + noise(34, 5) * 26
gy, gx = np.gradient(soft)
n = np.dstack((-gx, -gy, np.full_like(gx, .9)))
n /= np.linalg.norm(n, axis=2, keepdims=True)
sun = np.array((-.45, -.75, .48))
lit = np.clip(n @ (sun / np.linalg.norm(sun)), 0, 1)
lit = blur(lit, 6)
depth = np.clip((yy - 90) / 310, 0, 1)
shade = np.clip(.60 - .50 * depth ** 1.3 + .52 * lit * (1 - .65 * depth) + noise(46, 5) * .16, 0, 1)

stops = [0, .25, .5, .75, 1]
colors = np.array([(38, 47, 66), (70, 82, 104), (122, 135, 157), (188, 198, 213), (248, 250, 253)], np.float32)
rgb = np.dstack([np.interp(shade, stops, colors[:, i]) for i in range(3)])
img = np.dstack((rgb, alpha * 255)).astype(np.uint8)
Image.fromarray(img, "RGBA").save(Path(__file__).parent / "src" / "storm-cloud.webp", quality=88, method=6)
