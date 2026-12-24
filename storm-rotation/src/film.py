"""How wind shear makes a storm rotate. Created by Ricky Matthews for the Carolina Weather Group
   python film.py OUT.mp4           full film (two processes)
   python film.py still T,T out%d.jpg    single frames"""
import sys,os,subprocess
from multiprocessing import Pool
from kit import *
TITLE='HOW WIND SHEAR MAKES A STORM ROTATE';LOOP=54.;XF=.7;CR='Source: NOAA/NWS · Not to scale'
CAP=[(0,8,1,'Wind gets stronger and turns with height'),(8,17,2,'That wind shear rolls the air like a log'),(17,26,3,"A storm's updraft lifts the rolling air"),(26,36,4,'The roll tilts upright and the updraft spins'),(36,48,5,'Shear tilts the storm too, so it lasts longer')]
ICE,ORG='#d6efff','#ff9a1f';LOW,MID,HI='#ffc928','#ff9026','#ff4538'
SW0=.55                                           # storm spin, radians per second
integ=lambda t,a,b,v:v*(max(0,t-b)+(0 if t<=a else (b-a)*(lambda u:u*u*u-u**4/2)(cl((t-a)/(b-a)))))   # smooth start of a steady spin
def state(t):
    k=lambda *q:kf(t,q)
    return dict(T=t,rot=integ(t,26.5,31,SW0),grow=k((17.0,0),(18.6,.13),(25.5,.72),(33,.90),(38,1)) if t>17 else 0,lean=k((30,0),(41,1)),org=k((33,0),(40,1)),anvil=k((25,0),(29,.18),(43,1)),wall=k((37,0),(42,1)),rain=k((36.5,0),(40.5,1)),xray=k((18.2,0),(20.2,1),(34.8,1),(38,0)))
def camera(t):
    k=lambda *q:kf(t,q)
    if t>=36:y=k((36,(50,-2.5,14.8,.35,.05,3.0)),(41,(47,-5,16.6,1.75,.7,3.55)));return Cam(y[0]+(t-36)*.6*ramp(t,37,41),*y[1:])
    return Cam(*k((0,(17,5.5,8.6,.55,0,1.62)),(8,(23,6.5,8.6,.4,0,1.55)),(12.8,(54,10,8.8,0,-.7,1.22)),(17.2,(57,8,9.6,0,-.7,1.6)),(22.5,(54,1.5,13.8,.05,-.3,2.75)),(26,(54,2,13.0,.05,-.3,2.5)),(30.5,(50,3,11.6,.1,-.2,2.35)),(33.5,(50,2,12.2,.1,-.2,2.5)),(36,(50,-2.5,14.8,.35,.05,3.0))))
# ---- the roll of air: a tube along y that the updraft bends upright
Z0,R0,S0,RB=.98,.56,-1.15,1.15
def spine(s,L,lean):
    """s: distance along the tube, north positive. L: 0 flat .. 1 upright"""
    s=np.asarray(s,float);phi=L*math.pi/2;y=np.array(s);z=np.full_like(s,Z0)
    if L>.002:
        r=RB/max(math.sin(phi),.2) if phi<math.pi/2 else RB;arc=r*phi;m=(s>S0)&(s<=S0+arc);u=(s-S0)/r;y=np.where(m,S0+r*np.sin(u),y);z=np.where(m,Z0+r*(1-np.cos(u)),z)
        m=s>S0+arc;q=s-S0-arc;y=np.where(m,S0+r*math.sin(phi)+q*math.cos(phi),y);z=np.where(m,Z0+r*(1-math.cos(phi))+q*math.sin(phi),z)
    x=lean*.135*np.maximum(0,z-.9)**1.5
    return np.stack([x,y+x*.32,z],-1)
def frame3(s,L,lean):
    e=.02;T=spine(s+e,L,lean)-spine(s-e,L,lean);T/=np.linalg.norm(T,axis=-1,keepdims=True);x=np.broadcast_to([1.,0,0],T.shape);N=np.cross(x,T);N/=np.linalg.norm(N,axis=-1,keepdims=True);return spine(s,L,lean),N,np.cross(T,N)
def tubest(t):
    L=ramp(t,19.6,27.8);return dict(a=ramp(t,8.3,10.2)*(1-ramp(t,35.6,38.2)),L=L,end=kf(t,((17.6,6.5),(20.6,1.0),(28,3.6),(31,4.6))),lean=kf(t,((30,0),(41,1))),up=ramp(t,22,29))
