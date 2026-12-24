"""Turns the raw landscape, relief and outlines into the files the page embeds. Created by Ricky Matthews for the Carolina Weather Group
   python bake.py RAWDIR   (numpy, opencv, pillow, shapely; RAWDIR holds the terrain.c output, Natural Earth shadedrelief.jpg from the
   basemap-data package under bm/, and the us-atlas npm package under atl/)"""
import json,sys,numpy as np,cv2
from pathlib import Path
from PIL import Image
from shapely.geometry import Polygon,box,LineString
R=Path(sys.argv[1]);O=Path(__file__).parent/'src';W,H=2688,1302
for n in ('sun-bare','storm-bare','storm-peaks','storm-snow','sun-snow'):
    a=np.fromfile(R/f'{n}.raw',np.uint8).reshape(H,W,4);Image.fromarray(a,'RGBA').resize((1920,930),Image.LANCZOS).save(O/f'{n}.webp',quality=84,method=6)
    b=np.fromfile(R/'tall'/f'{n}.raw',np.uint8).reshape(1806,W,4);Image.fromarray(b,'RGBA').resize((2150,1445),Image.LANCZOS).save(O/f'{n}-tall.webp',quality=82,method=6)
(O/'hgt.json').write_text((R/'hgt.json').read_text())
w,h=1920,930
# regional relief, winter tint, lakes and ocean in CWG blue
im=cv2.imread(str(R/'bm/mpl_toolkits/basemap_data/shadedrelief.jpg'));k=im.shape[1]/360
lake=np.zeros((im.shape[0]+2,im.shape[1]+2),np.uint8);g=cv2.GaussianBlur(im,(3,3),0)
for lo,la in ((-88,47.7),(-86,47.3),(-87,43.5),(-86.9,42.5),(-82.5,44.8),(-81.2,42.2),(-82.4,41.8),(-80,42.5),(-77.8,43.6),(-81,45.2),(-82.7,42.45)):
    cv2.floodFill(g,lake,(int((lo+180)*k),int((90-la)*k)),0,(3,3,3),(3,3,3),4|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE|(255<<8))
