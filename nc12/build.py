"""Builds cwg-explain-nc12-overwash.html (Soundside flooding) and cwg-explain-nc12-pavement.html (pavement damage) into the repo root. Created by Ricky Matthews for the Carolina Weather Group

    python build.py

Fonts, logo and storm cloud are borrowed from the existing CWG overlays. Coastline: GSHHG full resolution.
"""
import base64
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
dot = (ROOT / "cwg-dot-cameras.html").read_text(encoding="utf-8")
html = (HERE / "src" / "cwg-explain-nc12-overwash.html").read_text(encoding="utf-8")
cloud = base64.b64encode((ROOT / "flood" / "src" / "storm-cloud.webp").read_bytes()).decode()
for key, val in (
    ("/*FONTS*/", "\n".join(re.findall(r"@font-face\{[^}]*\}", dot))),
    ("{{LOGO}}", re.search(r'alt="Carolina Weather Group" src="(data:image/png;base64,[^"]+)"', dot).group(1)),
    ("{{CLOUD}}", "data:image/webp;base64," + cloud),
    ("/*GEO*/null", (HERE / "src" / "obx-geo.json").read_text()),
):
    assert key in html, key
    html = html.replace(key, val)
assert "/*PAVE*/false" in html
(ROOT / "cwg-explain-nc12-overwash.html").write_text(html, encoding="utf-8", newline="\n")
(ROOT / "cwg-explain-nc12-pavement.html").write_text(html.replace("/*PAVE*/false", "true"), encoding="utf-8", newline="\n")
print(len(html))
