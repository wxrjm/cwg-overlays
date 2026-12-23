from lib import *
HAZE='#8b9398'
class Cam:
    def __init__(s,g,z,x=5.5,y=3.3,f=1000,hor=560): s.g=g; s.z=z; s.x=x; s.y=y; s.f=f; s.h=hor
    def p(s,X,Y,Z): d=Z-s.z; return 960+s.f*(X-s.x)/d, s.h+s.f*(s.y-Y)/d
    def fog(s,c,Z,k=230): return mix(c,HAZE,.92*(1-math.exp(-max(Z-s.z,0)/k)))
    def poly(s,pts,c,a=1,fog=True,near=1.1,fz=None):
        n=s.z+near; o=[]
        for i,q in enumerate(pts):
            r=pts[i-1]
            if (q[2]>=n)!=(r[2]>=n): k=(n-r[2])/(q[2]-r[2]); o.append((r[0]+(q[0]-r[0])*k,r[1]+(q[1]-r[1])*k,n))
            if q[2]>=n: o.append(q)
        if len(o)<3: return
        z=fz if fz is not None else sum(q[2] for q in pts)/len(pts); s.g.poly([s.p(*q) for q in o],s.fog(c,z) if fog else c,a)
    def line(s,a_,b_,w,c,a=1,minw=.8):
        n=s.z+1.1
        if a_[2]<n and b_[2]<n: return
        if a_[2]<n: k=(n-a_[2])/(b_[2]-a_[2]); a_=tuple(a_[i]+(b_[i]-a_[i])*k for i in range(3))
        if b_[2]<n: k=(n-b_[2])/(a_[2]-b_[2]); b_=tuple(b_[i]+(a_[i]-b_[i])*k for i in range(3))
        z=(a_[2]+b_[2])/2; s.g.line([s.p(*a_),s.p(*b_)],max(minw,w*s.f/(z-s.z)),s.fog(c,z),a)
    def strip(s,X0,X1,Y,Z0,Z1,c,a=1):          # flat ground strip, sliced so the haze builds with distance
        z=max(Z0,s.z+1.1); step=6
        while z<Z1: e=min(Z1,z+step); s.poly([(X0,Y,z),(X1,Y,z),(X1,Y,e),(X0,Y,e)],c,a); z=e; step*=1.5
def rearcar(g,x,y,w,body='#1974ff',brake=0,t=0):
    c=g.c; c.save(); c.translate(x,y+math.sin(t*19)*w*.0022); s=w/200; c.scale(s,s); dk=mix(body,'#000000',.32)
    g.ell(0,2,112,9,'#000000',.45)
    for q in (-1,1): g.rect(q*78-17,-30,34,32,'#121318',1,6)
    def sh(p,col,lw=12): c.new_path(); [c.line_to(*q) for q in p]; c.close_path(); g.col(col); c.fill_preserve(); c.set_line_width(lw); c.stroke()
    sh([(-58,-136),(58,-136),(80,-92),(-80,-92)],body)
    g.poly([(-52,-133),(52,-133),(71,-94),(-71,-94)],'#1c2940'); g.poly([(-46,-133),(-18,-133),(-34,-94),(-66,-94)],'#6d87ab',.45)
    for q in (-1,1): g.rect(q*28-13,-116,26,24,'#0f1828',1,6)
    sh([(-88,-88),(88,-88),(93,-38),(-93,-38)],body,10); g.grad(-92,-92,184,18,[(0,'#ffffff',.28),(1,'#ffffff',0)])
    g.rect(-94,-46,188,24,dk,1,7); g.line([(-60,-60),(60,-60)],1.6,dk); g.rect(-24,-56,48,17,'#e9edf2',1,3)
    for q in (-1,1):
        g.rect(q*71-19,-82,38,17,'#ff4238' if brake else '#c1221f',1,5); g.rect(q*71-19,-82,38,6,'#ff8a80',.6,3); g.rect(q*101-8,-98,16,11,dk,1,4)
        g.glow(q*71,-73,46 if not brake else 80,'#ff3b30',.35+.4*brake)
    c.restore()
