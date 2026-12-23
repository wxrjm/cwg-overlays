"""Builds cwg-explain-landslides.html into the repo root. Created by Ricky Matthews for the Carolina Weather Group

    python build.py

Fonts, logo and storm cloud are borrowed from the existing CWG overlays.
"""
import base64
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = "cwg-explain-landslides.html"
dot = (ROOT / "cwg-dot-cameras.html").read_text(encoding="utf-8")
cloud = base64.b64encode((ROOT / "flood" / "src" / "storm-cloud.webp").read_bytes()).decode()
html = (HERE / "src" / NAME).read_text(encoding="utf-8")
for key, val in (
    ("/*FONTS*/", "\n".join(re.findall(r"@font-face\{[^}]*\}", dot))),
    ("{{LOGO}}", re.search(r'alt="Carolina Weather Group" src="(data:image/png;base64,[^"]+)"', dot).group(1)),
    ("{{CLOUD}}", "data:image/webp;base64," + cloud),
):
    assert key in html, key
    html = html.replace(key, val)
(ROOT / NAME).write_text(html, encoding="utf-8", newline="\n")
print(NAME, len(html))
