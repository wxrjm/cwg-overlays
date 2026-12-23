"""One-time setup: CWG fonts, logo, Florence cloud texture and globe outline. Created by Ricky Matthews for the Carolina Weather Group
   python bake.py        (needs fonttools, brotli, numpy, opencv, pillow; npm for the globe outline)"""
import re,base64,io,json,subprocess,os,numpy as np
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image
R=Path(__file__).resolve().parents[2];B=Path(__file__).parent/'build';B.mkdir(exist_ok=True);FD=Path.home()/'.fonts';FD.mkdir(exist_ok=True)
dot=(R/'cwg-dot-cameras.html').read_text()
for f in re.findall(r"@font-face\{[^}]*\}",dot):
    w=re.search(r'font-weight:\s*(\d+)',f).group(1);t=TTFont(io.BytesIO(base64.b64decode(re.search(r'base64,([A-Za-z0-9+/=]+)',f).group(1))));t.flavor=None
    n=f'CWGBarlow{w}'
    for r in t['name'].names:
        if r.nameID in(1,3,4,6,16):r.string=n
        if r.nameID in(2,17):r.string='Regular'
    t['OS/2'].usWeightClass=400;t['OS/2'].fsSelection=64;t['head'].macStyle=0;t.save(FD/f'{n}.ttf');print(n,len(t.getGlyphOrder()))
subprocess.run(['fc-cache','-f'])
(B/'logo.png').write_bytes(base64.b64decode(re.search(r'alt="Carolina Weather Group" src="data:image/png;base64,([^"]+)"',dot).group(1)))
j=re.search(r'base64,([^"]+)"',(R/'hurricane-3d/texture.js').read_text()).group(1);im=Image.open(io.BytesIO(base64.b64decode(j))).convert('RGB');print('texture',im.size,Image.open(B/'logo.png').size)
np.asarray(im.resize((1024,1024),Image.LANCZOS)).astype(np.float32).__truediv__(255).tofile(B/'sat.f32')
if not (B/'land.json').exists():
    subprocess.run('cd /tmp && npm pack world-atlas@2 --silent && tar xzf world-atlas-2*.tgz',shell=True,check=True)
    t=json.load(open('/tmp/package/land-110m.json'));sx,sy=t['transform']['scale'];tx,ty=t['transform']['translate'];A=[]
    for a in t['arcs']:
        x=y=0;q=[]
        for dx,dy in a:x+=dx;y+=dy;q.append((x*sx+tx,y*sy+ty))
        A.append(q)
    out=[]
    for g in t['objects']['land']['geometries']:
        for p in ([g['arcs']] if g['type']=='Polygon' else g['arcs']):
            q=[]
            for i in p[0]:q+=A[i] if i>=0 else A[~i][::-1]
            out.append([(round(a,2),round(b,2)) for a,b in q])
    json.dump(out,open(B/'land.json','w'))