OM=2.5;DR=.34
def tube(c,cam,t):
    q=tubest(t)
    if q['a']<=.01:return
    L,lean=q['L'],q['lean'];w0,w1=-7.2,6.8;n=230;m=11;segs=[]
    i=np.arange(n);r1=np.modf(np.sin(i*127.1+311.7)*43758.5453)[0]%1;r2=np.modf(np.sin(i*269.5+183.3)*24634.63)[0]%1;r3=np.modf(np.sin(i*71.9+17.3)*9631.1)[0]%1
    s=w0+((i+.5)/n*(w1-w0)+t*DR)%(w1-w0)
    v=np.arange(m)/(m-1);SS=s[:,None]-.10*(1-v)[None,:]*(1.2+r3[:,None]);span=1.5+1.1*r3
    hv=np.clip((SS-S0)/1.4,0,1);R=R0*(.93+.14*r2[:,None])*(1-.10*hv*L+.10*np.clip((SS-1.2)/3,0,1)*L)
    TH=(r1*TAU+OM*(1+.12*(r2-.5))*t)[:,None]-span[:,None]*(1-v)[None,:]+hv*integ(t,22,29,1.1)
    C0,Nn,Bb=frame3(SS,L,lean);Pp=C0+R[...,None]*(np.cos(TH)[...,None]*Nn+np.sin(TH)[...,None]*Bb)
    X,Y,D_,K=proj(cam,Pp);see_=np.maximum(see(Pp),.0).reshape(n,m);X=X.reshape(n,m);Y=Y.reshape(n,m);K=K.reshape(n,m);D_=D_.reshape(n,m)
    # which side of the tube faces the camera
    out=np.cos(TH)[...,None]*Nn+np.sin(TH)[...,None]*Bb;vw=cam.eye-Pp;vw/=np.linalg.norm(vw,axis=-1,keepdims=True);fc=(out*vw).sum(-1);lit=np.clip(.55+.45*(out@np.array([-.6,-.55,.58])),0,1)
    fade=q['a']*np.clip((q['end']-SS)/.7,0,1)*np.clip((SS-w0-.2)/1.2,0,1)
    # body of the tube
    ss_=np.linspace(w0+.3,min(w1,q['end']+.1),64);C1,N1,B1=frame3(ss_,L,lean);hv1=np.clip((ss_-S0)/1.4,0,1);R1=R0*(1-.10*hv1*L+.10*np.clip((ss_-1.2)/3,0,1)*L)*.97
    xc,yc,dc,kc=proj(cam,C1);dx=np.gradient(xc);dy=np.gradient(yc);l=np.maximum(np.hypot(dx,dy),1e-3);nx,ny=-dy/l,dx/l;sc=see(C1);fd=q['a']*np.clip((q['end']-ss_)/.7,0,1)*np.clip((ss_-w0-.3)/1.2,0,1)
    # silhouettes from the true circle at each step
    ang=np.arange(28)/28*TAU;ring=C1[:,None]+R1[:,None,None]*(np.cos(ang)[None,:,None]*N1[:,None]+np.sin(ang)[None,:,None]*B1[:,None]);rx,ry,_,_=proj(cam,ring);rx=rx.reshape(64,28);ry=ry.reshape(64,28);off=(rx-xc[:,None])*nx[:,None]+(ry-yc[:,None])*ny[:,None];hi,lo=off.max(1),off.min(1)
    c.push_group();c.set_operator(cairo.OPERATOR_ADD)
    for j in range(63):
        a=fd[j]*(.7+.3*sc[j]-.6*ramp(t,34.6,37.4)*(1-sc[j]));
        if a<=.01:continue
        for k in range(7):
            u0,u1=k/7,(k+1)/7;sh=math.sin((u0+u1)/2*math.pi);o0=lo[j]+(hi[j]-lo[j])*u0;o1=lo[j]+(hi[j]-lo[j])*u1;p0=lo[j+1]+(hi[j+1]-lo[j+1])*u0;p1=lo[j+1]+(hi[j+1]-lo[j+1])*u1
            c.new_path();c.move_to(xc[j]+nx[j]*o0,yc[j]+ny[j]*o0);c.line_to(xc[j]+nx[j]*o1,yc[j]+ny[j]*o1);c.line_to(xc[j+1]+nx[j+1]*p1,yc[j+1]+ny[j+1]*p1);c.line_to(xc[j+1]+nx[j+1]*p0,yc[j+1]+ny[j+1]*p0);c.close_path();c.set_source_rgba(*((.42,.70,1) if k>3 else (.62,.84,1)),a*(.50-.26*sh));c.fill()
    c.set_operator(cairo.OPERATOR_OVER);c.pop_group_to_source();c.paint()
    c.set_line_cap(0)
    for ps in(0,1):
        for i in range(n):
            if (fc[i].mean()>0)!=ps:continue
            big=i%6==0
            if big:continue
            for j in range(m-1):
                a=fade[i,j]*(.78+.22*see_[i,j]-.6*ramp(t,34.6,37.4)*(1-see_[i,j]))*(j+1)/m*((.95 if fc[i,j]>0 else .30))
                if a<.02:continue
                w=(.026+.028*r3[i])*K[i,j]*(.35+.65*j/m);c.new_path();c.move_to(X[i,j],Y[i,j]);c.line_to(X[i,j+1],Y[i,j+1]);c.set_line_width(w);g=.90+.10*lit[i,j];c.set_source_rgba(g,1,1,a);c.stroke()
    # a few bold arrows show which way it turns
    ns=13
    for i in range(ns):
        s1=w0+.6+((i+.5)/ns*(w1-w0)+t*DR)%(w1-w0);v=np.arange(15)/14;sp=2.2;hv=np.clip((s1-S0)/1.4,0,1);R=R0*1.10
        th=(i*2.4+OM*t+hv*integ(t,22,29,1.1));C2,N2,B2=frame3(np.full(15,s1)-.18*(1-v),L,lean);tt=th-sp*(1-v);Pq=C2+R*(np.cos(tt)[:,None]*N2+np.sin(tt)[:,None]*B2)
        o=np.cos(tt)[:,None]*N2+np.sin(tt)[:,None]*B2;vw=cam.eye-Pq;vw/=np.linalg.norm(vw,axis=1,keepdims=True);f0=float((o[-3:]*vw[-3:]).sum(1).mean());a=q['a']*cl((q['end']-.25-s1)/.6)*cl((s1-w0-.5)/1.2)*ramp(f0,-.25,.25)
        band(c,cam,Pq,np.cross(N2,B2),.17,'#ffffff',a,lo=mix(.95,.0,ramp(t,34.6,37.4)),edge=.7)
