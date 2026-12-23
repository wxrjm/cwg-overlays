"""Turns the raw landscape, relief and cloud art into the files the page embeds. Created by Ricky Matthews for the Carolina Weather Group
   python bake.py RAWDIR     (needs numpy, opencv, pillow; RAWDIR holds the terrain.c output, Natural Earth shadedrelief.jpg and us/world-atlas json)"""
import json,sys,numpy as np,cv2
from pathlib import Path
from PIL import Image
R=Path(sys.argv[1]);O=Path(__file__).parent/'src';W,H=2688,1302;K=1.4
raw=lambda n:np.fromfile(R/f'{n}.raw',np.uint8).reshape(H,W,4)
sun,storm,slide=raw('sun'),raw('storm'),raw('slide')
for n,a in (('sun',sun),('storm',storm)):Image.fromarray(a,'RGBA').save(O/f'land-{n}.webp',quality=80,method=6)
# data layer: height above creek, distance along creek, slide coordinate
d=np.fromfile(R/'data.raw',np.float32).reshape(H,W,4)
fx0,fx1,fy0,fy1=1360,2688,560,1080
q=d[fy0:fy1,fx0:fx1];o=np.zeros(q.shape[:2]+(3,),np.uint8)
o[...,0]=np.clip(q[...,0]*4+8,0,255);o[...,1]=np.mod(q[...,1]*2,256);o[...,2]=(q[...,0]<900)*255
o[...,1][q[...,0]>900]=0;Image.fromarray(o).save(O/'flood.png')
m=d[...,3]>.02;ys,xs=np.where(m);sx0,sx1,sy0,sy1=xs.min()-6,xs.max()+6,ys.min()-6,ys.max()+6
rgb=slide[sy0:sy1,sx0:sx1].copy();rgb[...,3]=(np.clip(d[sy0:sy1,sx0:sx1,3],0,1)*255);Image.fromarray(rgb,'RGBA').save(O/'slide.webp',quality=84,method=6)
c=np.clip(d[sy0:sy1,sx0:sx1,2],0,1)*254;Image.fromarray(np.dstack([c.astype(np.uint8)]*3)).save(O/'slide-u.png')
# relief map of the Carolinas (Natural Earth), sharpened with fine ridge texture where the real mountains are
im=cv2.imread(str(R/'bm/mpl_toolkits/basemap_data/shadedrelief.jpg'));k=im.shape[1]/360
LON,LAT,PX=-79.75,34.55,190;KX=np.cos(np.radians(35));w,h=1920,930
X,Y=np.meshgrid(np.arange(w),np.arange(h));lon=(X-w/2)/(PX*KX)+LON;lat=LAT-(Y-h/2)/PX
r=cv2.remap(im,((lon+180)*k-.5).astype(np.float32),((90-lat)*k-.5).astype(np.float32),cv2.INTER_LANCZOS4).astype(np.float32)
mt=np.clip((r[...,2]-r[...,1]+34)/48,0,1);mt=cv2.GaussianBlur(mt,(0,0),7)
L=r.mean(2);L=L-cv2.GaussianBlur(L,(0,0),16);rng=np.random.default_rng(4)
def noise(sx,sy,ang):
    n=rng.random((1500,2200)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),sigmaX=sx,sigmaY=sy);n=(n-n.mean())/n.std();M=cv2.getRotationMatrix2D((1100,750),ang,1);return cv2.warpAffine(n,M,(2200,1500))[280:280+h,140:140+w]
rid=1-np.abs(noise(15,5,40)*.8+noise(7,4,15)*.3);gy,gx=np.gradient(cv2.GaussianBlur(rid,(0,0),2));hs=(-gx-gy)
elev=np.clip(mt*1.25,0,1)[...,None]
low,hi=np.array([112,158,134.]),np.array([92,120,112.])  # bgr
base=np.array([118,170,150.])*(1-elev)+np.array([84,124,128.])*elev
base=base+(L*1.35)[...,None]+(hs*170*elev[...,0]+hs*8)[...,None]
Image.fromarray(np.clip(base,0,255).astype(np.uint8)[...,::-1]).save(O/'relief.webp',quality=82,method=6)
Image.fromarray((np.clip(mt,0,1)*255).astype(np.uint8)).resize((480,232)).save('/tmp/w/mt.png')
# outlines
def topo(p,name,ok):
    t=json.load(open(p));sx,sy=t['transform']['scale'];tx,ty=t['transform']['translate'];A=[]
    for a in t['arcs']:
        x=y=0;q=[]
        for dx,dy in a:x+=dx;y+=dy;q.append((x*sx+tx,y*sy+ty))
        A.append(q)
    out=[]
    def ring(ids):
        q=[]
        for i in ids:q+=(A[i] if i>=0 else A[~i][::-1])[1 if q else 0:]
        return q
    for g in t['objects'][name]['geometries']:
        if ok(g):
            for poly in ([g['arcs']] if g['type']=='Polygon' else g['arcs']):out.append((g.get('id'),ring(poly[0])))
    return out
