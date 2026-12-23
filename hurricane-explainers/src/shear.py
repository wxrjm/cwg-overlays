"""How wind shear affects tropical cyclones"""
from kit import *
TITLE='WIND SHEAR VS. HURRICANES';LOOP=58;CUTS=(9,51);CR='Source: NOAA/AOML · Not to scale'
CAP=[(0,9,1,'Wind shear is how much the wind changes with height',BLUE),(9,18.5,2,'Low shear lets the storm stand up straight',BLUE),(18.5,27,3,'Strong winds up high push the top over',BLUE),(27,35,4,'Dry air gets into the core',BLUE),(35,45,5,'Thunderstorms get shoved to one side',BLUE),(45,51,6,'Most storms weaken, but a few fight it off',RED)]
w_=.40
HZ=.40
def split(buf,c,t,recap):
    for s in(0,1):
        vp=(s*960,TOP,960,H-TOP);k=ramp(t,.6,2.6) if not recap else 1
        if recap:
            cam=Cam(-4+t*1.1,28,3.15,.0 if not s else .34,-.12,.0,vp);storm(buf,cam,t+20,1.2+t*w_,H=.36,shear=.95*s,shy=.25*s,dry=.95*s,low=s,power=1-.45*s)
        else:
            cam=Cam(0,7,2.55,.0 if not s else .30*k,0,.27,vp);tw=[(-.05,.05,.50,1.0),(.26,.12,.34,.72),(-.36,-.05,.30,.52)];storm(buf,cam,t+4,0,tw,H=.62,org=0,shear=.98*k*s)
            c.save();c.rectangle(*vp);c.clip();X=cam.eye[0]
            for l in range(5):
                z=.62*(.13+l*.215);v=(.20+.13*l) if s else .34;v=mix(.34,v,k) if s else v;col=mix_(GOLD,'#ff4a3a',l/4) if s else GOLD
                for q in range(3):
                    L=v*.95;x=((t*v*.75+q*.86+l*.37*s+.1)%2.58)-1.29;fa=min(1,(x+1.29)*4,(1.29-x)*4);ribbon(c,cam,[(X+x-L/2+L*i/10,-.42,z) for i in range(11)],24,col,ramp(t,.3,.9)*fa)
            c.restore()
    c.set_source_rgb(1,1,1);c.rectangle(956,TOP,8,H-TOP);c.fill()
    a=ramp(t,.4,.9);pill(c,'LOW SHEAR',480,212,60,'#138a3c',a=a);pill(c,'HIGH SHEAR',1440,212,60,RED,a=a)
    if recap:
        for x,s,b,d in((480,'CAN STRENGTHEN','UNDER ABOUT 23 MPH',0),(1440,'USUALLY WEAKENS','ABOVE ABOUT 23 MPH',.9)):
            q=ramp(t,1.1+d,1.7+d);pill(c,s,x,900+(1-q)*40,84,'#ffffff',NAVY,q);pill(c,b,x,1000+(1-q)*40,44,BLUE,a=q)
    else:
        x=960;y0,y1=300,862;q=ramp(t,1.2,1.9)
        if q>0:
            for w,col,al in((16,(.02,.07,.2),.55),(9,(1,1,1),1)):
                c.new_path();c.move_to(x,y1);c.line_to(x,mix(y1,y0+26,q));c.set_line_width(w);c.set_source_rgba(*col,al);c.stroke()
            c.new_path();c.move_to(x-26,mix(y1,y0+34,q));c.line_to(x,mix(y1,y0-14,q));c.line_to(x+26,mix(y1,y0+34,q));c.close_path();c.set_source_rgb(1,1,1);c.fill()
            pill(c,'40,000 FT',x,y0-34,38,'#ffffff',NAVY,q);pill(c,'OCEAN',x,y1+14,38,'#ffffff',NAVY,q)
def mix_(a,b,k):return tuple(mix(x,y,k) for x,y in zip(rgb(a),rgb(b)))
def dial(c,x,y,lab,v,stops,a):
    if a<=0:return
    R=88;c.set_line_cap(0)
    for i in range(30):
        q=i/30;c.new_path();c.arc(x,y,R,math.pi*(1+q),math.pi*(1+q+1/30)+.012);c.set_line_width(26);u=q*(len(stops)-1);j=min(len(stops)-2,int(u));c.set_source_rgba(*mix_(stops[j],stops[j+1],u-j),a);c.stroke()
    an=math.pi*(1+cl(v,.03,.97));c.new_path();c.move_to(x+math.cos(an+1.57)*9,y+math.sin(an+1.57)*9);c.line_to(x+math.cos(an)*(R-6),y+math.sin(an)*(R-6));c.line_to(x-math.cos(an+1.57)*9,y-math.sin(an+1.57)*9);c.close_path();c.set_source_rgba(*rgb(NAVY),a);c.fill();c.arc(x,y,13,0,TAU);c.fill();text(c,lab,x,y+38,34,NAVY,a)