# ---- wind at three heights
LV=((.22,0.,.55,LOW,.15),(1.95,.80,1.1,MID,.17),(3.05,1.45,2.0,HI,.21))      # height, heading (0 north, 1.57 east), speed, colour, width
def winds(c,cam,t,a,which=(0,1,2),span=3.4):
    for l in which:
        z,hd,v,col,wd=LV[l];d=(math.sin(hd),math.cos(hd));k=a*ramp(t,.5+l*.8,1.2+l*.8);ln=.55+v*.75
        if k<=0:continue
        z=mix(z,(.22,1.72,2.9)[l],0);rows=((-1.7,0.),(0.,.5),(1.7,.22))
        for o,ph in rows:
            n=2;sp=2*span+ln
            for j in range(n):
                x=((t*v*.95+(j+ph)/n*sp)%sp)-span;p=[(d[0]*(x-ln/2+ln*i/10)+d[1]*o,d[1]*(x-ln/2+ln*i/10)-d[0]*o-.3,z) for i in range(11)]
                ribbon(c,cam,p,wd,col,k*cl((x+span)*1.3)*cl((span+ln*.4-x)*1.3))
def pole(c,cam,t,a):
    if a<=.01:return
    q=(-1.15,-.2);k=ramp(t,.3,1.2)
    if k<.01:return
    p=[cam.pt(*q,z) for z in(0,3.35*k)]
    c.set_line_cap(1)
    for w,col,al in((15,(.02,.07,.2),.55),(8,(1,1,1),1)):c.new_path();c.move_to(*p[0][:2]);c.line_to(*p[1][:2]);c.set_line_width(w);c.set_source_rgba(*col,a*al);c.stroke()
    for l,(z,hd,v,col,wd) in enumerate(LV):
        g=ramp(t,1+l*1.1,2+l*1.1);L=(1.35,2.3,3.9)[l]*g*(1+.025*math.sin(t*(3+l*1.5)));z=(.12,1.6,3.05)[l]
        if g>.02:ribbon(c,cam,[(q[0]+math.sin(hd)*L*i/12,q[1]+math.cos(hd)*L*i/12,z) for i in range(13)],(.24,.27,.32)[l],col,a*g,edge=.6)
        x,y=cam.pt(*q,z)[:2];c.new_path();c.arc(x,y,11,0,TAU);c.set_source_rgba(1,1,1,a*g);c.fill()
