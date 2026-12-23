import math, random, functools
import cairocffi as cairo, numpy as np
from PIL import Image
W,H,FPS=1920,1080,30
NAVY='#0b1f4d'; BLUE='#0a3d91'; SKY='#1974ff'; LITE='#4d8ef0'; GRAY='#e6ebf2'; WHITE='#ffffff'
GOOD='#1fa35b'; BAD='#d92332'; AMBER='#ffb81c'
HAZ={'tornado':('#8f0f1b','#c91a2a','#ff6b74'),'flood':('#0b5a30','#148a4a','#5fd694'),'storm':('#062a66','#0a3d91','#4d8ef0')}
def rgb(c): return tuple(int(c[i:i+2],16)/255 for i in (1,3,5))
def mix(a,b,k):
    a,b=rgb(a),rgb(b); return '#'+''.join('%02x'%round(255*(x+(y-x)*k)) for x,y in zip(a,b))
def cl(x,a=0.,b=1.): return a if x<a else b if x>b else x
def ss(t,a,b):
    k=cl((t-a)/(b-a)); return k*k*(3-2*k)
def out(t,a,d=.5): k=cl((t-a)/d); return 1-(1-k)**3
def pop(t,a,d=.45):
    k=cl((t-a)/d)
    if k<=0: return 0
    c=1.70158; return 1+(c+1)*(k-1)**3+c*(k-1)**2
def lerp(a,b,k): return a+(b-a)*k
class G:
    """thin helper around a cairo context"""
    def __init__(s,surf): s.s=surf; s.c=cairo.Context(surf); s.c.set_line_cap(1); s.c.set_line_join(1)
    def col(s,c,a=1): s.c.set_source_rgba(*rgb(c),a)
    def rect(s,x,y,w,h,c,a=1,r=0):
        s.rpath(x,y,w,h,r); s.col(c,a); s.c.fill()
    def rpath(s,x,y,w,h,r=0):
        c=s.c; c.new_path()
        if r<=0: c.rectangle(x,y,w,h); return
        r=min(r,w/2,h/2); p=math.pi
        c.arc(x+w-r,y+r,r,-p/2,0); c.arc(x+w-r,y+h-r,r,0,p/2); c.arc(x+r,y+h-r,r,p/2,p); c.arc(x+r,y+r,r,p,1.5*p); c.close_path()
    def circ(s,x,y,r,c,a=1):
        if r<=0: return
        s.c.new_path(); s.c.arc(x,y,r,0,2*math.pi); s.col(c,a); s.c.fill()
    def ell(s,x,y,rx,ry,c,a=1):
        if rx<=0 or ry<=0: return
        s.c.save(); s.c.translate(x,y); s.c.scale(rx,ry); s.c.new_path(); s.c.arc(0,0,1,0,2*math.pi); s.c.restore(); s.col(c,a); s.c.fill()
    def poly(s,p,c,a=1,close=True):
        s.c.new_path(); [s.c.line_to(*q) for q in p]; s.c.close_path(); s.col(c,a); s.c.fill()
    def line(s,p,w,c,a=1):
        s.c.new_path(); [s.c.line_to(*q) for q in p]; s.col(c,a); s.c.set_line_width(w); s.c.stroke()
    def grad(s,x,y,w,h,stops,horiz=False):
        g=cairo.LinearGradient(x,y,x+w if horiz else x,y if horiz else y+h)
        for i,q in enumerate(stops):
            o,c,a=(i/(len(stops)-1),q,1) if isinstance(q,str) else q
            g.add_color_stop_rgba(o,*rgb(c),a)
        s.c.new_path(); s.c.rectangle(x,y,w,h); s.c.set_source(g); s.c.fill()
    def glow(s,x,y,r,c,a):
        g=cairo.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,*rgb(c),a); g.add_color_stop_rgba(1,*rgb(c),0)
        s.c.new_path(); s.c.arc(x,y,r,0,7); s.c.set_source(g); s.c.fill()
    def text(s,t,x,y,size,c,a=1,anchor=0,font='Poppins'):
        s.c.select_font_face(font,0,1); s.c.set_font_size(size)
        e=s.c.text_extents(t); s.c.move_to(x-e[4]*anchor,y); s.col(c,a); s.c.show_text(t); return e[4]
    def img(s,im,x,y,a=1): s.c.set_source_surface(im,x,y); s.c.paint_with_alpha(a)
    def at(s,x,y,sc=1,rot=0,sy=None):
        s.c.save(); s.c.translate(x,y); s.c.rotate(rot); s.c.scale(sc,sy if sy is not None else abs(sc))
    def end(s): s.c.restore()
