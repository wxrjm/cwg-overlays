"""Builds cwg-explain-nw-flow-snow.html (16:9) and cwg-explain-nw-flow-snow-vertical.html (9:16) into the repo root. Created by Ricky Matthews for the Carolina Weather Group

    python build.py

Fonts, logo and cloud art are borrowed from the existing CWG overlays. The landscape comes from terrain.c + bake.py. Map relief: Natural Earth.
"""
import base64
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = HERE / "src"
NAME = "cwg-explain-nw-flow-snow.html"
dot = (ROOT / "cwg-dot-cameras.html").read_text(encoding="utf-8")
uri = lambda p: "data:image/webp;base64," + base64.b64encode(p.read_bytes()).decode()
src = (SRC / NAME).read_text(encoding="utf-8")
for out, tall in ((NAME, ""), (NAME.replace(".html", "-vertical.html"), "-tall")):
    html = src.replace("/*VERTICAL*/false", "true" if tall else "false")
    for key, val in (
        ("/*FONTS*/", "\n".join(re.findall(r"@font-face\{[^}]*\}", dot))),
        ("{{LOGO}}", re.search(r'alt="Carolina Weather Group" src="(data:image/png;base64,[^"]+)"', dot).group(1)),
        ("{{PUFFS}}", uri(ROOT / "upslope" / "src" / "puffs.webp")),
        ("{{REGION}}", uri(SRC / f"region{tall}.webp")), ("{{SUNBARE}}", uri(SRC / f"sun-bare{tall}.webp")), ("{{BARE}}", uri(SRC / f"storm-bare{tall}.webp")),
        ("{{PEAKS}}", uri(SRC / f"storm-peaks{tall}.webp")), ("{{SNOW}}", uri(SRC / f"storm-snow{tall}.webp")), ("{{SUNSNOW}}", uri(SRC / f"sun-snow{tall}.webp")),
        ("/*GEO*/null", (SRC / "geo.json").read_text()), ("/*HGT*/null", (SRC / "hgt.json").read_text()),
    ):
        assert key in html, key
        html = html.replace(key, val)
    (ROOT / out).write_text(html, encoding="utf-8", newline="\n")
    print(out, len(html))
