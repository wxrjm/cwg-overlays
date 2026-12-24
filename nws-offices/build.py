"""CWG - NWS offices by county (NC + SC).
Builds cwg-nws-offices.html (1920x1080). Add ?names=0 for a clean on-air version.
County assignments: NWS 2026 NC and 2024 SC fire weather operating plans.
County shapes: us-atlas 10m (US Census cartographic boundaries).
Usage: python build.py counties-10m.json  (run from the nws-offices folder)
"""
import base64, io, json, math, re, sys
from pathlib import Path
from PIL import ImageFont
from shapely.geometry import shape, box, Polygon, MultiPolygon
from shapely.ops import unary_union, linemerge
from shapely import affinity
from shapely.prepared import prep

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
W, H = 1920, 1080

OFFICES = {
 'RNK': ('Blacksburg, VA', '#3c8a3a'),
 'RAH': ('Raleigh, NC', '#6a3d9a'),
 'AKQ': ('Wakefield, VA', '#9c6b00'),
 'MRX': ('Morristown, TN', '#52607a'),
 'GSP': ('Greenville-Spartanburg, SC', '#123f8c'),
 'CAE': ('Columbia, SC', '#b8501a'),
 'CHS': ('Charleston, SC', '#9b1f4a'),
 'ILM': ('Wilmington, NC', '#0b6b6f'),
 'MHX': ('Newport/Morehead City, NC', '#1f78c1'),
}
COUNTIES = {
 '37': {
  'RNK': 'Alleghany, Ashe, Caswell, Rockingham, Stokes, Surry, Watauga, Wilkes, Yadkin',
  'GSP': 'Alexander, Avery, Buncombe, Burke, Cabarrus, Caldwell, Catawba, Cleveland, Davie, Gaston, Graham, Haywood, Henderson, Iredell, Jackson, Lincoln, Macon, Madison, McDowell, Mecklenburg, Mitchell, Polk, Rowan, Rutherford, Swain, Transylvania, Union, Yancey',
  'MHX': 'Beaufort, Carteret, Craven, Dare, Duplin, Greene, Hyde, Jones, Lenoir, Martin, Onslow, Pamlico, Pitt, Tyrrell, Washington',
  'MRX': 'Cherokee, Clay',
  'RAH': 'Alamance, Anson, Chatham, Cumberland, Davidson, Durham, Edgecombe, Forsyth, Franklin, Granville, Guilford, Halifax, Harnett, Hoke, Johnston, Lee, Montgomery, Moore, Nash, Orange, Person, Randolph, Richmond, Sampson, Scotland, Stanly, Vance, Wake, Warren, Wayne, Wilson',
  'AKQ': 'Bertie, Camden, Chowan, Currituck, Gates, Hertford, Northampton, Pasquotank, Perquimans',
  'ILM': 'Bladen, Brunswick, Columbus, New Hanover, Pender, Robeson',
 },
 '45': {
  'CHS': 'Allendale, Beaufort, Berkeley, Charleston, Colleton, Dorchester, Hampton, Jasper',
  'CAE': 'Aiken, Bamberg, Barnwell, Calhoun, Chesterfield, Clarendon, Edgefield, Fairfield, Kershaw, Lancaster, Lee, Lexington, McCormick, Newberry, Orangeburg, Saluda, Sumter, Richland',
  'GSP': 'Abbeville, Anderson, Cherokee, Chester, Greenville, Greenwood, Laurens, Oconee, Pickens, Spartanburg, Union, York',
  'ILM': 'Darlington, Dillon, Florence, Georgetown, Horry, Marion, Marlboro, Williamsburg',
 }}
WFO = {(st, n.strip()): o for st, d in COUNTIES.items() for o, s in d.items() for n in s.split(',')}
assert len(WFO) == 146

# ---- topojson decode, projected to the 1920x1080 stage (equirectangular)
topo = json.load(open(sys.argv[1]))
sx, sy = topo['transform']['scale']; tx, ty = topo['transform']['translate']
arcs = []
for a in topo['arcs']:
    x = y = 0; pts = []
    for dx, dy in a:
        x += dx; y += dy; pts.append((x*sx+tx, y*sy+ty))
    arcs.append(pts)
def ring(ids):
    out = []
    for i in ids:
        p = arcs[i] if i >= 0 else arcs[~i][::-1]
        out += p[1:] if out else p
    return out
def geom(g):
    polys = [g['arcs']] if g['type'] == 'Polygon' else g['arcs'] if g['type'] == 'MultiPolygon' else []
    ps = [Polygon(ring(p[0]), [ring(h) for h in p[1:]]).buffer(0) for p in polys]
    return unary_union(ps)
KY = 182.0; KX = KY*math.cos(math.radians(34.3))
LON0, LAT1, OX, OY = -84.322, 36.60, 262, 240
def project(g):
    return affinity.affine_transform(g, [KX, 0, 0, -KY, OX-LON0*KX, OY+LAT1*KY])
C = {}
near = []
for g in topo['objects']['counties']['geometries']:
    st = g['id'][:2]
    if st in COUNTIES: C[(st, g['properties']['name'])] = project(geom(g))