def S(t):
    b=lambda *k:kf(t,k)
    return dict(shear=b((19.6,0),(24.5,.88),(35,.88),(37,.98)),shy=b((35.2,0),(37.5,.28)),dry=b((27.6,0),(33,.9),(38,1),(44.5,1),(50.5,2.1)),low=b((29,0),(35,1)),ycut=b((11.3,-1.2),(13.6,0),(35,0),(36.8,-1.2)),heat=b((12.8,0),(14.4,1),(35,.9),(36.2,0)),power=b((27.5,1),(34,.72),(45,.62),(50,.15)))
def main(buf,c,t):
    s=S(t);b=lambda *k:kf(t,k)
    yaw,el,d,tx,ty,tz=b((9,(-14,33,2.25,0,-.02,.03)),(13.2,(0,11.5,1.98,0,0,.13)),(19.5,(0,11.5,1.98,0,0,.13)),(24.5,(0,11.5,2.08,.16,0,.13)),(35,(0,11.5,2.08,.14,0,.13)),(38.2,(0,72,2.8,.34,-.06,0)),(45,(0,72,2.8,.34,-.06,0)),(50,(8,42,2.5,.30,-.05,0)))
    cam=Cam(yaw,el,d,tx,ty,tz);storm(buf,cam,t+4,1.2+t*w_,**s,H=HZ)
    off=lambda zz:s['shear']*.70*zz**1.15;sp=lambda zz:(off(zz),off(zz)*s['shy'],zz*HZ)
    # wind at each level
    a=hold(t,14.6,35.3,.7);k=ramp(t,19.4,23)
    for l in range(3):
        zz=(.18,.62,1.13)[l];v=mix(.13,(.13,.24,.46)[l],k);n=3 if l<2 else 4
        for q in range(n):
            x=((t*v*1.5+q*3.6/n+l*.5)%3.6)-1.7;L=.16+v*.75;fa=min(1,(x+1.7)*4,(1.9-x)*4);up=.0
            ribbon(c,cam,[(x-L/2+L*i/10,-.30,zz*HZ+up) for i in range(11)],mix(17,(17,20,30)[l],k),mix_(GOLD,(GOLD,'#ff9a30','#ff4030')[l],k),a*fa*(1 if l==2 else 1-ramp(t,27,28)))
    # spine
    q=hold(t,14.2,35.2,.6)
    if q>0:
        P=[cam.pt(*(lambda v:(v[0],-.02,v[2]))(sp(i/16*1.08))) for i in range(17)]
        for w,col,al,ds in((15,(.02,.07,.2),.5,()),(8,(1,1,1),1,(26,16))):
            c.new_path();[c.line_to(p[0],p[1]) for p in P];c.set_dash(ds);c.set_line_width(w);c.set_line_cap(1);c.set_source_rgba(*col,al*q);c.stroke()
        c.set_dash(())
    p=cam.pt(.0,-.02,.10);tag(c,'HEAT',p[0]-330,845,p[0]-18,p[1],hold(t,14.8,19.4,.4),size=56,bg='#f07800')
    p=cam.pt(-.95,-.3,1.13*HZ);pill(c,'STRONG UPPER WIND',880,262,56,RED,a=hold(t,20.6,27))
    if t<36:
        a=hold(t,27.4,35.4,.6);flow(c,cam,lambda u,i:(-1.55+1.68*u,-.16-.05*(i%3),HZ*(.40+.15*(i%3)-.10*u+.05*math.sin(u*5+i))),9,t,.27,.24,24,TAN,a,3,.05);pill(c,'DRY AIR',260,488,60,TAN,NAVY,a)
    a=hold(t,37.6,45.4,.6)
    if a>0:
        flow(c,cam,lambda u,i:(-1.35+3.2*u,-.06+.60*i,HZ*1.25),2,t,.30,.17,36,'#ff4030',a*.95)
        flow(c,cam,lambda u,i:((.30-.05*u)*math.cos(i*TAU/3+u*2.3),(.30-.05*u)*math.sin(i*TAU/3+u*2.3),.10),3,t,.42,.5,17,GOLD,a)
        p=cam.pt(0,0,.02);tag(c,'CENTER',420,800,p[0],p[1],hold(t,38.6,45.2,.4),size=58,bg='#ffffff',fg=NAVY);p=cam.pt(.62,.12,HZ);tag(c,'THUNDERSTORMS',1560,845,p[0],p[1],hold(t,39.8,45.2,.4),size=58)
    a=hold(t,9.8,50.9,.5)
    if a>0:
        x,y=1420,166;shade(c,x,y,470,166,16,a);rr(c,x,y,470,166,16);c.set_source_rgba(1,1,1,.96*a);c.fill();v=kf(t,((19.6,.14),(24.5,.88)));st=kf(t,((10.5,.62),(18,.88),(22,.86),(34,.45),(45,.34),(50.5,.12)))
        dial(c,x+122,y+110,'WIND SHEAR',v,('#19a84a','#ffd23a','#e02a20'),a);dial(c,x+348,y+110,'STORM POWER',st,('#a9bdd8','#4a90f0','#0a2f7a'),a)
def scene(buf,c,t):
    if t<9:split(buf,c,t,0)
    elif t<51:main(buf,c,t)
    else:split(buf,c,t-51,1)