def oncoming(cam,X,Z,col):
    d=Z-cam.z
    if d<4 or d>260: return
    x,y=cam.p(X,0,Z); s=cam.f*1.85/d/200; g=cam.g; c=g.c; c.save(); c.translate(x,y); c.scale(s,s); b=cam.fog(col,Z)
    g.ell(0,2,112,9,'#000000',.4); [g.rect(q*78-17,-30,34,32,'#121318',1,6) for q in (-1,1)]
    g.poly([(-58,-140),(58,-140),(84,-90),(-84,-90)],b); g.poly([(-51,-134),(51,-134),(72,-94),(-72,-94)],'#24344d'); g.rect(-96,-92,192,66,b,1,16); g.rect(-40,-66,80,18,'#1a1f2a',1,4)
    c.restore()
    for q in (-1,1): g.circ(x+q*72*s,y-66*s,13*s,'#fffbe6'); g.glow(x+q*72*s,y-66*s,max(14,80*s),'#fff3c4',.75)
CON='#a9a79f'
def overpass(cam,Z,g):
    """cast concrete and girder bridge crossing the highway at Z"""
    if Z+13-cam.z<1.2: return
    Zb=Z+13; Yb,Yg,Yd,Yp=5.3,6.7,7.1,8.15; und='#3d3f42'; L,R=-46,52
    for sgn,xi,xo in ((1,19,31),(-1,-21,-33)):                                   # embankment and slope paving
        cam.poly([(xi,0,Zb),(xo,Yg,Zb),(xo+sgn*46,Yg,Zb),(xo+sgn*46,0,Zb)],'#46573f')
        cam.poly([(xi,0,Z),(xo,Yb+.2,Z),(xo,Yb+.2,Zb),(xi,0,Zb)],'#8f8d86')
        for k in range(1,5): q=k/5; cam.line((xi+(xo-xi)*q,(Yb+.2)*q,Z),(xi+(xo-xi)*q,(Yb+.2)*q,Zb),.05,'#6f6e69')
        cam.poly([(xi+sgn*.6,0,Z),(xo,Yb,Z),(xo,Yg,Z),(xo+sgn*60,Yg,Z-1),(xo+sgn*60,0,Z-9),(xi+sgn*3,0,Z-6)],'#50633f')
    cam.poly([(L,Yb,Z),(R,Yb,Z),(R,Yb,Zb),(L,Yb,Zb)],und,fog=True)
    for i in range(1,7): zz=Z+13*i/7; cam.poly([(L,Yb,zz-.3),(R,Yb,zz-.3),(R,Yb,zz+.3),(L,Yb,zz+.3)],'#65665f'); cam.poly([(L,Yb-.02,zz+.3),(R,Yb-.02,zz+.3),(R,Yb-.02,zz+.62),(L,Yb-.02,zz+.62)],'#1f2124')
    for X in (17.2,-19.2,-2.5):                                                  # bents: columns and cap beam
        for zz in (Z+11,Z+6.5,Z+2):
            if zz-cam.z<1.3: continue
            r=.52; cam.poly([(X-r,0,zz),(X+r,0,zz),(X+r,Yb-.9,zz),(X-r,Yb-.9,zz)],'#8e8c85'); cam.poly([(X-r,0,zz),(X-r*.35,0,zz),(X-r*.35,Yb-.9,zz),(X-r,Yb-.9,zz)],'#b9b7ae'); cam.poly([(X+r*.45,0,zz),(X+r,0,zz),(X+r,Yb-.9,zz),(X+r*.45,Yb-.9,zz)],'#6a6963')
            cam.poly([(X-r-.12,0,zz-.02),(X+r+.12,0,zz-.02),(X+r+.12,.9,zz-.02),(X-r-.12,.9,zz-.02)],'#d6b23a' if X>0 else '#9b9991')
            if X>0:
                for k in range(3): cam.poly([(X-r-.12,.05+.3*k,zz-.03),(X+r+.12,.2+.3*k,zz-.03),(X+r+.12,.34+.3*k,zz-.03),(X-r-.12,.19+.3*k,zz-.03)],'#23252a')
        x0=X-.75; cam.poly([(x0,Yb-.95,Z+.6),(X+.75,Yb-.95,Z+.6),(X+.75,Yb,Z+.6),(x0,Yb,Z+.6)],'#a19f97')
        fx=x0 if X>cam.x else X+.75; cam.poly([(fx,Yb-.95,Z+.6),(fx,Yb,Z+.6),(fx,Yb,Zb-.6),(fx,Yb-.95,Zb-.6)],'#77756f')
    if Z-cam.z<1.3: return
    cam.poly([(L,Yb,Z),(R,Yb,Z),(R,Yb+.16,Z),(L,Yb+.16,Z)],'#7f8d86'); cam.poly([(L,Yb+.16,Z),(R,Yb+.16,Z),(R,Yg,Z),(L,Yg,Z)],'#5f7069')    # painted steel fascia girder
    cam.poly([(L,Yg-.55,Z),(R,Yg-.55,Z),(R,Yg,Z),(L,Yg,Z)],'#3e4a46',.65)
    cam.poly([(L,Yg-.02,Z-.36),(R,Yg-.02,Z-.36),(R,Yg-.02,Z+.2),(L,Yg-.02,Z+.2)],'#2f3231'); cam.poly([(L,Yg-.3,Z-.03),(R,Yg-.3,Z-.03),(R,Yg+.2,Z-.03),(L,Yg+.2,Z-.03)],'#2f3231')
    for i in range(int(L),int(R),2): cam.line((i,Yb+.1,Z-.02),(i,Yg,Z-.02),.07,'#4b5953')
    cam.poly([(L,Yg,Z-.35),(R,Yg,Z-.35),(R,Yd,Z-.35),(L,Yd,Z-.35)],'#b7b5ac'); cam.poly([(L,Yd,Z-.35),(R,Yd,Z-.35),(R,Yp,Z-.35),(L,Yp,Z-.35)],'#c6c4bb'); cam.poly([(L,Yp-.12,Z-.35),(R,Yp-.12,Z-.35),(R,Yp,Z-.35),(L,Yp,Z-.35)],'#dedcd3')
    r=random.Random(5)
    for i in range(int(L),int(R),4): cam.line((i,Yd,Z-.37),(i,Yp,Z-.37),.05,'#8f8d86')
    for i in range(46): X=r.uniform(L,R); cam.poly([(X,Yp-.1,Z-.38),(X+r.uniform(.08,.3),Yp-.1,Z-.38),(X+.12,Yp-r.uniform(.5,1.5),Z-.38)],'#5d5b55',.38)   # weather stains
    for i in range(int(L),int(R)+1,3): cam.line((i,Yp,Z-.2),(i,Yp+1.9,Z-.2),.07,'#59616a')
    for k in (.95,1.9): cam.line((L,Yp+k,Z-.2),(R,Yp+k,Z-.2),.06,'#59616a')
    if Z-cam.z<75:
        k=.32*cl((75-(Z-cam.z))/40)
        for i in range(int(L)*2,int(R)*2): cam.line((i/2,Yp,Z-.2),(i/2+.95,Yp+1.9,Z-.2),.02,'#78818b',k,.6); cam.line((i/2+.95,Yp,Z-.2),(i/2,Yp+1.9,Z-.2),.02,'#78818b',k,.6)
