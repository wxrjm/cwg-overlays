"""Builds ../cwg-explain-bright-band.html (and the PNG beside this file). Created by Ricky Matthews

    python build.py          needs numpy, scipy, pillow; playwright + Chrome for the PNG

Fonts, banner and logo come from cwg-explain-low-level-jet.html, state shapes from upslope/src/geo.json.
The radar picture is simulated: a stratiform reflectivity profile sampled by a 1.3 degree WSR-88D beam at KRAX.
"""
import base64, io, json, math, random, re
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "cwg-explain-bright-band.html"
llj = (ROOT / "cwg-explain-low-level-jet.html").read_text(encoding="utf-8")
fonts = "".join(re.findall(r"@font-face\{[^}]*\}", llj))
logo = re.search(r'<img src="(data:image/png;base64,[^"]+)" alt="Carolina Weather Group"', llj).group(1)

# ---------- simulated radar ----------
W, H, KM = 676, 430, 0.55                       # card pixels, km per pixel
LAT0, LON0 = 35.6655, -78.4897                  # KRAX
TILT, BW, ML = 1.3, 0.95, 2.05                  # degrees, degrees, melting-layer centre in km
rng = np.random.default_rng(12)
gates, rays = 260, 360
r = np.arange(gates) + 0.5
hgt = lambda el: r * math.sin(math.radians(el)) + r**2 / (2 * 4 / 3 * 6371)
def profile(z):                                 # dBZ vs height: rain, melting peak, snow
    base = np.where(z < ML, 27.0, 25.0 - 5.0 * (z - ML))
    return 10 ** (base / 10) + 10 ** 4.7 * np.exp(-((z - ML) / 0.17) ** 2)
els = np.linspace(-1.2, 1.2, 61); wt = np.exp(-4 * math.log(2) * 2 * (els / BW) ** 2 / 2)
beam = sum(w * profile(hgt(TILT + e)) for e, w in zip(els, wt)) / wt.sum()
n = rng.standard_normal((700, 700))
f = gaussian_filter(n, (9, 22)); f = f / f.std() * 2.6
g = gaussian_filter(n[::-1], 3); g = g / g.std() * 1.3
yy, xx = np.mgrid[0:H, 0:W]
dx, dy = (xx - W / 2 + .5) * KM, (H / 2 - yy - .5) * KM
gate = np.hypot(dx, dy).astype(int).clip(0, gates - 1); ray = (np.degrees(np.arctan2(dx, dy)) % 360).astype(int)
rr, aa = gate + .5, np.radians(ray + .5)
ix, iy = (350 + rr * np.sin(aa)).astype(int), (350 - rr * np.cos(aa)).astype(int)
dbz = 10 * np.log10(beam)[gate] + (f + g)[iy, ix]
SCALE = [(5, "#04e9e7"), (10, "#019ff4"), (15, "#0300f4"), (20, "#02fd02"), (25, "#01c501"), (30, "#008e00"), (35, "#fdf802"), (40, "#e5bc00"), (45, "#fd9500"), (50, "#fd0000")]
rgba = np.zeros((H, W, 4), np.uint8)
for lo, c in SCALE:
    if lo < 15: continue
    rgba[dbz >= lo] = (*bytes.fromhex(c[1:] if lo > 15 else "7be87b"), 255)
buf = io.BytesIO(); Image.fromarray(rgba).save(buf, "PNG"); radar = base64.b64encode(buf.getvalue()).decode()