for g in topo['objects']['states']['geometries']:
    if g['id'] in ('13', '47', '51', '21', '01', '54', '12'):
        near.append(project(geom(g)).intersection(box(0, 140, W, H)))
assert set(C) == set(WFO), set(C) ^ set(WFO)

def path(g, d=1):
    out = ''
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        if p.geom_type == 'Polygon':
            for r in [p.exterior, *p.interiors]:
                out += 'M' + 'L'.join(f'{x:.{d}f},{y:.{d}f}' for x, y in r.simplify(.25).coords[:-1]) + 'Z'
        elif p.geom_type == 'LineString':
            out += 'M' + 'L'.join(f'{x:.{d}f},{y:.{d}f}' for x, y in p.simplify(.25).coords)
    return out

# ---- brand font + logo, reused from an existing CWG overlay
src = (ROOT/'cwg-wind-gusts-24h.html').read_text()
faces = [l for l in src.splitlines() if l.startswith('@font-face') and 'Barlow CWG' in l]
logo = re.search(r'<img alt="Carolina Weather Group" src="([^"]+)"', src).group(1)
ttf = base64.b64decode(re.search(r'base64,([^)"\']+)', next(f for f in faces if 'font-weight:700' in f)).group(1))
F100 = ImageFont.truetype(io.BytesIO(ttf), 100)
tw = lambda s, size: F100.getlength(s)*size/100
CAP = .70

# ---- fit each name inside its county: horizontal first, tilted only if that is much bigger
def fit(name, g):
    big = max(getattr(g, 'geoms', [g]), key=lambda p: p.area)
    variants = [[name]] + ([name.split(' ')] if ' ' in name else [])
    best = (0, None)
    x0, y0, x1, y1 = big.bounds
    for ang in (0, -45, -60, -75, 45, 60, 75):
        for lines in variants:
            w1 = max(tw(l, 1) for l in lines); h1 = CAP + (len(lines)-1)*.95
            for size in [s/2 for s in range(42, 19, -1)]:
                eff = size if ang == 0 else size*.72
                if eff <= best[0]: break
                r = affinity.rotate(box(-w1*size/2-2, -h1*size/2-2.5, w1*size/2+2, h1*size/2+2.5), ang, origin=(0, 0))
                pp = prep(big); hit = None; hd = 1e9; c = big.representative_point() if not big.contains(big.centroid) else big.centroid
                n = 26
                for i in range(n+1):
                    for j in range(n+1):
                        x = x0+(x1-x0)*i/n; y = y0+(y1-y0)*j/n
                        dd = (x-c.x)**2+(y-c.y)**2
                        if dd < hd and pp.contains(affinity.translate(r, x, y)): hit, hd = (x, y), dd
                if hit:
                    best = (eff, (hit[0], hit[1], size, ang, lines)); break
    return best[1]

MANUAL = {('37', 'New Hanover'): (1292, 692, 15, 0)}   # offshore: (x, y, size, angle)
labels = ''
small = []
for k, g in sorted(C.items()):
    r = fit(k[1], g)
    if k in MANUAL: r = (*MANUAL[k], [k[1]])
    if not r:
        c = g.representative_point(); r = (c.x, c.y, 11, 0, [k[1]]); small.append((k, 'NOFIT'))
    x, y, s, a, lines = r
    s = min(s, 19)
    if s < 12: small.append((k, s, a))
    y0 = -((len(lines)-1)*.95*s)/2 + CAP*s/2
    t = ''.join(f'<text x="0" y="{y0+i*.95*s:.1f}" font-size="{s}">{l}</text>' for i, l in enumerate(lines))
    off = ' class="off"' if k in MANUAL else ''
    labels += f'<g transform="translate({x:.1f},{y:.1f}) rotate({a})"{off}>{t}</g>'
print('small/no fit:', small)

# ---- map layers
fills = ''.join(f'<path d="{path(C[k])}" fill="{OFFICES[WFO[k]][1]}"/>' for k in C)
county_lines = ''.join(f'<path d="{path(g)}"/>' for g in C.values())
region = {o: unary_union([C[k].buffer(.15) for k in C if WFO[k] == o]) for o in OFFICES}
keys = list(region)
def shared(a, b):
    l = a.boundary.intersection(b.buffer(.6))
    ls = [p for p in getattr(l, 'geoms', [l]) if p.geom_type == 'LineString']
    m = linemerge(ls) if len(ls) > 1 else (ls[0] if ls else l)
    return m
bord = ''.join(f'<path d="{path(shared(region[a], region[b]))}"/>' for i, a in enumerate(keys) for b in keys[i+1:] if region[a].distance(region[b]) < 1)
nc = unary_union([g.buffer(.15) for k, g in C.items() if k[0] == '37']); sc = unary_union([g.buffer(.15) for k, g in C.items() if k[0] == '45'])
state = path(shared(nc, sc)); outer = path(unary_union([nc, sc]))

