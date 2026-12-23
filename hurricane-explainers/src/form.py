"""The six ingredients a hurricane needs to form"""
from kit import *
import json
TITLE='HOW HURRICANES FORM';LOOP=68;CUTS=();CR='Sources: NOAA/AOML, NOAA Ocean Service · Not to scale'
S0=[7.2,15.5,24.5,32.5,40.5,50];END=58.5
CAP=[(0,6.4,0,'It takes six ingredients to build a hurricane',BLUE),(S0[0],S0[1],1,'Start with a cluster of storms',BLUE),(S0[1],S0[2],2,'Warm, deep ocean water for fuel',BLUE),(S0[2],S0[3],3,'Unstable air that builds tall storms',BLUE),(S0[3],S0[4],4,'Moist air in the middle levels',BLUE),(S0[4],S0[5],5,'Spin from the turning Earth',BLUE),(S0[5],END,6,'Low wind shear keeps the storm stacked',BLUE),(END,63.2,0,'All six together can build a hurricane',BLUE),(63.2,LOOP,0,'But many clusters never become one',BLUE)]
LAND=json.load(open(B/'land.json'))
TW=((-.66,-.06,.37,.90),(-.14,.26,.36,.82),(.10,-.40,.40,1.0),(.58,.06,.37,.92),(-.38,-.56,.28,.60),(.74,-.46,.27,.55),(.34,.52,.32,.78),(-.82,.46,.30,.66),(-.02,-.02,.30,.70))
# spin angle: quick in the opening shot, stopped for the early cluster, then building
_w=lambda t:kf(t,((0,.40),(5,.40),(7.5,0),(41,0),(46,.24),(58,.36),(62,.40)))
_R=[0]
for i in range(int((LOOP+2)*60)):_R.append(_R[-1]+_w(i/60)/60)
rot=lambda t:_R[int(cl(t*60,0,len(_R)-1))] if t>=0 else t*.4
def main(buf,c,t):
    b=lambda *k:kf(t,k)
    org=b((5.0,1),(8.0,0),(42,0),(49.5,.42),(57,.72),(62.5,1));tall=b((5.2,0),(8,.52),(24.8,.56),(29.5,1));wide=b((32.8,1),(38.5,1.16));warm=b((15.8,0),(18.2,1),(24.5,1),(27.2,0));moist=b((33,0),(35,.95),(39.2,.95),(41.2,0));HH=b((5,.38),(8,.52),(42,.52),(57,.42),(63,.38))
    yaw,el,d,tx,ty,tz=b((0,(-10,31,2.12,0,-.04,.0)),(5.2,(-3,31,2.12,0,-.04,.0)),(8.6,(0,15,2.5,0,-.12,.13)),(15.5,(0,15,2.5,0,-.12,.13)),(18.4,(0,11,2.62,0,-.22,-.05)),(24.2,(0,11,2.62,0,-.22,-.05)),(27,(0,10,2.36,0,-.1,.19)),(40.3,(0,10,2.36,0,-.1,.19)),(44,(0,36,2.72,.24,-.10,0)),(50,(0,36,2.72,.24,-.10,0)),(53,(0,17,2.25,.05,-.05,.10)),(58.3,(0,17,2.25,.05,-.05,.10)),(63.5,(-16,31,2.12,0,-.04,0)),(LOOP,(-10.5,31,2.12,0,-.04,0)))
    r=rot(t);cs,sn=math.cos(r-rot(8)),math.sin(r-rot(8));dr=.16*(1-cl((t-7.5)/16));tw=[]
    if org<.995:
        for i,(x,y,R,h) in enumerate(TW):
            x+=dr;p=.90-.26*org;x,y=(x*cs-y*sn)*p,(x*sn+y*cs)*p;g=tall*(1-.10*math.sin(t*.7+i*2.1)**2);tw.append((x,y,R*(.80+.20*tall)*wide,max(.0,h*g)))
    cam=Cam(yaw,el,d,tx,ty,tz);storm(buf,cam,t+6,r+1.2,tw,org=org,warm=warm,slab=1,yf=b((14.6,-1.95),(18,-1.12),(24.4,-1.12),(27.4,-1.95)),moist=moist,H=HH)
    P=cam.pt
    p=P(TW[0][0]+dr,-.06,HH*.45);tag(c,'TROPICAL WAVE',640,330,*P(TW[2][0]+dr,-.40,HH*.42)[:2],hold(t,9,15.3),size=58,bg='#ffffff',fg=NAVY)
    # 2 warm water
    a=hold(t,17,24.4,.6)
    if a>0:
        y0=P(1.0,-1.12,0);y1=P(1.0,-1.12,-.215);x=1330;c.set_line_cap(1)
        for w,col,al in((17,(.02,.07,.2),.5),(9,(1,1,1),1)):
            c.new_path();[(c.move_to(x-26,y),c.line_to(x+26,y)) for y in(y0[1]+8,y1[1])];c.move_to(x,y0[1]+8);c.line_to(x,y1[1]);c.set_line_width(w);c.set_source_rgba(*col,al*a);c.stroke()
        pill(c,'150 FEET DEEP',x+50,(y0[1]+y1[1])/2+4,58,'#ffffff',NAVY,a,0);pill(c,'80°F OR WARMER',420,(y0[1]+y1[1])/2+4,58,'#ffffff','#c4121f',a)
        flow(c,cam,lambda u,i:(-1.18+.30*i+.012*math.sin(u*7+i),-.80+.12*(i%3),.02+.34*u),8,t,.30,.46,15,'#ffe9a8',a,5,.5)
    # 3 unstable air
    a=hold(t,25,32.6,.6)
    if a>0:
        flow(c,cam,lambda u,i:(TW[(0,2,3,4,5,8)[i%6]][0]+dr+(-.05 if i<6 else .06),TW[(0,2,3,4,5,8)[i%6]][1]-.24,HH*(.05+1.02*u*(1 if i%6 not in(3,4) else .75))),12,t,.28,.34,22,'#ff7a28',a,8,.4);pill(c,'WARM AIR RISES',960,232,60,'#e8590c',a=hold(t,26,32.6))
    p=P(-1.0,-.4,HH*.42);pill(c,'MOIST AIR, ABOUT 3 MILES UP',960,232,60,'#0b7fc2',a=hold(t,34.4,40.6))
    a=hold(t,34.2,40.8,.7)
    if a>0:
        for i in range(70):
            x=-1.25+2.5*((rnd(i)+t*.012)%1);y=-.95+rnd(i+90)*.7;q=P(x,y,HH*(.42+(rnd(i+50)-.5)*.20+.012*math.sin(t*1.4+i)));z=mix(5,10,rnd(i+7))
            c.new_path();c.move_to(q[0],q[1]-z*1.6);c.curve_to(q[0]+z*1.2,q[1]-z*.1,q[0]+z*.8,q[1]+z,q[0],q[1]+z);c.curve_to(q[0]-z*.8,q[1]+z,q[0]-z*1.2,q[1]-z*.1,q[0],q[1]-z*1.6);c.set_source_rgba(1,1,1,a*.95);c.fill_preserve();c.set_source_rgba(.04,.42,.72,a);c.set_line_width(2.2);c.stroke()
    # 5 spin
    a=hold(t,42,50.2,.7)
    if a>0:
        flow(c,cam,lambda u,i:((1.08-.22*u)*math.cos(i*TAU/5+u*2.0),(1.08-.22*u)*math.sin(i*TAU/5+u*2.0),.05),5,t,.24,.40,32,GOLD,a)
    globe(c,1530,392,178,t,hold(t,41.4,50.3,.6))
    # 6 low shear
    a=hold(t,52,58.6,.6)
    if a>0:
        for l in range(4):
            for q in range(4):
                x=1.22-((t*.20+q*.68)%2.72);fa=min(1,(x+1.5)*4,(1.22-x)*4);ribbon(c,cam,[(x+.14-.28*i/10,-.62,HH*(.14+.33*l)) for i in range(11)],20,GOLD,a*fa)
        pill(c,'SIMILAR WIND AT EVERY LEVEL',900,232,60,GOLD,NAVY,a)
    track(c,t)