def px(q):
    o=[]
    for a,b in q:
        p=(round((a-LON)*PX*KX+w/2,1),round((LAT-b)*PX+h/2,1))
        if not o or abs(p[0]-o[-1][0])+abs(p[1]-o[-1][1])>1.1:o.append(p)
    return o
from shapely.geometry import Polygon,box
bb=box(-88,30,-70,39);geo={'land':[],'st':[],'nc':[],'sc':[]}
for i,q in topo(R/'atl/package/states-10m.json','states',lambda g:g['id'] in('37','45','13','47','51','54','21','01','24','10','12','39')):
    g=Polygon(q).buffer(0).intersection(bb)
    for u in getattr(g,'geoms',[g]):
        if u.is_empty or u.area<.0006:continue
        z=px(u.exterior.coords);geo['nc' if i=='37' else 'sc' if i=='45' else 'st'].append(z)
del geo['land'];(O/'geo.json').write_text(json.dumps(geo,separators=(',',':')))
(O/'hgt.json').write_text((R/'hgt.json').read_text())
# cloud puffs: domed noise lit from the upper right, one bright set and one dark set
yy,xx=np.mgrid[0:256,0:256].astype(np.float32);S=[]
for v in range(6):
    rg=np.random.default_rng(40+v)
    def nz(s,o):
        a=0;amp=1;t=0
        for _ in range(o):
            g=rg.random((int(256/s)+3,)*2).astype(np.float32);a=a+amp*(cv2.resize(g,(int(g.shape[1]*s),)*2,interpolation=cv2.INTER_CUBIC)[:256,:256]-.5);t+=amp;amp*=.55;s=max(s/2,2)
        return a/t
    wx,wy=xx+nz(60,4)*80,yy+nz(60,4)*80;hgt=np.zeros((256,256),np.float32)
    for i in range(16):
        a=rg.random()*6.28;ra=(rg.random()**.6)*62 if i else 0;x,y,r_=128+np.cos(a)*ra,132+np.sin(a)*ra*.8,rg.uniform(38,62) if i else 70
        hgt=np.maximum(hgt,np.sqrt(np.maximum(r_*r_-(wx-x)**2-(wy-y)**2,0)))
    al=np.clip(cv2.GaussianBlur(np.clip(hgt/34,0,1),(0,0),8)*1.05,0,1);ed=np.clip(1-np.hypot(xx-128,yy-128)/124,0,1);al*=np.clip(ed*4,0,1)
    al=np.clip(al*(1+nz(30,4)*1.4*(1-al)),0,1)
    sf=cv2.GaussianBlur(hgt,(0,0),6)+nz(44,4)*30;gy,gx=np.gradient(sf);n=np.dstack((-gx,-gy,np.full_like(gx,.95)));n/=np.linalg.norm(n,axis=2,keepdims=True)
    lit=cv2.GaussianBlur(np.clip(n@(np.array([.45,-.72,.5])/.98),0,1).astype(np.float32),(0,0),2.5)
    for br in (1,0):
        sh=np.clip((.58 if br else .22)+(.5 if br else .3)*lit-.12*(yy/256-.5)+nz(40,4)*.12,0,1)
        co=np.array([(44,54,74),(84,97,120),(140,153,174),(203,212,225),(252,253,255)],np.float32);c3=np.dstack([np.interp(sh,[0,.25,.5,.75,1],co[:,i]) for i in range(3)])
        S.append(np.dstack((c3,al*255)).astype(np.uint8))
Image.fromarray(np.vstack([np.hstack(S[0::2]),np.hstack(S[1::2])]),'RGBA').save(O/'puffs.webp',quality=86,method=6)
(O/"rect.json").write_text(json.dumps(dict(slide=[int(v) for v in(sx0,sy0,sx1,sy1)],flood=[fx0,fy0,fx1,fy1])))
