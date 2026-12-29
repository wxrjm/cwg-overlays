"""Turns the raw landscape into the files the page embeds. Created by Ricky Matthews for the Carolina Weather Group
   python bake.py RAWDIR     (needs numpy, opencv, pillow; RAWDIR holds the terrain.c output)"""
import sys, numpy as np, cv2
from pathlib import Path
from PIL import Image
R = Path(sys.argv[1]); O = Path(__file__).parent / 'src'; W, H = 2688, 1302
raw = lambda n: np.fromfile(R / f'{n}.raw', np.uint8).reshape(H, W, 4)
Image.fromarray(raw('sun'), 'RGBA').save(O / 'land-sun.webp', quality=82, method=6)
n = raw('storm').astype(np.float32); L = n[..., :3].mean(2, keepdims=True)       # moonlit night, graded from the flat light
n[..., :3] = (n[..., :3] * .45 + L * .55) * np.array([.40, .53, .86]) * 1.4
Image.fromarray(np.clip(n, 0, 255).astype(np.uint8), 'RGBA').save(O / 'land-night.webp', quality=82, method=6)
# distance into the block, log scaled, for the cold air and fog layers. 0 = cut face, 255 = sky
z = np.fromfile(R / 'data.raw', np.float32).reshape(H, W, 4)[..., 0]
al = raw('sun')[..., 3]; z = np.where(al > 127, z, 60000)
z = cv2.resize(cv2.medianBlur(np.log1p(z / 60).astype(np.float32), 5), (960, 465), interpolation=cv2.INTER_AREA)
Image.fromarray(np.clip(z / np.log1p(1000) * 255, 0, 255).astype(np.uint8)).save(O / 'depth.png', optimize=True)
(O / 'hgt.json').write_text((R / 'hgt.json').read_text())