# ---------- state lines (geo.json is a flat map; fit it to lat/lon from three known corners) ----------
geo = json.loads((ROOT / "upslope/src/geo.json").read_text())
pts = lambda k: np.array([p for ring in geo[k] for p in ring])
nc, sc = pts("nc"), pts("sc")
src = np.array([nc[nc[:, 0].argmin()], nc[(nc[:, 0] - nc[:, 1]).argmax()] , sc[sc[:, 1].argmax()]])
dst = np.array([[-84.3219, 34.9884], [-75.8671, 36.5505], [-80.8850, 32.0333]])
A = np.linalg.solve(np.c_[src, np.ones(3)], dst)
def path(k):
    d = ""
    for ring in geo[k]:
        ll = np.c_[np.array(ring), np.ones(len(ring))] @ A
        x = W / 2 + (ll[:, 0] - LON0) * 111.32 * math.cos(math.radians(LAT0)) / KM; y = H / 2 - (ll[:, 1] - LAT0) * 111.2 / KM
        d += "M" + "L".join(f"{a:.1f},{b:.1f}" for a, b in zip(x, y)) + ("Z" if k != "st" else "")
    return d
print("affine check (should be nearly diagonal):\n", A.round(6), "\n corners", src)

# ---------- scene ----------
T, B = 290, 440                                 # top and bottom of the melting layer
SX, SY, SL = 122, 636, -0.529                   # beam origin and slope
hw = lambda x: 8 + 104 * (x - SX) / 1038
yc = lambda x: SY + SL * (x - SX)
E = 1230
cone = f"M{SX},{SY-8}L{E},{yc(E)-hw(E)*1.13:.0f}V{yc(E)+hw(E)*1.13:.0f}L{SX},{SY+8}Z"
random.seed(5)
def scatter(x0, x1, y0, y1, gap, avoid):
    out = []
    for _ in range(6000):
        x, y = random.uniform(x0, x1), random.uniform(y0, y1)
        if any(a < x < c and b < y < d for a, b, c, d in avoid): continue
        if all(math.hypot(x - u, y - v) > gap for u, v in out): out.append((x, y))
    return out
snow = scatter(24, 1140, 118, T - 34, 74, [(0, 150, 250, 250), (478, 218, 616, 290)])
wet = scatter(30, 1130, T + 38, B - 36, 80, [(0, T, 420, B), (850, T + 20, 1160, B)])
rain = scatter(24, 1140, B + 30, 800, 62, [(0, B, 215, B + 100), (60, 570, 190, 830), (690, 690, 1010, 830)])
use = lambda i, p, s: "".join(f'<use href="#{i}" transform="translate({x:.0f},{y:.0f}) rotate({random.randrange(60) if i != "d" else 0}) scale({s*random.uniform(.88,1.12):.2f})"/>' for x, y in p)
arm = "".join(f'<path d="M0,0V-17M0,-10L-5,-15M0,-10L5,-15" transform="rotate({a})"/>' for a in range(0, 360, 60))
FLAKE = f'<g id="f" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round">{arm}</g>'
WET = '<g id="w"><path d="M0,-27C10,-29 14,-22 22,-17C31,-11 26,-3 27,5C28,14 19,17 14,23C8,30 0,25 -8,26C-17,27 -19,17 -24,11C-30,3 -24,-5 -23,-13C-21,-23 -10,-25 0,-27Z" fill="#1565e6" stroke="#fff" stroke-width="3"/><use href="#f" transform="scale(.95)"/></g>'
DROP = '<path id="d" d="M0,-14C5,-5 8,-1 8,5A8,8 0 0 1 -8,5C-8,-1 -5,-5 0,-14Z" fill="#1565e6" stroke="#fff" stroke-width="2"/>'
tag = lambda pos, txt, bg="#0c1b3d", fs=28: f'<div style="position:absolute;{pos};padding:8px 20px;background:{bg};font-size:{fs}px;font-weight:700;line-height:1.2;color:#fff">{txt}</div>'
clouds = "".join(f'<circle cx="{x}" cy="{y}" r="{q}"/>' for x, y, q in [(30, 10, 84), (150, 0, 92), (280, 14, 78), (400, -4, 96), (540, 10, 84), (670, 0, 94), (800, 12, 80), (930, -2, 96), (1060, 8, 88), (1160, 4, 90)])