# ---- office cards: x, y (left/top), leader line from -> to
f800 = ImageFont.truetype(io.BytesIO(base64.b64decode(re.search(r'base64,([^)"\']+)', next(f for f in faces if 'font-weight:800' in f)).group(1))), 100)
CARDS = {
 'RNK': (640, 166, (0, 1)), 'RAH': (1010, 166, (0, 1)), 'AKQ': (1370, 166, (0, 1)),
 'MRX': (30, 380, None), 'GSP': (30, 650, None), 'CAE': (250, 850, None),
 'CHS': (1130, 930, None), 'ILM': (1330, 800, None), 'MHX': (1480, 640, None),
}
ANCHOR = {'RNK': (819, 246), 'RAH': (1122, 249), 'AKQ': (1420, 248), 'MRX': (276, 487), 'GSP': (425, 597),
          'CAE': (644, 819), 'CHS': (985, 893), 'ILM': (1160, 731), 'MHX': (1318, 611)}
cards = leaders = ''
for o, (x, y, _) in CARDS.items():
    city, col = OFFICES[o]; h = 60; cw = 92
    full = cw + f800.getlength(city)*.30 + 32
    ax, ay = ANCHOR[o]
    cx = min(max(ax, x+20), x+full-20); cy = min(max(ay, y+h/2), y+h/2)
    if y+h < ay and x < ax < x+full: cx, cy = ax, y+h
    elif y > ay and x < ax < x+full: cx, cy = ax, y
    elif ax >= x+full: cx, cy = x+full, y+h/2
    elif ax <= x: cx, cy = x, y+h/2
    leaders += f'<path d="M{cx:.0f},{cy:.0f}L{ax:.0f},{ay:.0f}" stroke="#fff" stroke-width="9"/><path d="M{cx:.0f},{cy:.0f}L{ax:.0f},{ay:.0f}" stroke="{col}" stroke-width="5"/><circle cx="{ax:.0f}" cy="{ay:.0f}" r="8" fill="{col}" stroke="#fff" stroke-width="3"/>'
    cards += (f'<g transform="translate({x},{y})"><rect width="{full:.0f}" height="{h}" rx="10" fill="#fff"/>'
              f'<path d="M10,0H{cw}V{h}H10A10,10 0 0 1 0,{h-10}V10A10,10 0 0 1 10,0Z" fill="{col}"/>'
              f'<text x="{cw/2}" y="42" text-anchor="middle" font-size="35" font-weight="800" fill="#fff">{o}</text>'
              f'<text x="{cw+16}" y="40.5" font-size="30" font-weight="800" fill="#0b2550">{city}</text></g>')

html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>CWG NWS Offices by County</title>
<style>
{chr(10).join(faces)}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:100%;height:100%;overflow:hidden;background:#d5dde9;font-family:'Barlow CWG','Arial Narrow',sans-serif;color:#0b2550}}
#stage{{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center;background:#d5dde9}}
#map{{position:absolute;inset:0}}
header{{position:absolute;left:0;right:0;top:0;height:150px;background:linear-gradient(90deg,#062a66,#0a3d91);border-bottom:8px solid #4a90f0;color:#fff;padding:0 36px;display:flex;align-items:center;justify-content:space-between}}
h1{{font-weight:800;font-size:76px;line-height:1;letter-spacing:.01em}}
#sub{{display:inline-block;margin-top:4px;font-size:32px;font-weight:800;background:#fff;color:#0a3d91;border-radius:6px;padding:0 14px}}
header img{{height:132px}}
svg text{{font-family:'Barlow CWG','Arial Narrow',sans-serif}}
#names text{{font-weight:700;fill:#fff;text-anchor:middle}}
#names .off text{{fill:#0b2550}}
.clean #names{{display:none}}
</style></head><body>
<div id="stage">
<svg id="map" viewBox="0 0 1920 1080" width="1920" height="1080" fill="none" stroke-linejoin="round" stroke-linecap="round">
<g fill="#e9eef5" stroke="#fff" stroke-width="2">{''.join(f'<path d="{path(n)}"/>' for n in near)}</g>
<path d="{outer}" stroke="#fff" stroke-width="7"/>
<g>{fills}</g>
<g stroke="#fff" stroke-opacity=".5" stroke-width="1">{county_lines}</g>
<g stroke="#fff" stroke-width="5">{bord}</g>
<path d="{state}" stroke="#fff" stroke-width="6"/><path d="{state}" stroke="#0b2550" stroke-width="3"/>
<g id="names">{labels}</g>
<g>{leaders}</g>{cards}
</svg>
<header><div><h1>NWS OFFICES BY COUNTY</h1><div id="sub">NORTH &amp; SOUTH CAROLINA</div></div><img alt="Carolina Weather Group" src="{logo}"></header>
</div>
<script>
if(new URLSearchParams(location.search).get('names')==='0')document.body.classList.add('clean');
function fit(){{const s=Math.min(innerWidth/1920,innerHeight/1080);document.getElementById('stage').style.transform=`translate(-50%,-50%) scale(${{s}})`;}}
addEventListener('resize',fit);fit();
</script></body></html>'''
(ROOT/'cwg-nws-offices.html').write_text(html)
print(len(html)//1024, 'KB')
