"""Builds the CWG winter precipitation 3D explainers into the repo root. Created by Ricky Matthews

    python build.py

Fonts and logo are borrowed from cwg-dot-cameras.html. three.js (MIT) is in vendor/.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
read = lambda p: p.read_text(encoding="utf-8")
dot = read(ROOT / "cwg-dot-cameras.html")
fonts = "\n".join(re.findall(r"@font-face\{[^}]*\}", dot))
logo = re.search(r'alt="Carolina Weather Group" src="(data:image/png;base64,[^"]+)"', dot).group(1)
three, engine, stage, css = (read(HERE / p) for p in ("vendor/three.min.js", "src/precip.js", "src/stage.js", "src/stage.css"))
markup = read(HERE / "src/stage.html").replace("{{LOGO}}", logo)

PAGES = {  # file: (browser title, scenes to play in order)
    "cwg-explain-freezing-rain": ("CWG How Freezing Rain Forms", ["fzra"]),
    "cwg-explain-sleet": ("CWG How Sleet Forms", ["sleet"]),
    "cwg-explain-rain-snow-mix": ("CWG How Rain and Snow Mix", ["mix"]),
    "cwg-explain-all-rain": ("CWG Why It's All Rain", ["rain"]),
    "cwg-explain-all-snow": ("CWG Why It's All Snow", ["snow"]),
    "cwg-explain-precip-types": ("CWG Winter Precipitation Types", ["all"]),
    "cwg-explain-precip-rotation": ("CWG Winter Precipitation Rotation", ["all", "snow", "mix", "sleet", "fzra", "rain"]),
}
for name, (title, scenes) in PAGES.items():
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>{fonts}
html,body{{margin:0;width:100%;height:100%;overflow:hidden;background:#e6ebf2}}#fit{{position:absolute;inset:0}}
{css}</style></head><body>
<div id="fit">{markup}</div>
<script>{three}</script>
<script>{engine}
{stage}
Stage.start({scenes!r});
</script></body></html>
"""
    (ROOT / f"{name}.html").write_text(html, encoding="utf-8", newline="\n")
    print(f"{name}.html", len(html))
