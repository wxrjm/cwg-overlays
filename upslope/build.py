"""Builds cwg-explain-upslope-flow.html into the repo root. Created by Ricky Matthews for the Carolina Weather Group

    python build.py

Fonts and logo are borrowed from the existing CWG overlays. The landscape comes from terrain.c + bake.py. Map relief: Natural Earth.
"""
import base64
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = HERE / "src"
dot = (ROOT / "cwg-dot-cameras.html").read_text(encoding="utf-8")
uri = lambda n: f"data:image/{n.split('.')[-1]};base64," + base64.b64encode((SRC / n).read_bytes()).decode()
name = "cwg-explain-upslope-flow.html"
html = (SRC / name).read_text(encoding="utf-8")
for key, val in (
    ("/*FONTS*/", "\n".join(re.findall(r"@font-face\{[^}]*\}", dot))),
    ("{{LOGO}}", re.search(r'alt="Carolina Weather Group" src="(data:image/png;base64,[^"]+)"', dot).group(1)),
    ("{{SUN}}", uri("land-sun.webp")), ("{{STORM}}", uri("land-storm.webp")), ("{{RELIEF}}", uri("relief.webp")),
    ("{{PUFFS}}", uri("puffs.webp")), ("{{FLOOD}}", uri("flood.png")), ("{{SLIDE}}", uri("slide.webp")), ("{{SLIDEU}}", uri("slide-u.png")),
    ("/*GEO*/null", (SRC / "geo.json").read_text()), ("/*HGT*/null", (SRC / "hgt.json").read_text()), ("/*RECT*/null", (SRC / "rect.json").read_text()),
):
    assert key in html, key
    html = html.replace(key, val)
(ROOT / name).write_text(html, encoding="utf-8", newline="\n")
print(name, len(html))
