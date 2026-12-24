"""Camera, storm renderer and CWG-style drawing helpers. Created by Ricky Matthews for the Carolina Weather Group"""
import ctypes as C,math,numpy as np,cairocffi as cairo,functools
from pathlib import Path
B=Path(__file__).parent/'build';W,H,TOP,FPS=1920,1080,150,30;TAU=math.tau
f=C.c_float
NAMES='T rot grow lean org anvil wall rain xray haze'.split()
class P(C.Structure):_fields_=[('eye',f*3),('r',f*3),('u',f*3),('f',f*3),('lens',f*2)]+[(n,f) for n in NAMES]
lib=C.CDLL(str(B/'storm.so'));lib.init();vp_=C.c_void_p
NAVY,BLUE,GOLD,RED,GREEN,TAN='#0b2550','#0a3d91','#ffc928','#c4121f','#1ed10a','#e0a35c'
cl=lambda x,a=0.,b=1.:a if x<a else b if x>b else x
mix=lambda a,b,k:a+(b-a)*k
def sm(u):u=cl(u);return u*u*(3-2*u)
ramp=lambda t,a,b:sm((t-a)/(b-a))
hold=lambda t,a,b,d=.5:min(ramp(t,a,a+d),1-ramp(t,b-d,b))
def kf(t,k):
    if t<=k[0][0]:return k[0][1]
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<b:
            u=sm((t-a)/(b-a));return [mix(i,j,u) for i,j in zip(x,y)] if isinstance(x,(list,tuple)) else mix(x,y,u)
    return k[-1][1]
rgb=lambda c:tuple(int(c[i:i+2],16)/255 for i in(1,3,5)) if isinstance(c,str) else c
def rnd(n):s=math.sin(n*127.1+311.7)*43758.5453;return s-math.floor(s)
class Cam:
    """yaw, elevation (degrees), distance, target; viewport vp=(x,y,w,h) on the frame"""
    def __init__(s,yaw,el,dist,tx=0,ty=0,tz=0,vp=(0,TOP,W,H-TOP),fov=18):
        a,e=math.radians(yaw),math.radians(min(el,89.7));s.f=np.array([-math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),-math.sin(e)]);s.r=np.array([math.cos(a),math.sin(a),0.]);s.u=np.cross(s.r,s.f)
        s.eye=np.array([tx,ty,tz])-s.f*dist;s.L=math.tan(math.radians(fov));s.vp=vp;s.lens=(s.L*vp[2]/vp[3],s.L)
    def pt(s,x,y,z):
        v=np.array([x,y,z])-s.eye;d=v@s.f;x0,y0,w,h=s.vp
        return x0+w/2+(v@s.r)/d/s.L*h/2,y0+h/2-(v@s.u)/d/s.L*h/2,d,math.sqrt(v@v)
def storm(buf,cam,q=.5,**k):
    p=P();p.lens[:]=cam.lens
    for n,v in(('eye',cam.eye),('r',cam.r),('u',cam.u),('f',cam.f)):getattr(p,n)[:]=[float(x) for x in v]
    for n in NAMES:setattr(p,n,k.get(n,0))
    x,y,w,h=cam.vp;lib.render(C.byref(p),vp_(buf.ctypes.data+y*W*4+x*4),w,h,W*4,int(w*q),int(h*q))
def see(pts):
    """0..1: how clearly each 3D point shows through the cloud"""
    q=np.ascontiguousarray(pts,np.float32).reshape(-1,3);o=np.zeros(len(q),np.float32);lib.see(q.ctypes.data_as(vp_),len(q),o.ctypes.data_as(vp_));return o
def proj(cam,pts):
    v=np.asarray(pts,float).reshape(-1,3)-cam.eye;d=np.maximum(v@cam.f,.05);x0,y0,w,h=cam.vp
    return x0+w/2+(v@cam.r)/d/cam.L*h/2,y0+h/2-(v@cam.u)/d/cam.L*h/2,d,h/2/cam.L/d
# ---- drawing
def font(c,w,s):c.select_font_face(f'CWGBarlow{w}');c.set_font_size(s)
def tw_(c,s):return c.text_extents(s)[4]
def rr(c,x,y,w,h,r):
    r=min(r,w/2,h/2);q=math.pi/2;c.new_path();c.arc(x+w-r,y+r,r,-q,0);c.arc(x+w-r,y+h-r,r,0,q);c.arc(x+r,y+h-r,r,q,2*q);c.arc(x+r,y+r,r,2*q,3*q);c.close_path()
