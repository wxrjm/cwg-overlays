"""Builds cwg-charlotte-skyline.html (one self-contained file) into the repo root.

    python build.py
"""
import base64
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
src = lambda n: (HERE / "src" / n).read_text(encoding="utf-8")
fonts = (ROOT / "hurricane-3d" / "fonts.css").read_text(encoding="utf-8")
logo = base64.b64encode((ROOT / "hurricane-3d" / "cwg-logo.png").read_bytes()).decode()
html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CWG Charlotte Skyline Forecast</title>
<style>{fonts}
{src('page.css')}</style></head><body>
{src('page.html')}
<script>const LOGO='data:image/png;base64,{logo}';</script>
<script>{src('city.js')}
{src('data.js')}
{src('scene.js')}
{src('app.js')}</script></body></html>
"""
out = ROOT / "cwg-charlotte-skyline.html"
out.write_text(html, encoding="utf-8")
print(out, round(len(html) / 1024), "KB")