def layer(w,h,fn):
    im=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(w),int(h)); fn(G(im)); return im
@functools.lru_cache(None)
def logo(w):
    im=Image.open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../history/assets/logo.png')).convert('RGBA'); im=im.resize((w,round(w*450/685)),Image.LANCZOS)
    a=np.asarray(im).astype(np.uint16); al=a[...,3:4]; rgbp=(a[...,:3]*al//255)
    b=np.dstack([rgbp[...,2],rgbp[...,1],rgbp[...,0],al[...,0]]).astype(np.uint8).copy()
    return cairo.ImageSurface.create_for_data(bytearray(b.tobytes()),cairo.FORMAT_ARGB32,w,im.size[1],w*4)
@functools.lru_cache(None)
def clouds(w,h,color,seed,n,rmin,rmax,hi=None):
    """cloud deck hanging from the top, bumpy underside"""
    def f(g):
        r=random.Random(seed); g.rect(0,0,w,h*.45,color)
        for i in range(n):
            x=r.uniform(-60,w+60); R=r.uniform(rmin,rmax); y=h*.45+r.uniform(-.15,.42)*h-R*.35
            g.circ(x,y,R,mix(color,hi or color,r.random()*.55))
    return layer(w,h*.9+rmax*1.7,f)
@functools.lru_cache(None)
def sky(*st): return layer(W,H,lambda g:g.grad(0,0,W,H,st))
def rain(g,t,n=260,slant=.18,c='#cfe0ff',a=.4,seed=1,v=1500,y0=150,y1=1080,x0=0,x1=W,L=46):
    r=random.Random(seed); h=y1-y0+80; g.c.new_path()
    for i in range(n):
        x=r.uniform(x0-200,x1+200); p=r.random()*h; vv=v*r.uniform(.8,1.2); y=(p+vv*t)%h+y0-60
        xx=x-slant*(y-y0); g.c.move_to(xx,y); g.c.line_to(xx-slant*L,y+L)
    g.col(c,a); g.c.set_line_width(2.6); g.c.stroke()
def bolt(g,x0,y0,x1,y1,seed,a=1,w=9,br=True):
    r=random.Random(seed); P=[(x0,y0),(x1,y1)]; d=abs(y1-y0)*.16
    for _ in range(6):
        Q=[P[0]]
        for p,q in zip(P,P[1:]): Q+=[((p[0]+q[0])/2+r.uniform(-d,d),(p[1]+q[1])/2+r.uniform(-d,d)*.25),q]
        P=Q; d*=.52
    if br:
        for k in (18,30,42): bolt(g,*P[k],P[k][0]+r.choice((-1,1))*r.uniform(90,220),P[k][1]+r.uniform(120,230),seed+k,a*.8,w*.45,False)
    for ww,cc,aa in ((w*5,'#7fb0ff',.16),(w*2.4,'#b9d3ff',.35),(w,'#ffffff',1)): g.line(P,ww,cc,aa*a)
def flash(g,t,t0,mx=.4):
    k=t-t0
    if 0<=k<.7: g.rect(0,150,W,H-150,'#dfeaff',mx*math.exp(-k*6))
def bolta(t,t0,d=.55):
    k=t-t0; return 0 if k<0 or k>d else 1-(k/d)**2
def water(g,level,t,x0=0,x1=W,bot=H,amp=7,sp=2.2,c1='#a98a5c',c2='#5d4a30',a=.93,flow=0,line=True):
    xs=np.arange(x0,x1+12,12); ph=t*sp
    ys=level+amp*np.sin(xs*.012-ph)+amp*.55*np.sin(xs*.027-ph*1.7+1)
    c=g.c; c.new_path(); c.move_to(x0,bot); [c.line_to(x,y) for x,y in zip(xs.tolist(),ys.tolist())]; c.line_to(x1,bot); c.close_path()
    gr=cairo.LinearGradient(0,level,0,max(bot,level+1)); gr.add_color_stop_rgba(0,*rgb(c1),a); gr.add_color_stop_rgba(1,*rgb(c2),a); c.set_source(gr); c.fill()
    if line: g.line(list(zip(xs.tolist(),(ys+2).tolist())),5,'#d9c49c',.9)
    if flow:
        r=random.Random(5)
        for i in range(int(flow)):
            y=level+r.uniform(.12,.95)*(bot-level); L=r.uniform(60,190); x=(r.uniform(0,x1-x0)+t*r.uniform(500,800))%(x1-x0+300)+x0-200
            g.line([(x,y),(x+L,y)],4,'#d9c49c',.32)
def tree(g,x,y,s,lean=0,c='#1d5b3a',trunk='#4a3626'):
    g.c.save(); g.c.translate(x,y); g.c.scale(s,s)
    top=lambda k:(lean*k*k,-170*k)
    g.line([top(i/6) for i in range(5)],20,trunk)
    for dx,dy,r in ((-44,-10,52),(44,-6,50),(0,-52,60),(-26,-90,44),(30,-86,42)):
        k=(170-dy-0)/170*.8; g.circ(lean*k*k*1.05+dx,-150+dy+abs(lean)*.12,r,mix(c,'#ffffff',.05 if dx>0 else 0))
    g.c.restore()
def pine(g,x,y,s,c='#17382f',lean=0):
    for i in range(4):
        w=70-i*14; yy=y-(30+i*42)*s; l=lean*(i+1)*.3*s
        g.poly([(x-w*s+l*.6,yy),(x+w*s+l*.6,yy),(x+l*1.4,yy-86*s)],c)
def person(g,x,y,h,ph=None,shirt='#1974ff',pants='#22335c',skin='#c98d62',hair='#2a1c14',face=1,arms=None,hat=None,rot=0,long=False):
    u=h/8; g.c.save(); g.c.translate(x,y); g.c.rotate(rot); g.c.scale(face,1)
    bob=0 if ph is None else -abs(math.sin(ph))*.18*u
    hip=(0,-3.7*u+bob); sh=(.12*u,-5.9*u+bob)
    def leg(a,k,c):
        kn=(hip[0]+math.sin(a)*1.85*u,hip[1]+math.cos(a)*1.85*u); f=(kn[0]+math.sin(a-k)*1.8*u,kn[1]+math.cos(a-k)*1.8*u)
        g.line([hip,kn,f],.82*u,c); g.line([f,(f[0]+.5*u,f[1]+.02*u)],.5*u,'#1b1b22')
    def arm(a,k,c,sk):
        e=(sh[0]+math.sin(a)*1.35*u,sh[1]+math.cos(a)*1.35*u); f=(e[0]+math.sin(a+k)*1.25*u,e[1]+math.cos(a+k)*1.25*u)
        g.line([e,f],.46*u,sk); g.line([sh,e],.6*u,c); g.circ(*f,.3*u,sk)
    dk=mix(shirt,'#000000',.22); dp=mix(pants,'#000000',.25)
    if ph is None: A1=A2=(.08,.12); L1,L2=(.1,0),(-.1,0)
    else:
        q=math.sin(ph); A1=(-q*.7,.5); A2=(q*.7,.5); L1=(q*.55,.15+.6*max(0,-math.cos(ph))); L2=(-q*.55,.15+.6*max(0,math.cos(ph)))
    if arms: A1,A2=arms
    arm(*A2,dk,mix(skin,'#000000',.15)); leg(*L2,dp); leg(*L1,pants)
    g.line([(sh[0],sh[1]+.35*u),(hip[0],hip[1]-.2*u)],1.75*u,shirt)
    hd=(.25*u,-7.05*u+bob)
    if long: g.line([(hd[0]-.35*u,hd[1]),(hd[0]-.55*u,hd[1]+1.1*u)],.95*u,hair)
    g.line([(sh[0]+.05*u,sh[1]),(hd[0],hd[1])],.5*u,skin); g.circ(*hd,.86*u,skin)
    g.c.new_path(); g.c.arc(hd[0]-.05*u,hd[1]-.08*u,.92*u,math.pi*.86,math.pi*1.93); g.c.close_path(); g.col(hat or hair); g.c.fill()
    g.circ(hd[0]+.45*u,hd[1]+.08*u,.1*u,'#1b1b22'); arm(*A1,shirt,skin); g.c.restore()
def wheel(g,x,y,r,rot):
    g.circ(x,y,r,'#15171d'); g.circ(x,y,r*.6,'#aeb6c4'); g.circ(x,y,r*.18,'#4c5364')
    for i in range(5):
        a=rot+i*2*math.pi/5; g.line([(x,y),(x+math.cos(a)*r*.52,y+math.sin(a)*r*.52)],r*.13,'#4c5364')
def car(g,x,y,L,color='#1974ff',rot=0,face=1,tilt=0,suv=False,lights=False,brake=False,driver=True,duck=False,win='#bcd6f2',panic=None):
    """x,y = ground under the middle of the car"""
    g.c.save(); g.c.translate(x,y); g.c.rotate(tilt); g.c.scale(face,1); g.c.translate(-L/2,0); c=g.c
    P=lambda a,b:(a*L,b*L)
    top=-.385 if suv else -.325; belt=-.235 if suv else -.2
    cab=[(.05,belt+.01),(.09,top),(.62,top),(.77,belt+.01)] if suv else [(.17,belt+.01),(.31,top),(.62,top),(.79,belt+.01)]
    g.c.set_line_width(.03*L); c.new_path(); [c.line_to(*P(*p)) for p in cab]; c.close_path(); g.col(color); c.fill_preserve(); c.stroke()
    i=.022
    wins=[[(.1,belt),(.125,top+i),(.345,top+i),(.345,belt)],[(.375,belt),(.375,top+i),(.6,top+i),(.725,belt)]] if suv else [[(.225,belt),(.325,top+i),(.455,top+i),(.455,belt)],[(.485,belt),(.485,top+i),(.605,top+i),(.735,belt)]]
    for w in wins: g.poly([P(*p) for p in w],win)
    if driver:
        c.save(); c.new_path(); [c.line_to(*P(*p)) for p in wins[1]]; c.close_path(); c.clip()
        hx,hy=(.55,belt-.055) if not duck else (.6,belt-.022)
        g.line([P(hx-.01,belt+.05),P(hx,hy)],.075*L,'#22335c'); g.circ(*P(hx,hy),.034*L,'#c98d62')
        c.new_path(); c.arc(hx*L-.002*L,hy*L-.004*L,.036*L,math.pi*.86,math.pi*1.93); c.close_path(); g.col('#2a1c14'); c.fill()
        if panic is not None:
            for s_,ph in ((-1,0),(1,1.7)):
                a_=math.sin(panic*13+ph); e=(hx+s_*.034,belt-.012-.012*a_); f=(hx+s_*(.046+.01*a_),belt-.075-.018*a_)
                g.line([P(hx+s_*.02,belt+.03),P(*e)],.026*L,'#1c2b4d'); g.line([P(*e),P(*f)],.018*L,'#c98d62'); g.circ(*P(*f),.0135*L,'#c98d62')
            c.new_path(); c.arc(hx*L+.017*L,hy*L+.017*L,.0085*L,0,7); g.col('#3a1712'); c.fill()
        if duck:
            c.new_path(); c.arc(hx*L-.006*L,hy*L+.004*L,.044*L,math.pi*.95,math.pi*1.8); g.col('#1c4fa8'); c.set_line_width(.024*L); c.stroke(); g.circ(hx*L+.03*L,hy*L-.022*L,.014*L,'#c98d62')
        c.restore()
    g.rect(0,belt*L,L,(-.065-belt)*L,color,1,.045*L)
    g.rect(.01*L,-.115*L,.98*L,.05*L,mix(color,'#000000',.28),1,.02*L)
    g.line([P(.47 if not suv else .36,belt+.015),P(.47 if not suv else .36,-.12)],.005*L,mix(color,'#000000',.35))
    g.line([P(.41 if not suv else .3,belt+.04),P(.445 if not suv else .335,belt+.04)],.011*L,mix(color,'#ffffff',.55))
    g.rect(.945*L,(belt+.025)*L,.05*L,.035*L,'#fff3c4',1,.012*L); g.rect(.004*L,(belt+.025)*L,.03*L,.04*L,'#ff3b30' if brake else '#a5222a',1,.01*L)
    if brake: g.glow(0,(belt+.045)*L,.16*L,'#ff3b30',.75)
    for wx in (.2,.8): g.circ(wx*L,-.078*L,.094*L,mix(color,'#000000',.6)); wheel(g,wx*L,-.076*L,.076*L,rot)
    if lights:
        gr=cairo.LinearGradient(.99*L,0,2.0*L,0); gr.add_color_stop_rgba(0,1,.95,.72,.62); gr.add_color_stop_rgba(1,1,.95,.72,0)
        c.new_path(); [c.line_to(*P(*p)) for p in ((.99,belt+.03),(2.0,-.36),(2.0,.03),(.99,belt+.06))]; c.close_path(); c.set_source(gr); c.fill()
    c.restore()
def brick(g,x,y,w,h,c='#a8543e'):
    g.rect(x,y,w,h,c); d=mix(c,'#000000',.16); j=0; yy=y
    while yy<y+h:
        g.rect(x,yy,w,2.5,d); xx=x+(30 if j%2 else 60)
        while xx<x+w: g.rect(xx,yy,2.5,min(24,y+h-yy),d); xx+=60
        yy+=24; j+=1
def building(g,x,y,w,h,lit=True,flag=False):
    """sturdy brick building, x,y bottom left"""
    brick(g,x,y-h,w,h); g.rect(x-14,y-h-26,w+28,30,'#e9edf4',1,4); n=max(2,int(w//130)); dw=w/n
    for r in range(2):
        for i in range(n):
            if r==1 and i==n//2: continue
            g.rect(x+i*dw+dw*.24,y-h+36+r*h*.45,dw*.52,h*.24,'#ffe5a0' if lit else '#33466f',1,4)
    dx=x+(n//2)*dw+dw*.16; g.rect(dx,y-h*.4,dw*.68,h*.4,'#22335c',1,6); g.circ(dx+dw*.54,y-h*.2,5,AMBER)
def house(g,x,y,w,h,wall='#eef2f8',roof='#33466f',lit=True):
    g.rect(x,y-h,w,h,wall); g.poly([(x-w*.09,y-h),(x+w/2,y-h-w*.38),(x+w*1.09,y-h)],roof)
    for k in (.12,.64): g.rect(x+w*k,y-h*.72,w*.24,h*.34,'#ffdf8f' if lit else '#33466f',1,4); g.rect(x+w*k+w*.115,y-h*.72,w*.012,h*.34,wall)
    g.rect(x+w*.42,y-h*.55,w*.16,h*.55,BLUE,1,4)
def badge(g,x,y,r,ok,k=1):
    if k<=0: return
    g.c.save(); g.c.translate(x,y); g.c.scale(k,k); g.circ(0,0,r*1.13,WHITE); g.circ(0,0,r,GOOD if ok else BAD)
    if ok: g.line([(-r*.45,r*.02),(-r*.12,r*.36),(r*.48,-r*.34)],r*.24,WHITE)
    else: g.line([(-r*.38,-r*.38),(r*.38,r*.38)],r*.24,WHITE); g.line([(r*.38,-r*.38),(-r*.38,r*.38)],r*.24,WHITE)
    g.c.restore()
def tornado(g,x,top,bot,t,wt,wb,c='#4b5468',seed=3,deb=1.):
    # counter-clockwise seen from above: near side moves left to right
    N=44; prof=[]
    for i in range(N+1):
        v=i/N; w=wb+(wt-wb)*(1-v)**1.9; cx=x+math.sin(t*1.1+v*2.6)*.09*(bot-top)*v+v*v*-60
        prof.append((cx,top+(bot-top)*v,w))
    pts=[(cx-w/2,y) for cx,y,w in prof]+[(cx+w/2,y) for cx,y,w in prof[::-1]]
    c0=g.c; c0.new_path(); [c0.line_to(*p) for p in pts]; c0.close_path()
    gr=cairo.LinearGradient(x-wt*.35,0,x+wt*.35,0)
    for o,q in ((0,mix(c,'#000000',.45)),(.42,mix(c,'#ffffff',.18)),(1,mix(c,'#000000',.5))): gr.add_color_stop_rgb(o,*rgb(q))
    c0.set_source(gr); c0.fill()
    r=random.Random(seed)
    for i in range(120):
        v=r.random()**.8; th=(r.random()*2*math.pi+t*(3.2+4.5*v)*1.0)%(2*math.pi); j=min(N-1,int(v*N)); cx,y,w=prof[j]
        cs=math.cos(th)
        if cs<-.1: continue
        P=[(cx+w/2*math.sin(th-d*.13),y+w*.07*math.cos(th-d*.13)+d*w*.004) for d in range(8) if math.cos(th-d*.13)>-.15]
        if len(P)>1: g.line(P,2.5+w*.013,'#c5cede' if i%3 else '#20283a',.16+.3*max(cs,0))
    cx,y,w=prof[-1]
    if deb>0:
        for i in range(34):
            a=r.random()*2*math.pi+t*r.uniform(1.8,3.2); R=r.uniform(.6,2.3)*wb+40*deb; yy=bot-r.uniform(-6,70)*deb*(1.4-R/(3*wb+60)*.6)
            g.circ(cx+R*math.sin(a),yy+math.cos(a)*14,r.uniform(20,46)*deb,mix('#6b6156','#8d8274',r.random()),.55)
        for i in range(26):
            a=r.random()*2*math.pi+t*r.uniform(2.4,4.2); R=(r.uniform(.9,3.2)*wb+50)*deb; yy=bot-r.uniform(20,280)*deb; s=r.uniform(5,13)*deb
            g.c.save(); g.c.translate(cx+R*math.sin(a),yy+math.cos(a)*20); g.c.rotate(t*r.uniform(3,8)); g.rect(-s,-s*.35,2*s,s*.7,'#2b241d',.85); g.c.restore()
class Hdr:
    def __init__(s,kind): s.k=kind; s.a,s.b,s.l=HAZ[kind]
    def draw(s,g,h,title,t,size=None,show=1,lg=True):
        g.grad(0,0,W,h,[s.a,s.b],True); g.rect(0,h-9,W,9,s.l)
        if h<400:
            sz=size or 74
            k=out(t,.12,.5); g.c.save(); g.c.new_path(); g.c.rectangle(0,0,1560,h-9); g.c.clip()
            g.c.select_font_face('Poppins',0,1); g.c.set_font_size(sz); e=g.c.text_extents(title)[4]
            if e>1500: sz*=1500/e
            g.text(title,52-(1-k)*220,(h-9)/2+sz*.355,sz,WHITE,k*show); g.c.restore()
            lw=int(186+(h-150)*.75)//2*2; im=logo(lw); g.img(im,W-lw-34,(h-9-im.get_height())/2)
def wipe(g,kind,t,dur):
    a,b,l=HAZ[kind]; d=.3
    if t>dur-d: k=ss(t,dur-d,dur); x0,x1=-160,-160+(W+400)*k
    elif t<d: k=ss(t,0,d); x0,x1=-160+(W+400)*k,W+300
    else: return
    y0,y1=150,H; s=110
    g.poly([(x0+s,y0),(x1+s,y0),(x1,y1),(x0,y1)],a); g.poly([(x1+s,y0),(x1+s+46,y0),(x1+46,y1),(x1,y1)],l) if t>d else g.poly([(x0+s-46,y0),(x0+s,y0),(x0,y1),(x0-46,y1)],l)
def endcard(g,kind,t,t0,lines):
    a,b,l=HAZ[kind]; k=ss(t,t0,t0+.6)
    if k<=0: return
    h=lerp(150,H,k); g.grad(0,0,W,h,[a,b],True)
    if h<H-4: g.rect(0,h-9,W,9,l)
    if k>.55:
        q=pop(t,t0+.4,.5); im=logo(620); g.c.save(); g.c.translate(W/2,350); g.c.scale(max(q,.01),max(q,.01)); g.img(im,-310,-im.get_height()/2); g.c.restore()
        for i,s in enumerate(lines):
            kk=out(t,t0+.65+i*.15,.5); g.text(s,W/2,750+i*140+(1-kk)*50,122,WHITE,kk,.5)
        kk=out(t,t0+1,.6); g.rect(W/2-170*kk,865 if len(lines)==1 else 960,340*kk,12,l,1,6)
