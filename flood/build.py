"""Builds the CWG flood overlays into the repo root. Created by Ricky Matthews (@wxrjm)

    python build.py

Fonts, logo, basemap and camera lists are borrowed from the existing CWG overlays.
"""
import base64
import re
from pathlib import Path

SRC = Path(__file__).parent / "src"
ROOT = Path(__file__).resolve().parent.parent
read = lambda p: p.read_text(encoding="utf-8")

dot = read(ROOT / "cwg-dot-cameras.html")
rain = read(ROOT / "cwg-rainfall-1h.html")
fonts = "\n".join(re.findall(r"@font-face\{[^}]*\}", dot))
logo = re.search(r'alt="Carolina Weather Group" src="(data:image/png;base64,[^"]+)"', dot).group(1)
geo = re.search(r"^const GEO=(\{.*\});?\s*$", rain, re.M).group(1)
cams = dot[dot.index("const WIDE="):dot.index("const NWS=")]

PAGES = ["cwg-flood-guidance", "cwg-flood-cams", "cwg-flood-levels", "cwg-explain-flash-vs-river",
         "cwg-explain-flood-alerts", "cwg-explain-turn-around"]
cloud = "data:image/webp;base64," + base64.b64encode((SRC / "storm-cloud.webp").read_bytes()).decode()
base_css = read(SRC / "base.css")
base_js = read(SRC / "base.js")

for name in PAGES:
    html = read(SRC / (name + ".html"))
    for key, val in (("/*BASE_CSS*/", fonts + "\n" + base_css), ("/*BASE_JS*/", base_js),
                     ("{{LOGO}}", logo), ("/*GEO*/", "const GEO=" + geo + ";"), ("/*CAMS*/", cams), ("{{CLOUD}}", cloud)):
        html = html.replace(key, val)
    (ROOT / (name + ".html")).write_text(html, encoding="utf-8", newline="\n")
    print(name + ".html", len(html))
