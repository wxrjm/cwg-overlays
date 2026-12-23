"""Builds cwg-explain-shelf-cloud.html into the repo root. Created by Ricky Matthews for the Carolina Weather Group

    python build.py

Fonts and logo are borrowed from the existing CWG overlays. The clouds and farmland come from cloud.c + bake.py.
"""
import base64
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = "cwg-explain-shelf-cloud.html"
dot = (ROOT / "cwg-dot-cameras.html").read_text(encoding="utf-8")
uri = lambda p: "data:image/webp;base64," + base64.b64encode(p.read_bytes()).decode()
html = (HERE / "src" / NAME).read_text(encoding="utf-8")
for key, val in (
    ("/*FONTS*/", "\n".join(re.findall(r"@font-face\{[^}]*\}", dot))),
    ("{{LOGO}}", re.search(r'alt="Carolina Weather Group" src="(data:image/png;base64,[^"]+)"', dot).group(1)),
    ("/*LAYERS*/{}", json.dumps({p.stem: uri(p) for p in sorted((HERE / "src" / "img").glob("*.webp"))})),
):
    assert key in html, key
    html = html.replace(key, val)
(ROOT / NAME).write_text(html, encoding="utf-8", newline="\n")
print(NAME, len(html))