def streaks(c,cam,t,a):
    # thin lines of moving air at every height
    if a<=.01:return
    c.set_line_cap(1)
    for i in range(110):
        z=.1+rnd(i)*3.3;u=z/3.3;hd=1.45*min(1,u*1.05);v=.5+2.3*u;d=(math.sin(hd),math.cos(hd));o=(rnd(i+200)-.5)*8;x=((rnd(i+400)*11+t*v)%11)-5.5;ln=.35+.55*v*.5
        q=[(d[0]*s+d[1]*o,d[1]*s-d[0]*o+.6,z) for s in(x-ln,x)];X,Y,D,K=proj(cam,q)
        if D[1]<3:continue
        g=cairo.LinearGradient(X[0],Y[0],X[1],Y[1]);g.add_color_stop_rgba(0,1,1,1,0);g.add_color_stop_rgba(1,1,1,1,.62*a*cl((5.5-abs(x))*.9));c.set_source(g);c.set_line_width(max(1.5,.016*K[1]));c.new_path();c.move_to(X[0],Y[0]);c.line_to(X[1],Y[1]);c.stroke()
def lab(c,cam,q,s,dx,dy,a,**k):
    x,y,_,_=proj(cam,[q]);tag(c,s,float(x[0])+dx,float(y[0])+dy,float(x[0]),float(y[0]),a,**k)
def updraft(c,cam,t,a,sp,lean,top):
    hz=min(5.4,top-.1)
    def path(u,i):
        z=.16+u*hz;r=.30+.16*(i%2)+.95*(1-ramp(u,0,.24));th=i*2.399+sp*u*4.4+1.2*(1-ramp(u,0,.24))*sp;x=lean*.135*max(0,z-.9)**1.5;return(x+r*math.cos(th),x*.32+r*math.sin(th),z)
    flow(c,cam,path,6,t,.24,.27,.20,ORG,a,3,lo=.55)
def ringarrow(c,cam,t,z,R,lean,a,n=2,w=.26):
    x=lean*.135*(z-.9)**1.5
    for i in range(n):
        h=t*1.25+i*TAU/n;p=np.array([(x+R*math.cos(h-2.1*(1-j/20)),x*.32+R*math.sin(h-2.1*(1-j/20)),z) for j in range(21)]);band(c,cam,p,(0,0,1),w,'#ffffff',a,lo=.0)