def shade(c,x,y,w,h,r,a):
    for i in range(6):rr(c,x-i*2,y-i*2+5,w+i*4,h+i*4,r+i*2);c.set_source_rgba(.02,.07,.2,.07*a);c.fill()
def text(c,s,x,y,size,col,a=1,al=.5,w=800):
    font(c,w,size);c.move_to(x-tw_(c,s)*al,y+size*.355);c.set_source_rgba(*rgb(col),a);c.show_text(s)
def pill(c,s,x,y,size=46,bg=BLUE,fg='#ffffff',a=1,al=.5):
    if a<=.01:return
    font(c,800,size);w=tw_(c,s)+size*.9;h=size*1.36;x0=x-w*al;shade(c,x0,y-h/2,w,h,9,a);rr(c,x0,y-h/2,w,h,9);c.set_source_rgba(*rgb(bg),a);c.fill();text(c,s,x0+size*.45,y,size,fg,a,0)
def tag(c,s,x,y,ax,ay,a=1,**k):
    if a<=.01:return
    c.set_line_cap(1)
    for w,col,q in((9,(.02,.07,.2),.5),(4.5,(1,1,1),1)):c.new_path();c.move_to(x,y);c.line_to(ax,ay);c.set_line_width(w);c.set_source_rgba(*col,a*q);c.stroke()
    c.new_path();c.arc(ax,ay,9,0,TAU);c.set_source_rgba(1,1,1,a);c.fill();pill(c,s,x,y,a=a,**k)
def ribbon(c,cam,pts,wd,col,a,lo=.12,edge=.42):
    """tapered arrow along 3D points; wd in world units; dimmed where cloud is in front (never below lo)"""
    if a<=.01 or len(pts)<3:return
    X,Y,D_,K=proj(cam,pts);S=np.maximum(see(pts),lo);n=len(X)-1;col=rgb(col)
    dx=np.gradient(X);dy=np.gradient(Y);l=np.maximum(np.hypot(dx,dy),1e-3);u=np.arange(n+1)/n;hw=wd*K*.5*(.18+.82*u);ux=-dy/l*hw;uy=dx/l*hw
    an=math.atan2(Y[n]-Y[n-1],X[n]-X[n-1]);h=wd*K[n];L=math.hypot(X[n]-X[0],Y[n]-Y[0]);fs=.35+.65*cl(math.hypot(X[n]-X[n-1],Y[n]-Y[n-1])/max(1e-3,wd*K[n]*.35))
    head=[(X[n]+math.cos(an+s)*h*m,Y[n]+math.sin(an+s)*h*m) for s,m in((1.75,1.15),(0,2.*fs),(-1.75,1.15))]
    paint_(c,X,Y,ux,uy,hw,head,S,a,col,edge)
def paint_(c,X,Y,ux,uy,hw,head,S,a,col,edge,tail=1.7):
    """body + head as one shape: abutting pieces are added in a group, so no seams show"""
    n=len(X)-1;x0=min(X.min(),*(p[0] for p in head))-40;x1=max(X.max(),*(p[0] for p in head))+40;y0=min(Y.min(),*(p[1] for p in head))-40;y1=max(Y.max(),*(p[1] for p in head))+40
    x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    if x1<=x0 or y1<=y0:return
    for q,ex,al in(((.02,.07,.2),3,edge),(col,0,1)):
        g=1+ex/np.maximum(3,hw);c.save();c.rectangle(x0,y0,x1-x0,y1-y0);c.clip();c.push_group();c.set_operator(cairo.OPERATOR_ADD)
        for i in range(n):
            j=i+1;c.new_path();c.move_to(X[i]+ux[i]*g[i],Y[i]+uy[i]*g[i]);c.line_to(X[j]+ux[j]*g[j],Y[j]+uy[j]*g[j]);c.line_to(X[j]-ux[j]*g[j],Y[j]-uy[j]*g[j]);c.line_to(X[i]-ux[i]*g[i],Y[i]-uy[i]*g[i]);c.close_path()
            c.set_source_rgba(*q,min(1,(i+.5)/n*tail)*S[j]);c.fill()
        c.set_operator(cairo.OPERATOR_OVER);c.new_path();[c.line_to(*p) for p in head];c.close_path();c.set_source_rgba(*q,S[n])
        if ex:c.set_line_width(ex*2);c.set_line_join(1);c.stroke_preserve()
        c.fill();c.pop_group_to_source();c.paint_with_alpha(a*al);c.restore()