html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>CWG Bright Banding</title><style>{fonts}html,body{{margin:0;overflow:hidden;background:#e6ebf2}}</style></head><body>
<div id="stage" style="position:absolute;left:0;top:0;transform-origin:0 0;width:1920px;height:1080px;overflow:hidden;background:#e6ebf2;font-family:Poppins,sans-serif;color:#0c1b3d">
<div style="position:absolute;left:0;top:0;width:1920px;height:150px;box-sizing:border-box;background:#0a3d91;border-bottom:9px solid #4a90f0;padding:0 54px;display:flex;align-items:center">
<h1 style="margin:0;font-size:70px;font-weight:700;line-height:1;color:#fff">BRIGHT BANDING: FOOLING RADAR</h1></div>
<img src="{logo}" alt="Carolina Weather Group" style="position:absolute;left:1700px;top:8px;width:190px;height:125px;object-fit:contain">

<div style="position:absolute;left:0;top:150px;width:1160px;height:930px;overflow:hidden">
<svg width="1160" height="930" viewBox="0 0 1160 930" role="img" aria-label="Radar beam passing through rain, a melting layer and snow. The melting layer returns the strongest signal.">
<defs>{FLAKE}{WET}{DROP}<clipPath id="c1"><rect y="-90" width="1160" height="{T+90}"/></clipPath><clipPath id="c2"><rect y="{T}" width="1160" height="{B-T}"/></clipPath><clipPath id="c3"><rect y="{B}" width="1160" height="400"/></clipPath></defs>
<rect width="1160" height="{T}" fill="#5b90d9"/><rect y="{T}" width="1160" height="{B-T}" fill="#ffc63d"/><rect y="{B}" width="1160" height="400" fill="#c3d9f5"/>
<g fill="#51617f">{clouds}</g>
<path d="{cone}" fill="none" stroke="#fff" stroke-width="12" stroke-linejoin="round"/>
<path d="{cone}" fill="#8fdc8a" clip-path="url(#c1)"/><path d="{cone}" fill="#e0202b" clip-path="url(#c2)"/><path d="{cone}" fill="#2fa84a" clip-path="url(#c3)"/>
<path d="M0,{T}H1160" stroke="#0c1b3d" stroke-width="5" stroke-dasharray="20 14"/>
{use("f", snow, 1.05)}{use("d", rain, 1.0)}{use("w", wet, .95)}
<path d="M0,830H1160V930H0Z" fill="#5d9451"/><path d="M0,830H1160V842H0Z" fill="#47783e"/>
<g fill="none" stroke="#0c1b3d" stroke-width="7" stroke-linejoin="round"><path d="M96,690L74,880M148,690L170,880M92,722H152M86,776H158M80,830H164M92,722L158,776M152,722L86,776M86,776L164,830M158,776L80,830"/></g>
<rect x="84" y="676" width="76" height="16" fill="#0c1b3d"/><circle cx="{SX}" cy="{SY}" r="52" fill="#fff" stroke="#0c1b3d" stroke-width="6"/><path d="M80,606L122,584L164,606M70,636H174M122,584V688M96,682L80,606M148,682L164,606" fill="none" stroke="#b9c6d8" stroke-width="3"/>
<g transform="translate(500,0)"><g fill="#6b4a2f"><rect x="470" y="800" width="16" height="74"/></g><ellipse cx="478" cy="760" rx="44" ry="62" fill="#2c6a35"/>
<path d="M250,790H400V880H250Z" fill="#fff"/><path d="M232,794L325,722L418,794Z" fill="#0a3d91"/><path d="M308,826H342V880H308Z" fill="#0c1b3d"/><path d="M266,814H292V842H266ZM358,814H384V842H358Z" fill="#ffd23b"/></g>
</svg>
<div style="position:absolute;left:34px;top:180px;font-size:44px;font-weight:800;line-height:1.05;color:#fff">SNOW</div>
<div style="position:absolute;left:34px;top:{(T+B)//2-24}px;font-size:44px;font-weight:800;line-height:1.05">MELTING SNOW</div>
<div style="position:absolute;left:34px;top:{B+22}px;font-size:44px;font-weight:800;line-height:1.05">RAIN</div>
<div style="position:absolute;left:500px;top:{T-46}px;padding:2px 14px;background:#0c1b3d;font-size:28px;font-weight:700;line-height:1.3;color:#fff">32°F</div>
{tag(f"right:28px;top:{T+68}px", "BRIGHT BAND", "#c4121f", 32)}
</div>

<div style="position:absolute;left:1160px;top:150px;width:760px;height:930px;box-sizing:border-box;padding:28px 40px 16px;display:flex;flex-direction:column;gap:18px">
<div style="position:relative;flex:none;width:680px;height:434px;box-sizing:border-box;border:2px solid #c3cddb;overflow:hidden;background:#86aede">
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Simulated radar over North Carolina with a ring of false heavy rain" style="display:block">
<rect width="{W}" height="{(H/2-(36.5505-LAT0)*111.2/KM)+2:.0f}" fill="#f7f9fc"/><path d="{path("nc")}{path("sc")}" fill="#f7f9fc"/>
<image href="data:image/png;base64,{radar}" width="{W}" height="{H}" style="image-rendering:pixelated"/>
<path d="{path("nc")}{path("sc")}" fill="none" stroke="#fff" stroke-width="6" stroke-linejoin="round"/><path d="{path("nc")}{path("sc")}" fill="none" stroke="#0a3d91" stroke-width="3" stroke-linejoin="round"/>
<circle cx="{W/2}" cy="{H/2}" r="9" fill="#fff" stroke="#0c1b3d" stroke-width="5"/></svg>
{tag("left:18px;top:18px", "ON RADAR: A FALSE RING")}
</div>
<div style="height:208px;box-sizing:border-box;background:#fff;border:2px solid #c3cddb;display:flex;align-items:center;gap:28px;padding:0 28px">
<svg width="230" height="176" viewBox="0 0 230 176" aria-hidden="true" style="flex:none"><use href="#w" transform="translate(66,88) scale(2.15)"/><path d="M136,78H166M136,98H166" stroke="#0c1b3d" stroke-width="9" stroke-linecap="round"/><path transform="translate(204,96) scale(3)" d="M0,-24C5,-13 8,-5 8,2A8,8 0 0 1 -8,2C-8,-5 -5,-13 0,-24Z" fill="#1565e6"/></svg>
<div style="display:flex;flex-direction:column;gap:6px"><h2 style="margin:0;font-size:46px;font-weight:700;line-height:1.1;color:#0a3d91">WET FLAKES</h2><div style="font-size:28px;font-weight:600;line-height:1.25">Look like giant raindrops to radar</div></div></div>
<div style="flex:1;background:#c4121f;color:#fff;display:flex;flex-direction:column;justify-content:center;gap:4px;padding:0 34px"><div style="font-size:40px;font-weight:700;line-height:1.15">DON’T BE FOOLED</div><div style="font-size:28px;font-weight:600;line-height:1.25">Rain at the ground is often lighter</div></div>
<div style="font-size:20px;font-weight:500;line-height:1.2;text-align:right">Simulated radar, not to scale. Info: NOAA / NWS</div>
</div></div>
<script>const s=document.getElementById('stage'),fit=()=>{{const k=Math.min(innerWidth/1920,innerHeight/1080);s.style.transform=`translate(${{(innerWidth-1920*k)/2}}px,${{(innerHeight-1080*k)/2}}px) scale(${{k}})`}};addEventListener('resize',fit);fit()</script>
</body></html>
"""
OUT.write_text(html, encoding="utf-8", newline="\n"); print(OUT.name, len(html))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.goto(OUT.as_uri()); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(300); pg.screenshot(path=str(HERE / "cwg-bright-band.png")); b.close()