def globe(c,x,y,R,t,a):
    if a<=.01:return
    lat0,lon0=math.radians(13),math.radians(-38-(t-41)*2.4);s0,c0=math.sin(lat0),math.cos(lat0)
    def pj(lo,la):
        l,f_=math.radians(lo)-lon0,math.radians(la);X=math.cos(f_)*math.sin(l);Y=c0*math.sin(f_)-s0*math.cos(f_)*math.cos(l);Z=s0*math.sin(f_)+c0*math.cos(f_)*math.cos(l)
        if Z<0:
            n=math.hypot(X,Y) or 1;X,Y=X/n,Y/n
        return x+X*R,y-Y*R,Z
    c.push_group();c.new_path();c.arc(x,y,R+12,0,TAU);c.set_source_rgba(1,1,1,1);c.fill();c.arc(x,y,R,0,TAU);g=cairo.RadialGradient(x-60,y-70,20,x,y,R);g.add_color_stop_rgb(0,.22,.55,.90);g.add_color_stop_rgb(1,.03,.18,.45);c.set_source(g);c.fill_preserve();c.clip()
    for poly in LAND:
        q=[pj(*p) for p in poly]
        if all(p[2]<0 for p in q):continue
        c.new_path();[c.line_to(p[0],p[1]) for p in q];c.close_path();c.set_source_rgb(.45,.68,.36);c.fill()
    band=[pj(l,4.35) for l in range(-128-int((t-41)*2.4),53-int((t-41)*2.4),6)];b2=[pj(l,-4.35) for l in range(-128-int((t-41)*2.4),53-int((t-41)*2.4),6)]
    c.new_path();[c.line_to(p[0],p[1]) for p in band];[c.line_to(p[0],p[1]) for p in b2[::-1]];c.close_path();c.set_source_rgba(.90,.10,.12,.72);c.fill()
    c.new_path();[c.line_to(*pj(l,0)[:2]) for l in range(-128-int((t-41)*2.4),53-int((t-41)*2.4),6)];c.set_line_width(2.5);c.set_source_rgb(1,1,1);c.stroke()
    c.reset_clip();X,Y,Z=pj(-47-(t-41)*1.2-(t-41)*0,17);hsym(c,X,Y,24,t*2.2,1);c.pop_group_to_source();c.paint_with_alpha(a)
    pill(c,'300+ MILES FROM THE EQUATOR',x-60,y+R+62,44,'#ffffff',NAVY,a)