def band(c,cam,pts,wv,wd,col,a,lo=.12,edge=.55):
    """arrow lying on a surface: wv is the 3D direction across its width, so it foreshortens properly"""
    if a<=.01:return
    pts=np.asarray(pts,float);wv=np.broadcast_to(np.asarray(wv,float),pts.shape);n=len(pts)-1;m=n-4;u=np.minimum(1,np.arange(n+1)/m);hw=wd*.5*(.25+.75*u)
    A=proj(cam,pts+wv*hw[:,None]);Q=proj(cam,pts-wv*hw[:,None]);X,Y=(A[0]+Q[0])/2,(A[1]+Q[1])/2;ux,uy=(A[0]-Q[0])/2,(A[1]-Q[1])/2;S=np.maximum(see(pts),lo)
    h=[pts[m]+wv[m]*wd*1.15]+[pts[m+i]+wv[m+i]*wd*1.15*(1-i/4) for i in(1,2,3)]+[pts[n]]+[pts[m+i]-wv[m+i]*wd*1.15*(1-i/4) for i in(3,2,1)]+[pts[m]-wv[m]*wd*1.15];hx,hy,_,_=proj(cam,h);S2=S[:m+1].copy();S2[m]=S[m:].mean()
    paint_(c,X[:m+1],Y[:m+1],ux[:m+1],uy[:m+1],np.full(m+1,8.),list(zip(hx,hy)),S2,a,rgb(col),edge)
def flow(c,cam,path,n,t,speed,ln,wd,col,a,seed=0,**k):
    """n arrows running along path(u,i), u in 0..1"""
    for i in range(n):
        h=((t*speed+i/n+rnd(i+seed)*.6/n)%1)*(1+ln);p=[path(u,i) for u in(h-ln*(1-q/16) for q in range(17)) if 0<=u<=1]
        ribbon(c,cam,p,wd,col,a*ramp(h,0,.14)*(1-ramp(h,1,1+ln)),**k)
@functools.lru_cache(None)
def logo():
    from PIL import Image
    im=Image.open(B/'logo.png').convert('RGBA');h=132;im=im.resize((round(h*im.width/im.height),h),Image.LANCZOS);a=np.asarray(im).astype(np.uint16);A=a[...,3:];p=a[...,:3]*A//255
    return cairo.ImageSurface.create_for_data(bytearray(np.dstack((p[...,2],p[...,1],p[...,0],A[...,0])).astype(np.uint8).tobytes()),cairo.FORMAT_ARGB32,im.width,h,im.width*4),im.width
def header(c,title):
    g=cairo.LinearGradient(0,0,W,0);g.add_color_stop_rgb(0,*rgb('#062a66'));g.add_color_stop_rgb(1,*rgb(BLUE));c.set_source(g);c.rectangle(0,0,W,142);c.fill();c.set_source_rgb(*rgb('#4a90f0'));c.rectangle(0,142,W,8);c.fill()
    text(c,title,36,74,84,'#ffffff',1,0);s,w=logo();c.set_source_surface(s,W-36-w,5);c.paint()
def caption(c,n,s,a,col=BLUE):
    if a<=.01:return
    c.save();c.translate((1-a)*-60,0);font(c,800,68);w=tw_(c,s);x,y,h=32,936,108;t=120 if n else 0;shade(c,x,y,w+t+70,h,16,a);rr(c,x,y,w+t+70,h,16);c.set_source_rgba(1,1,1,a);c.fill()
    if n:rr(c,x,y,t,h,16);c.rectangle(x+30,y,t-30,h);c.set_source_rgba(*rgb(col),a);c.fill();text(c,str(n),x+60,990,78,'#ffffff',a)
    text(c,s,x+t+30,990,68,NAVY,a,0);c.restore()
def credit(c,s):
    font(c,600,21);w=tw_(c,s);rr(c,W-w-40,1042,w+24,28,6);c.set_source_rgba(.02,.11,.29,.6);c.fill();text(c,s,W-28,1056,21,'#ffffff',1,1,600)