lake=cv2.morphologyEx(lake[1:-1,1:-1],cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
sea=(((im[...,0].astype(int)-im[...,2]>14)&(im[...,0]>186))*255).astype(np.uint8)
ncc,lb,st_,_=cv2.connectedComponentsWithStats(sea,connectivity=4);sea=(np.isin(lb,np.where(st_[:,4]>4000)[0][1:])*255).astype(np.uint8)  # drop bright ridge flecks
class P:
    def __init__(s,lon,lat,px,ref):s.lon,s.lat,s.px,s.kx=lon,lat,px,float(np.cos(np.radians(ref)))
    def __call__(s,a,b):return (a-s.lon)*s.px*s.kx+w/2,(s.lat-b)*s.px+h/2
A,B=P(-82.3,37.7,78,38),P(-82.3,35.62,440,35.8)
def region(name,y0,y1):
  X,Y=np.meshgrid(np.arange(w),np.arange(y0,y1));lon=(X-w/2)/(A.px*A.kx)+A.lon;lat=A.lat-(Y-h/2)/A.px
  mx,my=((lon+180)*k-.5).astype(np.float32),((90-lat)*k-.5).astype(np.float32)
  r=cv2.remap(im,mx,my,cv2.INTER_LANCZOS4).astype(np.float32);wt=np.maximum(cv2.remap(lake,mx,my,cv2.INTER_CUBIC),cv2.remap(sea,mx,my,cv2.INTER_CUBIC))
  wt=np.clip((cv2.GaussianBlur(wt.astype(np.float32),(0,0),1.6)/255-.5)*3+.5,0,1)[...,None]
  L=r.mean(2);q=1-cv2.dilate(wt[...,0],np.ones((5,5)));D=(L-cv2.GaussianBlur(L*q,(0,0),40)/np.maximum(cv2.GaussianBlur(q,(0,0),40),.02))*q;mt=np.clip((r[...,2]-r[...,1]+20)/40,0,1);mt=cv2.GaussianBlur(mt,(0,0),5)[...,None]
  land=np.array([122,150,146.])*(1-mt)+np.array([112,136,150.])*mt+D[...,None]*1.5
  dp=cv2.GaussianBlur(wt[...,0],(0,0),26)[...,None];water=np.array([214,150,78.])*(1-dp)+np.array([170,92,26.])*dp
  Image.fromarray(np.clip(land*(1-wt)+water*wt,0,255).astype(np.uint8)[...,::-1]).save(O/name,quality=84,method=6)
region('region.webp',0,h);region('region-tall.webp',-400,1400)
# outlines
def topo(p,name,ok):
    t=json.load(open(p));sx,sy=t['transform']['scale'];tx,ty=t['transform']['translate'];Q=[]
    for a in t['arcs']:
        x=y=0;q=[]
        for dx,dy in a:x+=dx;y+=dy;q.append((x*sx+tx,y*sy+ty))
        Q.append(q)
    out=[]
    for g in t['objects'][name]['geometries']:
        if ok(g):
            for poly in ([g['arcs']] if g['type']=='Polygon' else g['arcs']):
                q=[]
                for i in poly[0]:q+=(Q[i] if i>=0 else Q[~i][::-1])[1 if q else 0:]
                if len(q)>3:out.append((g['id'],g['properties']['name'],Polygon(q).buffer(0)))
    return out
def px(f,ring,tol):
    o=[]
    for a,b in ring:
        x,y=f(a,b);p=(round(x,1),round(y,1))
        if not o or abs(p[0]-o[-1][0])+abs(p[1]-o[-1][1])>tol:o.append(p)
    return o
def clip(l,bb,f,tol,mina):
    o=[]
    for i,n,g in l:
        g=g.intersection(bb)
        for u in getattr(g,'geoms',[g]):
            if u.geom_type=='Polygon' and u.area>mina:o.append((i,n,px(f,u.exterior.coords,tol)))
    return o
atl=R/'atl/package';S=topo(atl/'states-10m.json','states',lambda g:g['id']not in('02','15','72'));C=topo(atl/'counties-10m.json','counties',lambda g:g['id'][:2]in('37','47','51','45','13','21'))
geo={'us':[q for i,n,q in clip(S,box(-104,24,-62,52),A,1.2,.01)],'nc1':[q for i,n,q in clip([s for s in S if s[0]=='37'],box(-104,24,-62,52),A,1.2,.02)]}
bb=box(-86,32.6,-79,38.4);TN=[g for i,n,g in S if i=='47'][0];BORDER='Ashe Avery Cherokee Graham Haywood Madison Mitchell Swain Watauga Yancey'.split()
FL='Alleghany Buncombe Henderson Transylvania Jackson Macon Clay McDowell Burke Caldwell Wilkes'.split()
nc=clip([c for c in C if c[0][:2]=='37'],bb,B,1.2,.001);touch=sorted({n for i,n,g in C if i[:2]=='37' and g.buffer(.004).intersects(TN)});print('touch TN:',touch);assert touch==sorted(BORDER)
geo.update(most=[q for i,n,q in nc if n in BORDER],some=[q for i,n,q in nc if n in FL],rest=[q for i,n,q in nc if n not in BORDER+FL],oth=[q for i,n,q in clip([c for c in C if c[0][:2]!='37'],bb,B,1.6,.002)],st2=[q for i,n,q in clip(S,bb,B,1.2,.01)],nc2=[q for i,n,q in clip([s for s in S if s[0]=='37'],bb,B,1.2,.05)])
ncp=max((g for i,n,g in S if i=='37'),key=lambda g:g.area);ln=TN.buffer(.003).intersection(ncp.exterior);pts=[p for g in getattr(ln,'geoms',[ln]) for p in g.coords];pts.sort(key=lambda p:p[0]);geo['line']=px(B,pts,14)
geo['A']=[A.lon,A.lat,A.px,A.kx];geo['B']=[B.lon,B.lat,B.px,B.kx]
(O/'geo.json').write_text(json.dumps(geo,separators=(',',':')))