def panel(cam,X0,X1,Y0,Y1,Z,txt,sub=None,arrow=False,c='#0b6b43'):
    d=Z-cam.z
    if d<1.6: return
    g=cam.g; (x0,y0),(x1,y1)=cam.p(X0,Y1,Z),cam.p(X1,Y0,Z); w,h=x1-x0,y1-y0; g.rect(x0,y0,w,h,WHITE,1,h*.09); g.rect(x0+h*.035,y0+h*.035,w-h*.07,h-h*.07,cam.fog(c,Z,420),1,h*.07)
    if txt: g.text(txt,x0+w*(.40 if arrow else .5),y0+h*(.64 if not sub else .46),h*.40,WHITE,1,.5)
    if sub: g.text(sub,x0+w*.5,y0+h*.84,h*.27,WHITE,1,.5)
    if arrow: g.line([(x0+w*.76,y0+h*.72),(x0+w*.90,y0+h*.3)],h*.075,WHITE); g.line([(x0+w*.79,y0+h*.33),(x0+w*.905,y0+h*.28),(x0+w*.925,y0+h*.52)],h*.075,WHITE)
def highway(g,t,dur,deckbg,building,tor):
    v=23; cam=Cam(g,v*t-4,x=lerp(6.6,9.3,ss(t,3.3,5.4))); hz=cam.h; far=cam.z+900
    deckbg(g,t+3,y1=hz+46); g.grad(0,hz-190,W,200,[(0,HAZE,0),(1,HAZE,.75)])
    tor(g,330-t*7,215,hz+4,t,250,34,'#5a6473',fade=110,deb=.42); g.grad(0,hz-60,W,64,[(0,HAZE,0),(1,HAZE,.55)])
    # distant tree lines and ground
    r=random.Random(4)
    for k,(cc,hh) in enumerate((('#6f7b7e',16),('#4f5f5a',26))):
        P=[(-10,hz+6)]; x=-10
        while x<W+20: P+=[(x,hz+2-hh*r.uniform(.45,1)),(x+r.uniform(3,9),hz+2-hh*r.uniform(.3,.7))]; x+=r.uniform(8,18)
        g.poly(P+[(W+20,hz+8)],cc)
    g.grad(0,hz,W,H-hz,['#7f8a80','#55663f','#3a4c30'])
    e=cam.z+520
    cam.strip(-18.2,-3.2,.0,0,e,'#565a5f'); cam.strip(-2.2,14.6,.0,0,e,'#53575c'); cam.strip(11.3,14.6,.005,0,e,'#63666a'); cam.strip(-2.2,-.2,.005,0,e,'#63666a')
    # exit ramp peeling off to the right
    ZR=112; RP=[(11.3+(max(0,q)/70)**1.7*17,ZR+q) for q in range(0,121,2)]
    for (a_,za),(b_,zb) in zip(RP,RP[1:]): cam.poly([(a_,.01,za),(a_+4.6,.01,za),(b_+4.6,.01,zb),(b_,.01,zb)],'#5b5f64')
    for q in (0,4.6):
        for (a_,za),(b_,zb) in zip(RP,RP[1:]): cam.line((a_+q,.02,za),(b_+q,.02,zb),.14,'#e8e8e2')
    for X in (.9,2.8,4.6,6.5,8.3,10.2): cam.strip(X-.32,X+.32,.008,0,cam.z+90,'#474b50',.5)
    cam.strip(-.12,.06,.02,0,e,'#e3b43a'); cam.strip(11.15,11.3,.02,0,ZR+2,'#e8e8e2'); cam.strip(-3.6,-3.45,.02,0,e,'#e3b43a'); cam.strip(-15.0,-14.85,.02,0,e,'#e8e8e2')
    z0=math.floor(cam.z/12)*12
    for X in (3.75,7.45,-7.3,-11.1):
        for i in range(22):
            z=z0+i*12; cam.poly([(X-.08,.02,z),(X+.08,.02,z),(X+.08,.02,z+3.4),(X-.08,.02,z+3.4)],'#ecece6')
    items=[]; ZO=82
    for i in range(12):                                                            # double-arm light poles on the median
        z=(math.floor(cam.z/42)+i)*42+18
        def pole(z=z):
            cam.line((-2.7,.8,z),(-2.7,11,z),.2,'#7b838b')
            for s in (-1,1): cam.line((-2.7,10.8,z),(-2.7+s*2.6,11.5,z),.12,'#7b838b'); cam.line((-2.7+s*2.4,11.5,z),(-2.7+s*3.5,11.55,z),.24,'#596069'); 
            for s in (-1,1):
                if z-cam.z>2: x,y=cam.p(-2.7+s*3,11.4,z); g.glow(x,y,min(120,900/(z-cam.z)),'#ffe2a0',.55); g.circ(x,y,min(9,70/(z-cam.z)),'#fff2cf')
        if abs(z-ZO-6)>9: items.append((z,pole))
    items.append((ZO,lambda:overpass(cam,ZO,g)))
    def gantry(z,X0,X1,sg):
        def f():
            for X in (X0,X1): cam.line((X,0,z),(X,8.6,z),.32,'#7b838b')
            for Y in (7.2,8.5): cam.line((X0,Y,z),(X1,Y,z),.16,'#8b939b')
            n=12
            for i in range(n): a_,b_=X0+(X1-X0)*i/n,X0+(X1-X0)*(i+1)/n; cam.line((a_,7.2 if i%2 else 8.5,z),(b_,8.5 if i%2 else 7.2,z),.08,'#8b939b')
            for s in sg: panel(cam,*s[:4],z-.3,*s[4:])
        return f
    items.append((38,gantry(38,-2.7,16.2,[(9.4,15.4,5.7,8.9,'EXIT','1/4 MILE'),(1.3,7.2,5.9,8.7,'NORTH')])))
    def gore():
        for X in (13.2,15.6): cam.line((X,0,152),(X,2.2,152),.14,'#8b939b')
        panel(cam,12.3,16.5,2.0,4.2,151.8,'EXIT',None,True)
    items.append((152,gore))
    def build():
        z=196; s=cam.f/(z-cam.z)
        if s<=0: return
        x,y=cam.p(27,0,z); g.c.save(); g.c.translate(x,y); g.c.scale(s*27/560,s*27/560); cam.g.rect(-60,-6,700,40,'#6b7074'); building(g,0,0,560,330); g.rect(0,-330,560,330,HAZE,.34*(1-ss(t,2,5.6))); g.c.restore()
    items.append((196,build))
    for X,Z,c_ in ((-9,150,'#d8dce2'),(-12.8,205,'#8a2f2a'),(-5.4,262,'#39424f')): items.append((Z-t*24,lambda X=X,Z=Z,c_=c_:oncoming(cam,X,Z-t*24,c_)))
    for z,X in ((52,24),(64,33),(120,48),(150,56),(178,58),(30,30),(58,-30),(96,-40),(140,-34),(20,-27),(230,62),(240,70)):
        def tr(z=z,X=X):
            if z-cam.z<3: return
            x,y=cam.p(X,0,z); s=cam.f/(z-cam.z); rr=random.Random(z*7+X); hh=9*s; P=[(x,y-hh)]
            for sg in (1,-1):
                Q=[(x+sg*hh*.24*(j/11)*(1.12 if j%2 else .66)*rr.uniform(.85,1.15),y-hh+hh*.94*j/11) for j in range(1,12)]; P=P+Q if sg==1 else P+Q[::-1]
            g.rect(x-hh*.02,y-hh*.1,hh*.04,hh*.1,'#2d261f'); g.poly(P,cam.fog('#2c4636',z,300))
        if not (ZO-8<z<ZO+20): items.append((z,tr))
    # barrier and guardrail in slices, sorted with everything else
    zs=math.floor(cam.z/6)*6
    for i in range(60):
        z=zs+i*6
        def wall(z=z):
            a_,b_=z,z+6
            for x0,x1,s in ((-2.35,-2.55,1),): cam.poly([(-2.35,0,a_),(-2.55,.33,a_),(-2.55,.33,b_),(-2.35,0,b_)],'#c2c0b7'); cam.poly([(-2.55,.33,a_),(-2.68,.92,a_),(-2.68,.92,b_),(-2.55,.33,b_)],'#aaa89f'); cam.poly([(-2.68,.92,a_),(-2.88,.92,a_),(-2.88,.92,b_),(-2.68,.92,b_)],'#d6d4cb')
            cam.line((-2.36,0,a_),(-2.68,.92,a_),.04,'#77756e')
            if not (ZR-4<z<ZR+90):
                for q in (0,2,4): cam.line((15.3,0,z+q),(15.3,.78,z+q),.13,'#6b6257')
                cam.poly([(15.2,.45,a_),(15.2,.80,a_),(15.2,.80,b_),(15.2,.45,b_)],'#aab1b7'); cam.line((15.18,.62,a_),(15.18,.62,b_),.05,'#717980'); cam.line((15.18,.79,a_),(15.18,.79,b_),.03,'#d9dee2')
        items.append((z+3,wall))
    cz=cam.z+8.6; 
    for z,f in sorted(items,key=lambda q:-q[0]):
        if z<cz: break
        f()
    # wet-road reflections and the car
    cx=lerp(5.6,9.3,ss(t,2.9,4.6)); x,y=cam.p(cx,0,cz); w=cam.f*1.95/8.6; g.glow(x-w*.36,y+26,90,'#ff3b30',.28); g.glow(x+w*.36,y+26,90,'#ff3b30',.28)
    rearcar(g,x,y,w,t=t)
    if t>3.7 and (t*2.6)%1<.55: g.glow(x+w*.44,y-w*.36,70,'#ffb020',.95); g.circ(x+w*.42,y-w*.365,9,'#ffc34a')
    for z,f in sorted(items,key=lambda q:-q[0]):
        if z<cz: f()
    bz=ZO-cam.z
    if bz>12: bx,by=cam.p(7.3,6.9,ZO); badge(g,bx,max(by,255),lerp(44,78,cl((60-bz)/40)),False,pop(t,1.0)*(1-ss(t,2.75,3.0)))
    if t>4.1: bx,by=cam.p(40.5,17.5,196); badge(g,min(bx,1800),max(by,240),58,True,pop(t,4.2))