def hsym(c,x,y,r,an,a):
    c.save();c.translate(x,y);c.rotate(-an) # minus: counter-clockwise on screen
    for col,g in(((1,1,1),5),(rgb(RED),0)):
        c.set_source_rgba(*col,a)
        for s in(0,1):
            c.save();c.rotate(s*math.pi);c.new_path();c.move_to(r+g*.6,0);c.curve_to(r+g*.6,-r*.9,r*.5,-r*1.75-g*.5,-r*.55,-r*1.8-g*.5);c.curve_to(r*.0,-r*1.35,-r*.2,-r*1.1,-r*.1,-r*.5);c.close_path();c.fill_preserve();c.set_line_width(max(g,.1));c.stroke();c.restore()
        c.new_path();c.arc(0,0,r+g*.6,0,TAU);c.fill()
    c.new_path();c.arc(0,0,r*.42,0,TAU);c.set_source_rgba(1,1,1,a);c.fill();c.restore()
def icon(c,n,x,y,on,t):
    c.save();c.translate(x,y);w=(1,1,1);c.set_source_rgba(*w,mix(.75,1,on));c.set_line_width(7);c.set_line_cap(1);c.set_line_join(1)
    if n==0:
        for a,b,r in((-15,5,13),(0,-6,17),(16,4,13)):c.new_path();c.arc(a,b,r,0,TAU);c.fill()
        c.rectangle(-15,4,31,14);c.fill()
    if n==1:
        c.new_path();c.move_to(0,-24);c.line_to(0,12);c.set_line_width(13);c.stroke();c.new_path();c.arc(0,16,13,0,TAU);c.fill();c.set_source_rgba(*(rgb(RED) if on>.5 else rgb('#5a6f95')),1);c.new_path();c.move_to(0,-12);c.line_to(0,14);c.set_line_width(5);c.stroke();c.new_path();c.arc(0,16,7.5,0,TAU);c.fill()
    if n==2:c.new_path();c.move_to(0,24);c.line_to(0,-20);c.move_to(-17,-5);c.line_to(0,-23);c.line_to(17,-5);c.stroke()
    if n==3:c.new_path();c.move_to(0,-27);c.curve_to(22,2,16,24,0,24);c.curve_to(-16,24,-22,2,0,-27);c.fill()
    if n==4:
        c.new_path();c.arc_negative(0,0,19,.5,.5-4.9);c.stroke();e=.5-4.9;X,Y=19*math.cos(e),19*math.sin(e);d=e-math.pi/2;c.new_path();c.move_to(X+math.cos(d)*17,Y+math.sin(d)*17);c.line_to(X+math.cos(d+2.1)*14,Y+math.sin(d+2.1)*14);c.line_to(X+math.cos(d-2.1)*14,Y+math.sin(d-2.1)*14);c.close_path();c.fill()
    if n==5:
        for k in(-16,0,16):c.new_path();c.move_to(20,k);c.line_to(-18,k);c.move_to(-9,k-7);c.line_to(-19,k);c.line_to(-9,k+7);c.set_line_width(5.5);c.stroke()
    c.restore()
def track(c,t):
    for i in range(6):
        a=ramp(t,.7+i*.28,1.1+i*.28)*(1-ramp(t,LOOP-.9,LOOP-.3));x,y=1846,226+i*112
        if t<0:a=0
        if a<=0:continue
        on=ramp(t,S0[i]+.7,S0[i]+1.1);cur=1 if i<5 and S0[i]<=t<S0[i+1] or i==5 and S0[5]<=t<END else 0;r=44*(.6+.4*a)*(1+.22*math.sin(math.pi*cl((t-S0[i]-.6)/.6))+.10*cur*on)
        c.new_path();c.arc(x,y+4,r+7,0,TAU);c.set_source_rgba(.02,.07,.2,.35*a);c.fill();c.arc(x,y,r+5,0,TAU);c.set_source_rgba(1,1,1,a);c.fill();c.arc(x,y,r,0,TAU);col=[mix(p,q,on) for p,q in zip(rgb('#5a6f95'),rgb(('#1974ff','#e8590c','#e8590c','#0b7fc2','#d99a00','#138a3c')[i]))];c.set_source_rgba(*col,a);c.fill();icon(c,i,x,y,on,t)
        if on>0:
            c.new_path();c.arc(x-36,y+30,17*on,0,TAU);c.set_source_rgba(1,1,1,a);c.fill();c.arc(x-36,y+30,14*on,0,TAU);c.set_source_rgba(*rgb('#138a3c'),a);c.fill();c.new_path();c.move_to(x-43,y+30);c.line_to(x-38,y+36);c.line_to(x-29,y+24);c.set_line_width(4.5*on);c.set_source_rgba(1,1,1,a);c.stroke()
scene=main
