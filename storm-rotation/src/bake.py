"""One-time setup: CWG fonts and logo, taken from the DOT camera overlay. Created by Ricky Matthews for the Carolina Weather Group
   python bake.py        (needs fonttools and brotli)"""
import re,base64,io,subprocess
from pathlib import Path
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[2];B=Path(__file__).parent/'build';B.mkdir(exist_ok=True);FD=Path.home()/'.fonts';FD.mkdir(exist_ok=True)
dot=(R/'cwg-dot-cameras.html').read_text(encoding='utf-8')
for f in re.findall(r"@font-face\{[^}]*\}",dot):
    w=re.search(r'font-weight:\s*(\d+)',f).group(1);t=TTFont(io.BytesIO(base64.b64decode(re.search(r'base64,([A-Za-z0-9+/=]+)',f).group(1))));t.flavor=None;n=f'CWGBarlow{w}'
    for r in t['name'].names:
        if r.nameID in(1,3,4,6,16):r.string=n
        if r.nameID in(2,17):r.string='Regular'
    t['OS/2'].usWeightClass=400;t['OS/2'].fsSelection=64;t['head'].macStyle=0;t.save(FD/f'{n}.ttf');print(n)
subprocess.run(['fc-cache','-f'])
(B/'logo.png').write_bytes(base64.b64decode(re.search(r'alt="Carolina Weather Group" src="data:image/png;base64,([^"]+)"',dot).group(1)))
