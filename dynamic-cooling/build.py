"""Builds cwg-explain-dynamic-cooling.html into the repo root. Created by Ricky Matthews

    python build.py            build the page
    python render.py           film it to cwg-explain-dynamic-cooling.mp4

Reuses the 3D engine, fonts, logo and CSS of ../precip.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
read = lambda p: p.read_text(encoding="utf-8")
dot = read(ROOT / "cwg-dot-cameras.html")
fonts = "\n".join(re.findall(r"@font-face\{[^}]*\}", dot))
logo = re.search(r'alt="Carolina Weather Group" src="(data:image/png;base64,[^"]+)"', dot).group(1)
P = ROOT / "precip"
three, engine, css = read(P / "vendor/three.min.js"), read(P / "src/precip.js"), read(P / "src/stage.css")
end = "return { TYPES, ORDER,"
assert engine.count(end) == 1
engine = engine.replace(end, read(HERE / "src/dyn.js") + "return { DYN, dynTemp, dynLoad, dynDraw, TYPES, ORDER,")
html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CWG Dynamic Cooling</title>
<style>{fonts}
html,body{{margin:0;width:100%;height:100%;overflow:hidden;background:#e6ebf2}}#fit{{position:absolute;inset:0}}
{css}</style></head><body>
<div id="fit">{read(P / "src/stage.html").replace("{{LOGO}}", logo)}</div>
<script>{three}</script>
<script>{engine}
{read(HERE / "src/stage.js")}</script></body></html>
"""
(ROOT / "cwg-explain-dynamic-cooling.html").write_text(html, encoding="utf-8", newline="\n")
print("cwg-explain-dynamic-cooling.html", len(html))
