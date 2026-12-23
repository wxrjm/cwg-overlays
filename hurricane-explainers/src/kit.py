"""Camera, storm renderer and CWG-style drawing helpers. Created by Ricky Matthews for the Carolina Weather Group"""
import ctypes as C,math,numpy as np,cairocffi as cairo,functools
from pathlib import Path
B=Path(__file__).parent/'build';W,H,TOP,FPS=1920,1080,150,30;TAU=math.tau
f=C.c_float
class P(C.Structure):
    _fields_=[('eye',f*3),('r',f*3),('u',f*3),('f',f*3),('lens',f*2)]+[(n,f) for n in 'T rot H org power shear shy dry low ycut heat warm slab yf moist gust'.split()]+[('nt',C.c_int),('tw',(f*4)*40)]
lib=C.CDLL(str(B/'storm.so'));lib.init(str(B/'sat.f32').encode())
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
        s.eye=np.array([tx,ty,tz])-s.f*dist;s.L=math.tan(math.radians(fov));s.vp=vp;s.lens=(s.L*vp[2]/vp[3],s.L);s.zb=None
    def pt(s,x,y,z):
        v=np.array([x,y,z])-s.eye;d=v@s.f;x0,y0,w,h=s.vp
        return x0+w/2+(v@s.r)/d/s.L*h/2,y0+h/2-(v@s.u)/d/s.L*h/2,d,math.sqrt(v@v)
    def vis(s,px,py,d):
        if s.zb is None:return 1
        x0,y0,w,h=s.vp;i,j=int((px-x0)/w*s.zb.shape[1]),int((py-y0)/h*s.zb.shape[0])
        return 1 if not(0<=i<s.zb.shape[1] and 0<=j<s.zb.shape[0]) or s.zb[j,i]>d-.03 else .38
DEF=dict(H=.36,org=1,power=1,shear=0,shy=0,dry=0,low=0,ycut=-9,heat=0,warm=0,slab=0,yf=-1.12,moist=0,gust=0)
def storm(buf,cam,T,rot,tw=(),q=.55,**k):
    p=P();p.T,p.rot=T,rot;p.lens[:]=cam.lens
    for n,v in(('eye',cam.eye),('r',cam.r),('u',cam.u),('f',cam.f)):getattr(p,n)[:]=[float(x) for x in v]
    for n,v in {**DEF,**k}.items():setattr(p,n,v)
    p.nt=len(tw)
    for i,t in enumerate(tw):p.tw[i][:]=t
    x,y,w,h=cam.vp;cw,ch=int(w*q),int(h*q);cam.zb=np.zeros((ch,cw),np.float32)
    lib.render(C.byref(p),buf.ctypes.data_as(C.c_void_p).value and C.c_void_p(buf.ctypes.data+y*W*4+x*4),w,h,W*4,cw,ch,cam.zb.ctypes.data_as(C.c_void_p))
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
def ribbon(c,cam,pts,wd,col,a):
    """tapered arrow along 3D points, dimmed where cloud is in front"""
    if a<=.01 or len(pts)<3:return
    q=[cam.pt(*p) for p in pts];n=len(q)-1;col=rgb(col);V=[];k0=cam.pt(0,0,.2)[2]
    for i in range(n+1):
        a0,b0=q[max(0,i-1)],q[min(n,i+1)];dx,dy=b0[0]-a0[0],b0[1]-a0[1];l=math.hypot(dx,dy) or 1;w=wd*k0/q[i][2]*.5*(.15+.85*i/n);V.append((q[i][0],q[i][1],-dy/l*w,dx/l*w,cam.vis(q[i][0],q[i][1],q[i][3])))
    e=q[n];b=q[n-1];an=math.atan2(e[1]-b[1],e[0]-b[0]);h=wd*k0/e[2]
    ve=V[n][4];head=[(e[0]+math.cos(an+s)*h*m,e[1]+math.sin(an+s)*h*m) for s,m in((1.75,1.15),(0,2.),(-1.75,1.15))]
    for col_,ex,al in(((.02,.07,.2),3,.42),(col,0,1)):
        for i in range(n):
            x0,y0,u0,v0,s0=V[i];x1,y1,u1,v1,s1=V[i+1];g=1+ex/max(3,math.hypot(u1,v1));c.new_path();c.move_to(x0+u0*g,y0+v0*g);c.line_to(x1+u1*g,y1+v1*g);c.line_to(x1-u1*g,y1-v1*g);c.line_to(x0-u0*g,y0-v0*g);c.close_path()
            c.set_source_rgba(*col_,a*al*min(1,(i+.5)/n*1.7)*s1);c.fill()
        c.new_path();[c.line_to(*p) for p in head];c.close_path();c.set_source_rgba(*col_,a*al*ve)
        if ex:c.set_line_width(ex*2);c.set_line_join(1);c.stroke()
        else:c.fill()
def flow(c,cam,path,n,t,speed,ln,wd,col,a,seed=0,jit=0):
    """n arrows running along path(u,i), u in 0..1"""
    for i in range(n):
        h=((t*speed+i/n+rnd(i+seed)*jit)%1)*(1+ln);p=[path(u,i) for u in(h-ln*(1-k/12) for k in range(13)) if 0<=u<=1]
        ribbon(c,cam,p,wd,col(i) if callable(col) else col,a*ramp(h,0,.14)*(1-ramp(h,1,1+ln)))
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