def scene(buf,c,t):
    cam=camera(t);st=state(t);storm(buf,cam,.6,**st);lean=st['lean']
    c.save();c.rectangle(0,TOP,W,H);c.clip()
    sa=1-ramp(t,8,9.4);streaks(c,cam,t,(1-.45*ramp(t,8,10))*(1-ramp(t,17,18.6)));pole(c,cam,t,sa);wa=ramp(t,8.2,9.6)*(1-ramp(t,17.2,19));winds(c,cam,t,wa,(0,));tube(c,cam,t)
    if wa>0:winds(c,cam,t,wa,(1,2))
    updraft(c,cam,t,hold(t,18.6,37.2,1.2)*(1-.38*ramp(t,26,29)),ramp(t,26,30.5),lean,2.0+st['grow']*5.75)
    if t>37:
        a=hold(t,39,55,1.2);[ringarrow(c,cam,t+k,z,R,lean,a) for z,R,k in((3.35,1.75,0),(5.0,1.7,1.3))]
        b=hold(t,38.4,48.3,.8)
        for l,(z,L,col,wd) in enumerate(((.35,1.1,LOW,.24),(3.2,2.0,MID,.27),(6.6,3.3,HI,.34))):
            d=(math.sin(LV[l][1]),math.cos(LV[l][1]));
            for j in range(2):
                sp=(.5,.9,1.7)[l];ln=L;G=(4.6,4.6,8.2)[l];h=((t*sp/G+j*.5)%1)*G;o=((-2.7,-5.4),(-6.6,-3.2),(-8.6,-1.6))[l];p=[(o[0]+d[0]*(h-ln+ln*i/10),o[1]+d[1]*(h-ln+ln*i/10),z) for i in range(11)];ribbon(c,cam,p,wd,col,b*cl(h*1.2)*cl((G-h)*1.2))
    # labels
    x,y,_,_=proj(cam,[(0,0,LV[2][0]),(0,0,LV[0][0])]);pill(c,'STRONG WEST WIND',1500,238,56,'#d92a20',a=hold(t,4.0,8.2));pill(c,'LIGHT SOUTH WIND',1125,768,56,GOLD,NAVY,a=hold(t,1.8,8.2))
    pill(c,'WIND SHEAR',330,250,72,BLUE,a=hold(t,5.0,16.6))
    p=cam.pt(0,-3.0,Z0+R0);lab(c,cam,(0,-2.4,Z0+R0),'ROLLING AIR',-330,-215,hold(t,11.6,18.6),size=60)
    lab(c,cam,(.0,0,3.5),'UPDRAFT',-430,-60,hold(t,21.4,26.2),size=60,bg='#e87400')
    lab(c,cam,(0,-.5,3.7),'UPRIGHT SPIN',-480,-80,hold(t,29.6,35.6),size=60)
    X=lean*.135*(4.3-.9)**1.5;lab(c,cam,(X+.75,X*.32+.7,4.3),'ROTATING UPDRAFT',430,60,hold(t,41,48.4),size=56);lab(c,cam,(3.2,2.3,.75),'RAIN',330,20,hold(t,42.4,48.4),size=56,bg='#1974ff')
    q=ramp(t,48.8,49.4);
    if q>0:
        font(c,800,100);it=[('WIND SHEAR','#d92a20','#ffffff',0),('+',None,'#ffffff',.6),('UPDRAFT','#ff9a1f',NAVY,.6),('=',None,'#ffffff',1.3),('ROTATION','#ffffff',NAVY,1.3)];ws=[tw_(c,s)+(90 if b else 0) for s,b,_,_ in it];x=W/2-(sum(ws)+4*34)/2
        for (s,bg,fg,d),w in zip(it,ws):
            k=ramp(t,48.8+d,49.3+d);y=955+(1-k)*50
            if bg:pill(c,s,x+w/2,y,100,bg,fg,k)
            else:text(c,s,x+w/2,y-4,100,fg,k)
            x+=w+34
    c.restore()
def frame(t):
    def one(t):
        b=np.zeros((H,W,4),np.uint8);s=cairo.ImageSurface.create_for_data(b,cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s);scene(b,c,t);s.flush();return b
    b=one(t)
    if t>LOOP-XF:
        import cv2;k=sm((t-LOOP+XF)/XF);b=cv2.addWeighted(one(t-LOOP),k,b,1-k,0)
    b=np.ascontiguousarray(b);b[...,3]=255;s=cairo.ImageSurface.create_for_data(b,cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s)
    for a,e,n,txt in CAP:
        if a<=t<e:caption(c,n,txt,min(ramp(t,a+.15,a+.65),1-ramp(t,e-.35,e)))
    header(c,TITLE);credit(c,CR);s.flush();return b
SEG=Path('/tmp/shear_seg')
def seg(j):
    i,a,e,out=j;p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-threads','1','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',out+'.tmp.mp4'],stdin=subprocess.PIPE)
    for k in range(a,e):p.stdin.write(frame(k/FPS)[...,2::-1].tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(out+'.tmp.mp4',out);print(i,'done',flush=True)
if __name__=='__main__':
    if sys.argv[1]=='still':
        import cv2;[cv2.imwrite(sys.argv[3]%i if '%' in sys.argv[3] else sys.argv[3],frame(float(t))[...,:3],[1,92]) for i,t in enumerate(sys.argv[2].split(','))];sys.exit()
    N=int(LOOP*FPS);K=90;SEG.mkdir(exist_ok=True);J=[(i,a,min(N,a+K),f'{SEG}/{i:02}.mp4') for i,a in enumerate(range(0,N,K))]
    with Pool(2) as p:p.map(seg,[j for j in J if not os.path.exists(j[3])],1)
    (SEG/'l.txt').write_text(''.join(f"file '{j[3]}'\n" for j in J));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{SEG}/l.txt','-c','copy','-movflags','+faststart',sys.argv[1]],check=True);print('wrote',sys.argv[1])
