"""Renders the storm, shelf cloud and farmland layers used by the shelf cloud explainer. Created by Ricky Matthews for the Carolina Weather Group

    python bake.py            (Linux/WSL with gcc; only needed again if cloud.c changes)
"""
import ctypes as C
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "src" / "img"
NOSE = 12.3
# side view: (shelf growth 0..1, churn time)
SIDE = [(0, i * 1.3) for i in range(6)] + [(g, 6.5 + .35 * (i + 1)) for i, g in enumerate((.12, .26, .40, .54, .68, .82, .92, 1))] + [(1, 10.4), (1, 11.6)]
# ground view: distance from the shelf as it moves in
FRONT = [12.0 * 1.1 ** -i for i in range(10)]
f, i_ = C.c_float, C.c_int


def lib():
    so = Path(tempfile.mkdtemp()) / "cloud.so"
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", str(HERE / "cloud.c"), "-o", str(so), "-lm"], check=True)
    L = C.CDLL(str(so))
    L.set.argtypes = [f, f, f, i_]
    L.render.argtypes = [C.c_void_p, i_, i_, f, f, f, f, f, i_]
    L.land.argtypes = [C.c_void_p, i_, i_, f, f, f, f, f, f, i_]
    L.init()
    return L


def cloud(L, front, g, t, cam=0.0, h=650, sc=1.0):
    w, hh = int(1920 * sc), int(h * sc)
    o = np.zeros((hh, w, 4), np.uint8)
    L.set(g, t, NOSE, front)
    L.render(o.ctypes.data, w, hh, sc, 150, cam, 900, 850, 1)
    return Image.fromarray(o)


def land(L, front):
    o = np.zeros((930, 1920, 4), np.uint8)
    L.land(o.ctypes.data, 1920, 930, 150, *((.25, 900, 850, 960, 0) if front else (.8, 5000, 790, 1500, 15)), front)
    return Image.fromarray(o)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    L = lib()
    land(L, 0).save(OUT / "land-side.webp", quality=84, method=6)
    land(L, 1).save(OUT / "land-front.webp", quality=84, method=6)
    for k, (g, t) in enumerate(SIDE):
        cloud(L, 0, g, t).resize((1440, 488), Image.LANCZOS).save(OUT / f"side-{k:02d}.webp", quality=88, alpha_quality=90, method=6)
    for k, d in enumerate(FRONT):
        cloud(L, 1, 1, 3 + k * .5, NOSE + d, 700).resize((1440, 525), Image.LANCZOS).save(OUT / f"front-{k:02d}.webp", quality=88, alpha_quality=90, method=6)
    print(sum(p.stat().st_size for p in OUT.iterdir()) // 1024, "KB")
