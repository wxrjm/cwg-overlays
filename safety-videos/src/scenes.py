from lib import *
GR='#2f6b4a'; GRD='#1f4a35'
def tor(g,x,top,bot,t,wt,wb,c='#4b5468',fade=130,**k):
    g.glow(x,top+30,wt*1.15,'#1d232d',.85); g.c.push_group(); tornado(g,x,top,bot,t,wt,wb,c,**k); g.c.pop_group_to_source(); m=cairo.LinearGradient(0,top,0,top+fade); m.add_color_stop_rgba(0,1,1,1,0); m.add_color_stop_rgba(1,1,1,1,1); g.c.mask(m)
def ground(g,y,c1=GR,c2=GRD): g.grad(0,y,W,H-y,[c1,c2])
def road(g,y,h,off,c='#3a3f4c'):
    g.rect(0,y,W,h,c); g.rect(0,y,W,5,'#6a7080')
    x=-(off%180)
    while x<W: g.rect(x,y+h*.47,96,9,'#f4d35e',.9); x+=180
def flick(t,ts): return sum(math.exp(-(t-a)*7) for a in ts if t>=a)
# ================= TORNADO
def T1(g,t,d):
    deckbg(g,t,y1=875); x=lerp(1560,1230,t/d)
    tor(g,x,330,858,t,430,84,'#56617a'); g.img(treeline(852,12,46,'#26332f',6),0,0)
    ground(g,850,'#3b5a3c','#22382a')
    for i,xx in enumerate((60,150,260,1790,1870)): pine(g,xx,868+(i%2)*14,1.0+.2*(i%3),'#16302a',14+8*math.sin(t*5+i))
    house(g,420,930,330,190,'#cfd8e6','#2c3d63'); 
    for i,(xx,s) in enumerate(((330,1.0),(820,.9))): tree(g,xx,940,s,-46-16*math.sin(t*6+i*2),'#25583c')
    road(g,955,60,t*0); 
    r=random.Random(2)
    for i in range(30):
        X=(r.uniform(0,2100)+t*r.uniform(700,1200))%2200-100; Y=r.uniform(560,1000)+math.sin(t*4+i)*20
        g.c.save(); g.c.translate(X,Y); g.c.rotate(t*6+i); g.rect(-9,-3,18,6,'#2c3326',.8); g.c.restore()
    rain2(g,t,170,.4,a=.28)
def cut_house(g,X,Y,t,hi,dark=.0,windows=0,storm=True,crack=None):
    """two-storey cutaway. X,Y top left; 1240x700. hi=interior-room highlight 0..1"""
    w,h=1240,640; wall='#f3f5f9'; cols=(0,430,810,1240)
    g.poly([(X-70,Y),(X+w/2,Y-150),(X+w+70,Y)],'#33466f')
    g.rect(X-14,Y,w+28,h+16,'#b9c2d2')
    tint=['#dfe7f4','#e9edf6','#dfe7f4']
    for f in range(2):
        for i in range(3): g.rect(X+cols[i]+7,Y+10+f*315,cols[i+1]-cols[i]-14,300,tint[i])
    # outside windows
    for f in range(2):
        for i in (0,2):
            wx=X+(48 if i==0 else 1040); wy=Y+70+f*315
            g.rect(wx-8,wy-8,166,146,WHITE,1,4); g.grad(wx,wy,150,130,['#3a4760','#7d8894'])
            g.rect(wx+72,wy,6,130,WHITE); g.rect(wx,wy+62,150,6,WHITE)
            if crack is not None:
                k=t-crack-(f*.25+i*.12)
                if k>0:
                    r=random.Random(i*7+f)
                    for j in range(9):
                        a=r.uniform(0,6.3); R=r.uniform(40,80); g.line([(wx+75,wy+60),(wx+75+math.cos(a)*R*.5+8,wy+60+math.sin(a)*R*.4),(wx+75+math.cos(a)*R,wy+60+math.sin(a)*R*.8)],3,WHITE)
                    if k<1.1:
                        for j in range(16):
                            vx=(1 if i==0 else -1)*r.uniform(60,420); vy=r.uniform(-160,60); px=wx+75+vx*k; py=wy+60+vy*k+520*k*k
                            if py<Y+300+f*315: g.poly([(px,py),(px+14,py+5),(px+4,py+16)],'#cfe4ff',.95)
    # furniture
    g.rect(X+230,Y+222,180,60,'#6d8fc7',1,10); g.rect(X+395,Y+175,16,130,'#5b4636'); g.rect(X+350,Y+200,50,30,WHITE,1,10)     # bed
    g.rect(X+930,Y+236,170,14,'#7a5a42'); g.rect(X+940,Y+250,12,58,'#7a5a42'); g.rect(X+1078,Y+250,12,58,'#7a5a42'); g.rect(X+985,Y+178,74,54,'#22335c',1,5)
    g.rect(X+900,Y+520,190,18,'#7a5a42',1,5); g.rect(X+985,Y+538,16,86,'#7a5a42')                                                 # table
    g.rect(X+455,Y+60,110,248,'#c8d2e4',1,4)
    # interior bath
    bx=X+430; by=Y+315+10
    if hi>0: g.rect(bx+7,by,366,300,'#ffe9a8',hi)
    g.rect(bx+232,by+208,130,84,WHITE,1,18); g.rect(bx+222,by+200,150,18,WHITE,1,8); g.line([(bx+352,by+200),(bx+352,by+170),(bx+332,by+170)],8,'#9aa6b8')
    g.rect(bx+30,by+60,80,96,'#cfe0fa',1,8)
    # stairs left column, lower floor
    for i in range(9): g.rect(X+88+i*30,Y+325+i*33.5,30,300-i*33.5,mix('#8a6a50','#000000',i*.012))
    g.rect(X+62,Y+306,262,24,'#dfe7f4')
    if dark: 
        for f in range(2):
            for i in range(3):
                if (f,i)!=(1,1): g.rect(X+cols[i],Y+f*315,cols[i+1]-cols[i],325,'#0b1530',dark)
    if hi>0:
        g.c.set_line_width(12); g.rpath(bx+5,by-4,370,308,8); g.col(GOOD,hi); g.c.stroke()
def walkpath(pts,s):
    """pts list of (x,y); s distance"""
    for p,q in zip(pts,pts[1:]):
        L=math.dist(p,q)
        if s<=L: return lerp(p[0],q[0],s/L),lerp(p[1],q[1],s/L),True,(1 if q[0]>=p[0] else -1)
        s-=L
    return pts[-1][0],pts[-1][1],False,1
def crouch(g,x,y,s,shirt,skin='#c98d62',hair='#2a1c14',face=1,helmet=None,ph=0):
    """kneeling, head down, hands over neck. s = scale (1 ~ 300px wide)"""
    g.c.save(); g.c.translate(x,y); g.c.scale(face*s,s); b=math.sin(ph)*2
    g.line([(-88,-34),(18,-26)],46,'#22335c'); g.line([(18,-26),(-96,-17)],34,mix('#22335c','#000000',.2)); g.line([(-100,-15),(-126,-12)],24,'#1b1b22')
    c=g.c; c.new_path(); c.move_to(-92,-52); c.curve_to(-100,-112+b,-46,-142+b,0,-134+b); c.curve_to(42,-128+b,76,-108+b,80,-84+b); c.curve_to(78,-60+b,40,-46,10,-50); c.close_path(); g.col(shirt); c.fill_preserve(); c.set_line_width(26); c.stroke()
    g.circ(98,-48+b,37,skin); g.c.new_path(); g.c.arc(100,-52+b,40,-2.5,.75); g.c.close_path(); g.col(hair); g.c.fill()
    if helmet: g.c.new_path(); g.c.arc(102,-54+b,48,-2.7,.85); g.c.close_path(); g.col(helmet); g.c.fill(); g.line([(64,-80+b),(134,-20+b)],7,mix(helmet,'#000000',.3))
    g.line([(52,-96+b),(120,-112+b)],27,mix(shirt,'#000000',.2)); g.line([(120,-112+b),(84,-84+b)],21,skin); g.circ(82,-82+b,13,skin)
    g.c.restore()
def T2(g,t,d):
    deckbg(g,t,y1=1000,flip=True); g.img(treeline(988,14,60,'#243036',6),0,0)
    rain2(g,t,230,.4,a=.32); ground(g,985,'#3b5a3c','#22382a'); X,Y=340,330
    hi=ss(t,5.2,6.0); cut_house(g,X,Y,t,hi,dark=.55*ss(t,5.4,6.4),crack=7.4)
    pts=[(X+330,Y+310),(X+100,Y+325),(X+375,Y+625),(X+560,Y+625)]
    # path hint
    for j,(lag,h,kw) in enumerate(((150,170,dict(shirt='#c94f7c',hair='#5a3417',skin='#e0ac86',long=True)),(75,118,dict(shirt='#ffb81c',hair='#2a1c14')),(0,190,dict(shirt='#1974ff')))):
        s=max(0,(t-1.5)*205-lag); tgt=[pts[0],pts[1],pts[2],(X+(532 if j==0 else 628 if j==1 else 712),Y+625)]
        x,y,mv,f=walkpath(tgt,s); 
        if s==0: person(g,x-lag*.0+(0,40,80)[2-j]*1.0-20,y,h,**kw,face=-1)
        elif mv: person(g,x,y,h,ph=t*9+j,face=f,**kw)
        else: crouch(g,x,y,h/262,kw['shirt'],kw.get('skin','#c98d62'),kw.get('hair','#2a1c14'),1 if j<2 else -1,ph=t*3+j)
    badge(g,X+430+372,Y+325,44,True,pop(t,6.0))
def T3(g,t,d):
    g.rect(0,150,W,930,'#dfe6f2')
    for x in range(0,W,240): g.rect(x,150,4,760,'#cdd6e6')
    g.rect(0,880,W,24,WHITE); g.grad(0,904,W,176,['#9a7b5e','#7b604a']); sh=math.sin(t*38)*2.2*ss(t,3.2,4); g.c.save(); g.c.translate(sh,0)
    g.ell(880,985,330,22,'#000000',.18)
    crouch(g,840,980,2.45,'#1974ff',helmet=None,ph=t*3)
    k=ss(t,2.2,2.9)          # helmet drops on
    if k>0:
        hx,hy=840+102*2.45,lerp(100,980-54*2.45,k*k)+math.sin(t*3)*4
        g.c.save(); g.c.translate(hx,hy); g.c.scale(2.45,2.45); g.c.new_path(); g.c.arc(0,0,49,-2.75,.62); g.c.close_path(); g.col('#d92332'); g.c.fill(); g.line([(-38,-18),(36,18)],7,'#8f0f1b'); g.c.restore()
        # arms back over the helmet
        g.c.save(); g.c.translate(840,980); g.c.scale(2.45,2.45); b=math.sin(t*3)*2
        if k>.98: g.line([(52,-96+b),(120,-120+b)],27,mix('#1974ff','#000000',.2)); g.line([(120,-120+b),(88,-92+b)],21,'#c98d62'); g.circ(86,-90+b,13,'#c98d62')
        g.c.restore()
    k=pop(t,3.7,.7)
    if k>0:
        dy=-(1-k)*330; Q=[(-160,-34),(-122,-200),(66,-206),(168,-78)]; q=[(840+a_*2.45,980+b_*2.45+dy) for a_,b_ in Q]
        for off,wd,cc in ((0,104,'#cbd5e8'),(0,92,'#f7f9fd'),(-4,16,'#8fb2ea')):
            g.c.new_path(); g.c.move_to(q[0][0],q[0][1]+off); g.c.curve_to(*[v+(off if n%2 else 0) for n,v in enumerate(sum(map(list,q[1:]),[]))]); g.col(cc,min(1,k*1.5)); g.c.set_line_width(wd); g.c.stroke()
    g.c.restore()
    r=random.Random(8)
    for i in range(16):
        t0=4.9+i*.27; q=t-t0
        if q<0: continue
        u_=r.uniform(.3,.95); B=lambda a_,b_,c_,d_:(1-u_)**3*a_+3*u_*(1-u_)**2*b_+3*u_*u_*(1-u_)*c_+u_**3*d_; hitx=840+2.45*B(-160,-122,66,168); hity=980+2.45*B(-34,-200,-206,-78)-52; s=r.uniform(14,30); T=.34; v=r.random()
        if q<T: x=lerp(hitx+300,hitx,q/T); y=lerp(hity-620,hity-s,q/T)
        else: u=q-T; x=hitx+u*(-300+v*200); y=hity-s-360*u+1500*u*u; x+=u*160*(1 if hitx>860 else -1)
        if y>1100: continue
        g.c.save(); g.c.translate(x,y); g.c.rotate(q*9+i); (g.rect(-s*1.5,-s*.3,3*s,s*.6,'#7a5a42') if i%3 else g.rect(-s*.6,-s*.4,s*1.2,s*.8,'#a8543e')); g.c.restore()
def mobile(g,x,y,w,h,t,sh,peel):
    g.c.save(); g.c.translate(x,y); g.c.rotate(sh*.006*math.sin(t*31))
    g.rect(6,-34,w-12,34,'#7d8798'); g.rect(0,-h-34,w,h,'#e3e8f0'); 
    for i in range(1,int(w//36)): g.rect(i*36,-h-34,2,h,'#cbd3e0')
    g.rect(0,-h*.42-34,w,16,'#6d8fc7')
    for k in (.08,.32,.74): g.rect(w*k,-h*.82-34,w*.14,h*.36,'#ffdf8f',1,4); g.rect(w*k+w*.066,-h*.82-34,5,h*.36,'#e3e8f0')
    g.rect(w*.53,-h*.78-34,w*.12,h*.78,'#22335c',1,4); g.rect(w*.51,-18,w*.16,18,'#5b6474'); g.rect(w*.52,-32,w*.14,16,'#8b94a4')
    for k in (.02,.97): g.line([(w*k,-34),(w*k+(-26 if k<.5 else 26),2)],5,'#4c5364')     # tie downs
    g.c.save(); g.c.translate(0,-h-34); g.c.rotate(-peel*1.0); g.c.translate(-peel*60*0,-peel*130); g.rect(-16,-22,w+32,24,'#4a5a7c',1,5); g.c.restore(); g.c.restore()
def T4(g,t,d):
    deckbg(g,t,y1=890); st=ss(t,5.6,9.5); g.img(treeline(866,10,40,'#26342f',9),0,0)
    if st>0: tor(g,lerp(-260,180,st),320,870,t,400,78,'#59647c',deb=.9)
    ground(g,865,'#466b49','#274232'); road(g,960,70,0)
    for i,x in enumerate((760,900,1840)): tree(g,x,900,.8+.1*(i%2),-(8+34*ss(t,3,8))-8*math.sin(t*6+i),'#2a6343')
    building(g,1210,930,560,400)
    pl=ss(t,7.9,9.6); mobile(g,130,930,560,190,t,ss(t,5.6,7.5),pl)
    badge(g,410,650,58,False,pop(t,.7)); badge(g,1490,470,58,True,pop(t,5.2))
    dx=1210+2*140+70
    for j,(lag,h,kw) in enumerate(((1.0,142,dict(shirt='#c94f7c',hair='#5a3417',skin='#e0ac86',long=True)),(.5,98,dict(shirt='#ffb81c')),(0,158,dict(shirt='#1974ff')))):
        q=t-2.0-lag*.8
        if q<0: continue
        x=130+560*.59+q*265
        if x<dx: person(g,x,932,h,ph=t*11+j,**kw)
    r=random.Random(3)
    for i in range(24):
        if st>.25:
            X=(r.uniform(0,1300)+t*r.uniform(500,900))%1300-60; Y=r.uniform(480,900)
            g.c.save(); g.c.translate(X,Y); g.c.rotate(t*7+i); g.rect(-10,-3,20,6,'#2b2a22',.7*st); g.c.restore()
    rain2(g,t,170,.4,a=.26)
def T5(g,t,d):
    if t<5.6:
        from hwy import highway
        highway(g,t,5.6,deckbg,building,tor); rain2(g,t,170,.12,a=.3)
    else:
        u=t-5.6; g.rect(0,150,W,930,GRAY)
        for i in range(2):
            k=out(u,.15+i*1.1,.55); 
            if k<=0: continue
            x=60+i*920; g.c.save(); g.c.translate(0,(1-k)*160); g.rect(x,196,880,840,WHITE,k,26); g.c.save(); g.rpath(x+16,212,848,808,18); g.c.clip()
            g.grad(x,212,880,560,['#3a465c','#8a8f8c']); g.rect(x,760,880,300,'#466b49')
            if i==1: g.rect(x,790,880,300,'#3d2c1f')
            if i==0: g.rect(x,850,880,190,'#3a3f4c'); car(g,x+440,945,760,'#1974ff',driver=True,duck=True)
            else:
                g.c.new_path(); g.c.move_to(x,760); g.c.curve_to(x+150,765,x+170,960,x+300,965); g.c.line_to(x+640,965); g.c.curve_to(x+720,960,x+740,770,x+900,760); g.c.line_to(x+900,1080); g.c.line_to(x,1080); g.c.close_path(); g.col('#6b4f38'); g.c.fill()
                # lying face down, hands over head
                g.line([(x+300,940),(x+480,938)],40,'#22335c'); g.line([(x+282,948),(x+296,944)],30,'#1b1b22'); g.line([(x+496,928),(x+580,930)],62,'#c94f7c'); g.circ(x+640,934,29,'#e0ac86'); g.c.new_path(); g.c.arc(x+641,930,32,-3.3,.5); g.c.close_path(); g.col('#5a3417'); g.c.fill()
                g.line([(x+584,908),(x+652,896)],22,'#a33e63'); g.line([(x+652,896),(x+632,914)],17,'#e0ac86')
                for j in range(12): xx=x+20+j*13; g.line([(xx,768),(xx+6*math.sin(u*9+j)+16,744)],5,'#5c8a5c')
                for j in range(10): xx=x+745+j*13; g.line([(xx,768),(xx+6*math.sin(u*9+j)+16,744)],5,'#5c8a5c')
            r=random.Random(i)
            for j in range(14):
                X=x+(r.uniform(0,900)+u*r.uniform(900,1500))%1000-50; Y=r.uniform(300,740); g.c.save(); g.c.translate(X,Y); g.c.rotate(u*8+j); g.rect(-13,-4,26,8,'#2b2a22',.85); g.c.restore()
            g.c.restore(); g.c.restore()
def card(g,x,y,w,h,acc,k):
    g.c.save(); g.c.translate(x+w/2,y+h/2+(1-k)*120); g.c.scale(.9+.1*k,.9+.1*k); g.c.translate(-w/2,-h/2); g.rect(6,12,w,h,NAVY,.12,28); g.rect(0,0,w,h,acc,1,28); g.rect(0,18,w,h-18,WHITE,1,22)
def T6(g,t,d):
    g.rect(0,150,W,930,GRAY)
    al=ss(t,2.7,2.9)
    for i in range(3):
        k=out(t,.2+i*.45,.5)
        if k<=0: continue
        card(g,90+i*600,300,540,620,HAZ['tornado'][1],k); bz=math.sin(t*46)*5*al*(1 if (t%1)<.55 else 0); g.c.translate(270+bz,330 if i==0 else 350)
        red='#d92332'; puls=.5+.5*math.sin(t*7)
        if i==0:
            g.rect(-125,-245,250,490,'#1b2233',1,38); g.rect(-109,-226,218,452,mix('#dbe6f7',red,al),1,24); g.rect(-34,-218,68,12,'#1b2233',1,6)
            g.poly([(0,-110),(78,30),(-78,30)],WHITE if al>.5 else BLUE); g.rect(-7,-62,14,52,red if al>.5 else WHITE,1,7); g.circ(0,8,8,red if al>.5 else WHITE)
            for j in range(2): g.rect(-72,74+j*34,144-j*44,15,WHITE if al>.5 else '#9db4d8',1,7)
        elif i==1:
            g.line([(120,-150),(168,-290)],10,'#4c5364'); g.rect(-185,-150,370,310,'#1b2233',1,30); g.rect(-160,-126,320,90,mix('#8fb2ea',red,al),1,12)
            for r_ in range(4):
                for c_ in range(7): g.circ(-150+c_*30,4+r_*36,8,'#5b6680')
            g.circ(118,62,44,'#8b94a4'); g.circ(118,62,30,'#4c5364')
        else:
            g.rect(-205,-150,410,260,'#1b2233',1,18); g.rect(-190,-135,380,230,mix('#8fb2ea','#25406e',al),1,8); g.rect(-60,110,120,26,'#3a4256'); g.rect(-110,132,220,16,'#1b2233',1,8)
            g.c.save(); g.c.new_path(); g.c.rectangle(-190,-135,380,230); g.c.clip(); g.poly([(-120,60),(-60,-60),(60,-90),(120,0),(60,70)],'#3f8f5c'); 
            if al>0: g.poly([(-30,20),(10,-60),(80,-30),(50,40)],red,.45+.4*puls)
            g.rect(-190,62,380,34,mix(BLUE,red,al)); g.c.restore()
        if al>0 and i<2:
            for j in range(3):
                q=((t*1.3+j/3)%1); g.c.new_path(); g.c.set_line_width(9*(1-q)); g.c.arc(0,-60 if i==0 else -90,190+q*90,-.5,.5); g.col(red,(1-q)*.8); g.c.stroke(); g.c.new_path(); g.c.arc(0,-60 if i==0 else -90,190+q*90,math.pi-.5,math.pi+.5); g.c.stroke()
        g.c.restore()
# ================= FLOOD
FOAM='#efe3c8'
def burst(g,x,y,t,t0,n,seed,pw=1.,sp=1.):
    """one-shot splash: a sheet of water breaking into streaks and drops"""
    q=t-t0
    if q<0 or q>1.2: return
    r=random.Random(seed); fade=1-(q/1.2)**1.5
    for i in range(int(n*2.2)):
        an=r.gauss(0,.62)*sp; v=r.uniform(240,800)*pw*math.cos(an*.8); vx=math.sin(an)*v; vy=-math.cos(an)*v; X=x+r.uniform(-60,60)*pw+vx*q; Y=y+vy*q+1050*q*q; uy=vy+2100*q
        if Y>y+18: continue
        R=r.uniform(2.5,9)*(1-.45*q)*pw**.4; s=.030; col=mix(FOAM,'#b79a6c',r.random()*.65); g.line([(X-vx*s,Y-uy*s),(X,Y)],R*1.25,col,.55*fade); g.circ(X,Y,R*.85,col,.85*fade)
    for i in range(16):                                   # foam cloud at the base
        u=(i/15-.5)*2; g.glow(x+u*(110+190*q)*pw,y-4-(1-u*u)*78*pw*math.sin(min(q/.7,1)*math.pi),(52+30*r.random())*pw*(1-.5*q),FOAM,.62*fade)
def surge(g,x0,x1,lev,t,h,seed=1):
    """water piling up against the upstream side and foaming along the hull"""
    if h<=1: return
    r=random.Random(seed); c=g.c; P=[]
    for i in range(25):
        u=i/24; X=lerp(x0-230,x0+190,u); e=ss(u,0,.56)*(1-ss(u,.56,1)); P.append((X,lev+12-(h+8)*e*(1+.10*math.sin(t*13+i*.8))))
    g.poly(P,'#a98a5c',.94); g.line(P,7,FOAM,.85)
    for i in range(34):
        q=(t*r.uniform(1.3,2.6)+r.random())%1; X=x0+r.uniform(-50,60)-q*r.uniform(-20,70); g.circ(X,lev-h*r.uniform(.35,.95)-math.sin(q*math.pi)*h*.7,r.uniform(3,11)*(1-q*.6),FOAM,.8*(1-q))
    for i in range(40):
        u=(r.random()+t*r.uniform(.35,.8))%1; X=lerp(x0-10,x1+120,u); g.ell(X,lev+4+5*math.sin(t*9+i)+r.uniform(-3,9),r.uniform(10,34),r.uniform(3,8),FOAM,.62*(1-.5*u))
    for i in range(5): X=x1+30+i*52+14*math.sin(t*5+i); c.new_path(); c.set_line_width(5); c.save(); c.translate(X,lev+16+i*5); c.scale(1,.32); c.arc(0,0,44+8*i,-1.9,1.9); c.restore(); g.col(FOAM,.55-.09*i); c.stroke()
def steam(g,x,y,t,t0,seed=4):
    if t<t0: return
    for i in range(12):
        q=((t-t0)*.75+i/12)%1
        if (t-t0)*.75+i/12-1<-.999+i/12 and (t-t0)<.3: continue
        g.circ(x+30*math.sin(i*2.1+t)+q*70,y-q*210,20+q*58,'#dfe6ec',.26*(1-q)*cl((t-t0)*2))
def logd(g,x,y,rot,s=1.):
    c=g.c; c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    for a_,b_,l in ((-150,-1,90),(-60,1,70),(70,-1,105),(150,-1,60)): g.line([(a_,0),(a_+l*.55,b_*l)],13,'#4a3424'); g.line([(a_+l*.3,b_*l*.55),(a_+l*.75,b_*l*.62)],7,'#4a3424')
    g.line([(-235,0),(235,0)],50,'#5b4130'); g.line([(-220,-12),(220,-12)],8,'#7a5a42'); g.circ(235,0,24,'#b08a62'); g.circ(235,0,13,'#8d6a48'); c.restore()
def rock(t,k=1.):
    """irregular pitching: slow roll, fast slap, no obvious loop"""
    return k*(.62*math.sin(3.3*t)+.34*math.sin(5.9*t+1.1)+.2*math.sin(9.7*t+.4))
def wetcar(g,x,y,L,t,tilt,yaw,color,spin=0,**kw):
    """car that turns in the current: side view narrows, then the tail swings round"""
    from hwy import rearcar
    c=g.c; hgt=.17*L; cs,sn=math.cos(spin),math.sin(spin)
    c.save(); c.translate(x,y-hgt); c.rotate(tilt)
    if abs(cs)>.42: c.scale(yaw*abs(cs),1); car(g,0,hgt,L,color,face=1 if cs>0 else -1,**kw)
    else: rearcar(g,0,hgt,L*.44*(.82+.18*abs(sn)),body=color,brake=0,t=t)
    c.restore()
def F1(g,t,d):
    deckbg(g,t,y1=815); g.img(treeline(792,14,46,'#26343a',6),0,0)
    ground(g,790,'#3d6a4a','#264535')
    for i in range(12): pine(g,i*175+40*(i%3),812,1.1+.25*(i%3),'#1e4335',4)
    house(g,1530,830,300,170,'#c8d4e4','#2c3d63')
    g.rect(0,850,W,230,'#3a3f4c'); g.rect(0,850,W,6,'#6a7080')
    for x in range(-60,W,190): g.rect(x,935,100,9,'#f4d35e',.8)
    TS=4.75; k=t-TS; fall=0 if k<0 else 1.22*ss(k,0,.7)+.05*math.sin(k*7)*math.exp(-k)      # the sign gets flattened
    g.c.save(); g.c.translate(1240,880); g.c.rotate(fall); g.rect(-6,-240,12,215,'#8b94a4'); g.c.save(); g.c.translate(0,-230); g.c.rotate(math.pi/4); g.rect(-62,-62,124,124,AMBER,1,12); g.c.restore(); g.text('!',0,-194,100,NAVY,1,.5); g.c.restore()
    lev=lerp(1000,905,ss(t,.4,2.9)); lev=lerp(lev,806,ss(t,2.9,6.8)); f=ss(t,2.75,3.5); q=max(0,t-2.9)
    x=lerp(-420,800,1-(1-cl(t/2.9))**1.7)+34*q+13*q*q; jolt=math.exp(-max(0,k)*3.2)*math.sin(k*19) if k>0 else 0
    sink=lerp(50,92,ss(t,3.6,7.6)); yb=lerp(1000,lev+sink,f)+f*(24*rock(t*.93+.7))-20*abs(jolt)
    tilt=f*(.09+.05*ss(t,4.4,7.5)+.16*rock(t))+.16*jolt; yaw=1-f*(.13+.13*math.sin(t*1.9+.6))
    on=t<4.9 or (t<6.0 and math.sin(t*37)+math.sin(t*23)>.2)
    wetcar(g,x,yb,620,t,tilt,yaw,'#e2492f',rot=x/47*(1-f)+t*5*f,lights=on,brake=2.3<t and on,panic=t if t>3.2 else None)
    steam(g,x+215,yb-150,t,4.2)
    water(g,lev,t,amp=9+9*f,sp=2.2+2.6*f,c1='#a98a5c',c2='#4e3d27',a=.86,flow=16+int(16*f))
    surge(g,x-300*yaw,x+300*yaw,lev,t,82*f)
    burst(g,x+250,lev,t,1.55,46,3,1.25); burst(g,x+270,lev,t,2.15,40,5,1.); burst(g,x-250,lev,t,3.15,44,8,1.15); burst(g,1180,lev-10,t,TS,56,11,1.3); burst(g,x-290,lev,t,5.75,46,13,1.25); burst(g,x+240,lev,t,6.5,40,17,1.05)
    for i in range(6):
        X=(i*410+t*r_flow(i))%2300-190; g.c.save(); g.c.translate(X,lev+70+i*24+8*math.sin(t*4+i)); g.c.rotate(.2*math.sin(t*3+i)); g.rect(-52,-8,104,16,'#4a3424',.95,7); g.c.restore()
    rain2(g,t,340,.16,a=.4)
def r_flow(i): return 330+(i*97)%190
FT=74; FLR=1010; XE=1470
def F2(g,t,d):
    deckbg(g,t*.7,y1=885,flip=True); g.img(treeline(862,12,44,'#26343a',9),0,0); ground(g,860,'#3d6a4a','#264535'); g.rect(0,FLR-40,XE,H,'#3a3f4c')
    g.poly([(XE,FLR-40),(XE+26,FLR-22),(XE+12,FLR),(XE+44,FLR+30),(XE+30,H),(W,H),(W,FLR-40)],'#1d150d')
    rain2(g,t,200,.14,a=.3); L=lerp(0,.5,ss(t,.4,1.8)); L=lerp(L,1,ss(t,5.9,6.9)); L=lerp(L,2,ss(t,9.2,10.2)); lev=FLR-L*FT
    if t<6.6:
        q=t-2.7
        if q<0: person(g,1010+math.sin(t*2)*3,FLR,5.7*FT,shirt='#1974ff',arms=((.5+.12*math.sin(t*5),.4),(-.5,-.3)) if t>1.4 else None,rot=.03*math.sin(t*6)*ss(t,1.2,2))
        else:
            r_=-1.42*ss(q,0,.75); X=1010+max(0,q-.25)**1.5*330; person(g,X,FLR-8+20*ss(q,0,.7),5.7*FT,shirt='#1974ff',rot=r_,arms=((1.5+math.sin(t*9)*.5,.3),(-1.3+math.sin(t*8)*.4,-.4)))
    SG=[]
    if 5.4<t<10.2:                                   # sedan: lifts, slaps around, swings tail-first, drops off the edge of the road
        q=max(0,t-6.75); f=ss(q,0,.45); x=lerp(-700,800,out(t,5.5,1.2))+70*q+72*q**2.35; over=ss(x,1080,1620)
        spin=2.75*ss(t,7.75,9.75); y=FLR-f*FT*.5+f*20*rock(t*1.15)+over*150
        tl=f*(.05+.115*rock(t*1.1+.5))+over*.42; on=t<7.5 or (t<8.3 and math.sin(t*41)>0)
        wetcar(g,x,y,14*FT,t,tl,1-.10*f*(1+math.sin(t*2.3)),'#e2492f',spin,rot=x/84*(1-f)+t*4*f,lights=on and spin<.3,brake=6.2<t<7.4,panic=t if t>6.9 else None)
        hw=.5*14*FT*max(.42,abs(math.cos(spin))); SG.append((x-hw,x+hw,60*f*(1-.4*over))); steam(g,x+330*math.cos(spin),y-250,t,7.6)
    TH=11.35; k=t-TH
    if t>8.9:                                        # SUV: floats, a tree trunk rams it, tips nose-first off the road
        q=max(0,t-10.15); f=ss(q,0,.6); x=lerp(-800,790,out(t,9.0,1.15))+34*q+(150*max(0,k)+62*max(0,k)**2.2 if k>0 else 0); over=ss(x,1020,1560)
        jolt=math.exp(-max(0,k)*2.6)*math.sin(k*17) if k>0 else 0; y=FLR-f*FT*1.05+f*24*rock(t*.9)-26*abs(jolt)+over*150
        tl=f*(.05+.10*rock(t*.95))+.17*jolt+over*.44; on=t<11.4 or (t<12.4 and math.sin(t*39)>-.1)
        wetcar(g,x,y,15*FT,t,tl,1-.09*f*(1+math.sin(t*2.1+1)),'#1974ff',rot=x/90*(1-f)+t*3*f,suv=True,lights=on,brake=9.8<t<11.5,panic=t if t>10.4 else None)
        SG.append((x-7.3*FT,x+7.3*FT,92*f)); steam(g,x+380,y-280,t,11.6)
    water(g,lev,t,amp=4+4.5*L,sp=5.5,a=.84,c1='#a98a5c',c2='#5d4a30',flow=8+12*L)
    g.grad(XE-120,lev+14,W-XE+120,H-lev,[(0,'#2b1f12',0),(.35,'#2b1f12',.55),(1,'#2b1f12',.72)],True)
    for i in range(int(9*min(L,2))): X=XE-60+(i*83+t*420)%520; g.line([(X,lev+18+i*7%60),(X+90,lev+30+i*7%60+10*math.sin(t*6+i))],5,FOAM,.45)
    for a_,b_,h in SG: surge(g,a_,b_,lev,t,h)
    if 5.4<t<10.2: burst(g,x_at(t,0)+470,lev,t,6.15,44,3,1.2); burst(g,x_at(t,0)-420,lev,t,7.2,44,5,1.15); burst(g,x_at(t,0)+200,lev,t,8.35,46,7,1.2); burst(g,1640,lev,t,9.15,60,9,1.5)
    if t>9: burst(g,x+430,lev,t,9.65,50,21,1.3); burst(g,x-500,lev,t,TH,70,23,1.6); burst(g,x-430,lev,t,12.2,46,25,1.2); burst(g,1690,lev,t,12.9,66,27,1.6)
    if t>10.3:
        X=lerp(-420,230+34*1.2,ss(t,10.3,TH)) if k<0 else x-15*FT*.5-215+30*math.exp(-k*3); logd(g,X,lev+6+9*math.sin(t*5),.05*math.sin(t*4)+(-.28*math.exp(-k*2) if k>0 else 0),1.02)
    for i in range(int(3*L)): X=(i*517+t*560)%2300-180; g.c.save(); g.c.translate(X,lev+36+i*9+5*math.sin(t*5+i)); g.c.rotate(.2*math.sin(t*4+i)); g.rect(-40,-7,80,14,'#4a3424',.95,6); g.c.restore()
    # ruler
    px=110; top=FLR-6*FT; g.rect(px,top-10,96,FLR-top+10,WHITE,1,8); g.rect(px,lev,96,FLR-lev,'#148a4a',1,4)
    for i in range(0,13):
        y=FLR-i*FT/2; g.rect(px,y-2,54 if i%2==0 else 30,4,NAVY if y<lev else WHITE)
    g.poly([(px+104,lev),(px+140,lev-24),(px+140,lev+24)],WHITE)
    for t0,t1,s in ((1.0,6.0,'6 INCHES'),(6.6,9.4,'12 INCHES'),(10.0,99,'2 FEET')):
        if t0<t<t1+.25:
            k=pop(t,t0,.45)*(1-ss(t,t1,t1+.2)); w=560 if len(s)<9 else 610; w=440 if s=='2 FEET' else w; g.c.save(); g.c.translate(260,300); g.c.scale(max(k,.01),max(k,.01)); g.rect(0,-80,w,160,WHITE,1,18); g.rect(0,-80,20,160,'#148a4a',1,0); g.text(s,52,36,100,NAVY); g.c.restore()
def x_at(t,_): q=max(0,t-6.75); return lerp(-700,800,out(t,5.5,1.2))+70*q+72*q**2.35
def topcar(g,x,y,rot,s,color='#e2492f',brake=False,lights=True):
    g.c.save(); g.c.translate(x,y); g.c.rotate(rot); g.c.scale(s,s)   # facing right
    if lights:
        for yy in (-34,34):
            gr=cairo.LinearGradient(120,0,430,0); gr.add_color_stop_rgba(0,1,.95,.72,.5); gr.add_color_stop_rgba(1,1,.95,.72,0); g.c.new_path(); [g.c.line_to(*p) for p in ((118,yy-10),(430,yy-70),(430,yy+70),(118,yy+10))]; g.c.close_path(); g.c.set_source(gr); g.c.fill()
    for xx in (-76,76):
        for yy in (-58,46): g.rect(xx-22,yy,44,13,'#15171d',1,4)
    g.rect(-122,-56,244,112,color,1,34); g.rect(-70,-46,124,92,'#22335c',1,20); g.rect(-44,-43,70,86,mix(color,'#ffffff',.12),1,12)
    for yy in (-44,26): g.rect(108,yy,12,18,'#fff3c4',1,5); g.rect(-121,yy,10,18,'#ff3b30' if brake else '#8c1d1a',1,4)
    if brake: g.glow(-126,-35,60,'#ff3b30',.7); g.glow(-126,35,60,'#ff3b30',.7)
    g.c.restore()
def F3(g,t,d):
    g.rect(0,150,W,930,'#3d6a4a'); r=random.Random(12)
    for i in range(60): 
        x,y=r.uniform(0,W),r.uniform(160,1070)
        if abs(y-650)>220 and not 950<x<1650: g.circ(x,y,r.uniform(26,54),mix('#24513a','#2f6b4a',r.random()))
    g.rect(0,500,W,300,'#3a3f4c'); g.rect(0,512,W,8,WHITE,.8); g.rect(0,780,W,8,WHITE,.8)
    for x in range(20,W,170): g.rect(x,640,90,8,'#f4d35e'); g.rect(x,654,90,8,'#f4d35e')
    see=ss(t,5.2,6.4)-ss(t,8.6,9.3)
    X0,X1=1010,1600
    # washed out gap under the water
    def edge(x,k): return [(x+22*math.sin(y*.019+k)+8*math.sin(y*.047+k),y) for y in range(150,1091,10)]
    A,B=edge(X0+110,1),edge(X1-130,4); g.poly(A+B[::-1],'#2b1f14'); g.poly([(x+22,y) for x,y in A]+[(x-22,y) for x,y in B[::-1]],'#17100a')
    r=random.Random(4)
    if see>0:
        for i in range(12): x,y=r.uniform(X0+170,X1-190),r.uniform(500,800); g.c.save(); g.c.translate(x,y); g.c.rotate(r.uniform(0,3)); g.rect(-34,-20,68,40,'#4a4f5c',1,4); g.c.restore()
    A,B=edge(X0,0),edge(X1,2); a=1-.72*see
    g.poly(A+B[::-1],'#8f7348',a)
    for i in range(64):
        x=r.uniform(X0+40,X1-60); y=(r.uniform(0,1000)+t*r.uniform(380,560))%1040+120; L=r.uniform(50,150); g.line([(x+10*math.sin(y*.02),y),(x+10*math.sin((y+L)*.02),y+L)],5,'#cdb588',.45*(.35+.65*a))
    for E in (A,B): g.line(E,9,'#e0cda3',.8)
    # car: comes in on the right-hand lane, stops, U-turns
    if t<2.0: k=1-(1-t/2.0)**2; x,y,ro=lerp(-300,640,k),722,0; br=t>.7
    elif t<2.5: x,y,ro,br=640,722,0,True
    else:
        q=(t-2.5); br=False
        if q<1.7: th=ss(q,0,1.7)*math.pi; x,y,ro=640+math.sin(th)*140,575+math.cos(th)*0+147*(1+math.cos(th))/2,-th
        else: x,y,ro=640-(q-1.7)**1.6*420,575,-math.pi
    topcar(g,x,y,ro,1.12,brake=br)
    k=out(t,8.9,.45)
    if k>0:
        yy=lerp(-300,0,k); g.c.save(); g.c.translate(860,650+yy)
        for s in (-1,1): g.rect(-46,s*104-13,92,26,'#4c5364',1,6)
        g.rect(-24,-158,48,316,WHITE,1,8); g.c.save(); g.rpath(-24,-158,48,316,8); g.c.clip()
        for i in range(-6,8): g.poly([(-24,i*52),(24,i*52+34),(24,i*52+60),(-24,i*52+26)],'#e2492f')
        g.c.restore(); bl=.5+.5*math.sin(t*8)
        for s in (-1,1): g.circ(0,s*150,17,AMBER); g.glow(0,s*150,80,AMBER,.6*bl)
        g.c.restore(); badge(g,860,410,58,False,pop(t,9.6))
    rain(g,t,200,.1,a=.28,L=30)
def hill(x): return 1050-ss(x,420,1500)*520+10*math.sin(x*.013)
def F4(g,t,d):
    deckbg(g,t,y1=840,flip=True)
    g.c.new_path(); g.c.move_to(0,H); [g.c.line_to(x,760-ss(x,200,1900)*240+22*math.sin(x*.006)) for x in range(0,W+20,20)]; g.c.line_to(W,H); g.c.close_path(); g.col('#2c5542'); g.c.fill()
    building(g,1540,hill(1700)+6,320,230)
    lev=lerp(1020,800,ss(t,.8,8.6))
    for x,s in ((90,1.15),(330,1.0)): tree(g,x,hill(x)+8,s,6*math.sin(t*2+x),'#25583c')
    water(g,lev,t,amp=9,sp=4,a=.95,c1='#a98a5c',c2='#6b5436',flow=0,x1=1500)
    c=g.c; c.new_path(); c.move_to(0,H); [c.line_to(x,hill(x)) for x in range(0,W+20,16)]; c.line_to(W,H); c.close_path()
    gr=cairo.LinearGradient(0,520,0,H); gr.add_color_stop_rgb(0,*rgb('#4d8a5c')); gr.add_color_stop_rgb(1,*rgb('#2b5a3d')); c.set_source(gr); c.fill()
    for x in range(860,1500,64):
        if hill(x)<lev-20: g.ell(x,hill(x)+30,24,7,'#d9c49c',.55)
    for j,(lag,h,kw) in enumerate(((190,168,dict(shirt='#c94f7c',hair='#5a3417',skin='#e0ac86',long=True)),(100,116,dict(shirt='#ffb81c')),(0,186,dict(shirt='#1974ff')))):
        x=min(560+max(0,t-1.0)*148-lag+120,1480-lag*.9)
        mv=t>1.0 and x<1480-lag*.9; person(g,x,hill(x)+10,h,ph=t*9+j if mv else None,**kw)
    for k in range(5): # floating debris
        X=(k*330+t*150)%1000-60; Y=lev+10+6*math.sin(t*3+k)
        if hill(X+80)>lev+40: g.c.save(); g.c.translate(X,Y); g.c.rotate(.12*math.sin(t*2+k)); g.rect(-46,-9,92,18,'#5b4431',1,8); g.c.restore()
    badge(g,1700,330,60,True,pop(t,6.6)); rain2(g,t,280,.16,a=.36)
def F5(g,t,d):
    deckbg(g,t,y1=825,dim=(.46,.34,.27)); g.img(treeline(802,16,54,'#070d12',6),0,0); ground(g,800,'#0f2119','#0a1511')
    v=1-ss(t,3.6,4.9); cam=t*430 if t<3.6 else 3.6*430+sum(430*(1-ss(3.6+i*.05,3.6,4.9))*.05 for i in range(int((t-3.6)/.05)))
    for i in range(18): pine(g,i*290-cam*.5,825,1.2+.3*(i%3),'#0b1a18',4)
    g.rect(0,860,W,220,'#14171f'); x=-(cam%190)
    while x<W: g.rect(x,950,96,8,'#8a7a3a',.8); x+=190
    wx=3000-cam+0   # start of the water
    g.c.save(); g.c.new_path(); g.c.rectangle(max(wx,0),850,W,230); g.c.clip(); water(g,905,t,x0=int(max(wx-20,0)),x1=W+20,amp=5,sp=3,c1='#131a26',c2='#0a0e16',a=.96,line=False); g.c.restore()
    cx=560; car(g,cx,1010,560,'#1974ff',rot=cam/42,lights=True,brake=t>3.4)
    # beam lights up the water
    lx0,lx1=max(wx,cx+275),cx+275+620
    if lx1>lx0:
        g.c.save(); g.c.new_path(); [g.c.line_to(*p) for p in ((cx+275,905),(cx+275+640,830),(cx+275+640,1060),(cx+275,930))]; g.c.close_path(); g.c.clip(); g.c.new_path(); g.c.rectangle(lx0,850,lx1-lx0,230); g.c.clip()
        g.c.push_group(); water(g,905,t,x0=int(lx0)-20,x1=int(lx1)+20,amp=5,sp=3,c1='#bfa070',c2='#5a4730',a=.95,flow=8); g.c.pop_group_to_source(); m=cairo.LinearGradient(cx+275,0,cx+275+620,0); m.add_color_stop_rgba(0,1,1,1,1); m.add_color_stop_rgba(.55,1,1,1,.85); m.add_color_stop_rgba(1,1,1,1,0); g.c.mask(m); g.c.restore()
    k=pop(t,4.7)
    if k>0: badge(g,1330,640,74,False,k)
    rain2(g,t,300,.22,a=.24)
    g.grad(0,150,W,200,[(0,'#050912',.6),(1,'#050912',0)])
# ================= THUNDERSTORM
import cv2,os
_D=os.path.dirname(os.path.abspath(__file__))
@functools.lru_cache(None)
def baked(n): return np.load(os.path.join(_D,n+'.npy'),mmap_mode='r')
def lerpf(A,t,fps=10):
    f=max(0,min(t*fps,len(A)-1.001)); i=int(f); return cv2.addWeighted(np.asarray(A[i]),1-(f-i),np.asarray(A[i+1]),f-i,0)
def put(g,bgr,x,y,a=1):
    h,w=bgr.shape[:2]; b=np.dstack([bgr,np.full((h,w),255,'u1')]); s=cairo.ImageSurface.create_for_data(bytearray(b.tobytes()),cairo.FORMAT_ARGB32,w,h,w*4); g.img(s,x,y,a)
def deckbg(g,t,x=0,w=W,y0=150,y1=905,a=1,crop=(0,1),flip=False,dim=None):
    """3D storm ceiling, baked from cloud.c"""
    d=lerpf(baked('deck'),t); d=d[:,int(crop[0]*d.shape[1]):int(crop[1]*d.shape[1])]
    if flip: d=d[:,::-1]
    if dim: d=cv2.multiply(np.ascontiguousarray(d),(*dim,0))
    put(g,cv2.resize(d,(int(w),int(y1-y0)),interpolation=cv2.INTER_CUBIC),x,y0,a)
def boltr(g,x0,y0,x1,y1,seed,a=1,w=5.,fade=150):
    """branched lightning that fades in out of the cloud"""
    r=random.Random(seed); segs=[]
    def grow(p,q,w_,lv):
        P=[p,q]; d=math.dist(p,q)*.15
        for _ in range(7 if lv==0 else 5):
            Q=[P[0]]
            for m,n in zip(P,P[1:]): Q+=[((m[0]+n[0])/2+r.uniform(-d,d),(m[1]+n[1])/2+r.uniform(-d,d)*.3),n]
            P=Q; d*=.53
        segs.append((P,w_,lv))
        if lv<3:
            for _ in range((6,3,2)[lv]):
                k=r.randrange(len(P)//8,int(len(P)*.8)); L=math.dist(p,q)*r.uniform(.16,.42); an=r.choice((-1,1))*r.uniform(.45,1.05)
                grow(P[k],(P[k][0]+math.sin(an)*L,P[k][1]+math.cos(an)*L),w_*.48,lv+1)
    grow((x0,y0),(x1,y1),w,0); c=g.c; c.push_group()
    for ww,cc,aa in ((11,'#6f8fff',.05),(6,'#8fa8ff',.10),(2.8,'#c3cfff',.30),(1,'#ffffff',1)):
        for P,w_,lv in segs: g.line(P,max(w_*ww,.9),cc,aa*(1 if lv==0 else .75/lv))
    c.pop_group_to_source(); m=cairo.LinearGradient(0,y0,0,y0+fade); m.add_color_stop_rgba(0,1,1,1,0); m.add_color_stop_rgba(1,1,1,1,a); c.mask(m)
    g.glow(x1,y1,170,'#cdd8ff',.35*a)
def strobe(t,t0):
    k=t-t0
    if k<0 or k>.75: return 0
    return max(math.exp(-k*13),.75*math.exp(-(k-.2)*9) if k>=.2 else 0)
def rain2(g,t,n=260,slant=.18,a=.36,**k):
    k.pop('L',None); rain(g,t,int(n*1.5),slant,'#b9c9e6',a*.45,seed=k.pop('seed',1)+50,v=1050,L=20,**k); rain(g,t,n,slant,'#d5e1f6',a,L=52,**k)
@functools.lru_cache(None)
def treeline(y,hmin,hmax,col,seed,step=7):
    def f(g):
        r=random.Random(seed); g.rect(0,y,W,8,col); x=-20
        while x<W+20:
            env=.55+.45*math.sin(x*.0061+seed)*math.sin(x*.017+seed*2); h=lerp(hmin,hmax,env*r.uniform(.55,1.)); w=h*r.uniform(.22,.36)
            if r.random()<.6:
                P=[(x,y-h)]
                for s in (1,-1):
                    Q=[(x+s*w*(j/6)*(1 if j%2 else .62)*r.uniform(.85,1.1),y-h+h*j/6) for j in range(1,7)]; P=P+Q if s==1 else P+Q[::-1]
                g.poly(P+[(x-1,y+2)] if 0 else P,col); g.rect(x-w*.7,y-h*.18,w*1.4,h*.18+3,col)
            else:
                for _ in range(7): g.circ(x+r.uniform(-w,w)*.9,y-h*r.uniform(.35,.8),h*r.uniform(.12,.26),col)
                g.rect(x-w*.9,y-h*.4,w*1.8,h*.4+3,col)
            x+=step*r.uniform(.7,1.6)*(1+h/60)
    return layer(W,y+10,f)
def S1(g,t,d):
    yh=890; im=lerpf(baked('storm'),t); fl=sum((baked('flash')[i].astype('f4')*strobe(t,f) for i,f in enumerate((1.4,3.3,5.0)) if strobe(t,f)>.01),0)
    z=1+.05*t/d; h0=yh-150
    st=im.astype('f4'); k=np.linspace(0,1,st.shape[0],dtype='f4')[:,None]
    stops=np.array([[0,82,42,24],[.35,128,82,52],[.68,150,132,118],[.88,132,166,214],[1,120,172,236]],'f4'); sky_=np.stack([np.interp(k[:,0],stops[:,0],stops[:,c]) for c in (1,2,3)],1)[:,None,:]
    xs=np.linspace(-1,1,st.shape[1],dtype='f4')[None,:,None]; warm=1+.16*np.clip(-xs,0,1)-.20*np.clip(xs,0,1); L=sum(strobe(t,f) for f in (1.4,3.3,5.0))
    out_=sky_*warm*(1+.10*L)*(1-st[...,3:]/255)+st[...,:3]+fl; out_=np.minimum(out_,255).astype('u1')
    M=np.float32([[1.5*z,0,880*(1-z)],[0,1.5*z,h0*(1-z)]]); put(g,cv2.warpAffine(out_,M,(W,h0),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,150)
    for f,(x,xe,s) in zip((1.4,3.3,5.0),((985,1040,11),(700,640,24),(1130,1215,37))):
        a=min(1,strobe(t,f)*1.25)
        if a>.03: boltr(g,x,735,xe,yh-4,s,a,3.4,70)
    g.img(treeline(yh,8,22,'#454b5e',4,6),0,2); g.img(treeline(yh+8,16,46,'#1f2a33',9),0,4)
    g.grad(0,yh+8,W,H-yh-8,['#33422f','#1d2b22','#0e1713']); r=random.Random(3)
    for i in range(420):
        y=yh+14+(r.random()**1.7)*180; s=(y-yh)/190; x=r.uniform(0,W); q=4*math.sin(t*2.2+x*.01); g.line([(x,y),(x+q*s+r.uniform(-4,4)*s,y-6-22*s)],1+1.6*s,mix('#55633f','#16211a',r.random()),.55)
    # farmhouse and near trees
    hx,hy=1500,975; g.rect(hx+138,hy-152,20,60,'#121823'); g.rect(hx,hy-84,190,84,'#46536a'); g.rect(hx,hy-84,190,12,'#2c3648'); g.poly([(hx-16,hy-84),(hx+95,hy-150),(hx+206,hy-84)],'#161d29')
    for wx in (22,82,140): g.rect(hx+wx,hy-62,26,30,'#ffce73'); g.glow(hx+wx+13,hy-46,46,'#ffce73',.22)
    for x,s in ((60,2.5),(150,3.3),(250,2.7),(330,1.9),(1790,2.9),(1880,3.6),(1740,1.9)):
        r=random.Random(int(x)); sw=5*math.sin(t*1.7+x); h=74*s; P=[(x+sw,1000-h)]
        for sg in (1,-1):
            Q=[(x+sw*(1-j/13)+sg*h*.21*(j/13)*(1.12 if j%2 else .66)*r.uniform(.85,1.15),1000-h+h*.93*j/13) for j in range(1,14)]; P=P+Q if sg==1 else P+Q[::-1]
        g.rect(x-3*s,975,6*s,34,'#0a100e'); g.poly(P,'#0d1614')
    g.rect(0,150,W,930,'#cfdcff',.05*min(L,1))
def S2(g,t,d):
    deckbg(g,t,y1=850); fs=(1.0,3.6)
    a=bolta(t,1.0,.7)
    if a>0: boltr(g,330,190,250,850,7,a,5.5,190)
    a=bolta(t,3.6,.7)
    if a>0: boltr(g,640,180,560,850,19,a,6.5,190)
    g.img(treeline(845,10,40,'#26343a',6),0,0)
    ground(g,840,'#3f8052','#2a5c3b')
    for i in range(8): g.poly([(i*280-100,840),(i*280+40,840),(i*340-200,1080),(i*340-380,1080)],'#4a8f5e',.5)
    # thunder rings
    for f,x in ((1.0,250),(3.6,560)):
        for j in range(3):
            q=t-f-.35-j*.22
            if 0<q<1.7: g.c.new_path(); g.c.set_line_width(16*(1-q/1.7)); g.c.arc(x,840,q*800,-math.pi*.92,-.05); g.col('#ffffff',.6*(1-q/1.7)); g.c.stroke()
    # goal
    g.line([(160,985),(160,790),(470,790),(470,985)],12,WHITE); [g.line([(160+i*31,796),(160+i*31,985)],2,WHITE,.5) for i in range(1,10)]; [g.line([(160,796+i*31),(470,796+i*31)],2,WHITE,.5) for i in range(1,7)]
    building(g,1430,960,420,330); dx=1430+140+70
    ball=lerp(760,690,1); g.circ(720,1000,22,WHITE); g.circ(720,1000,8,NAVY)
    for j,(x0,h,kw) in enumerate(((620,168,dict(shirt='#d92332',hair='#5a3417',skin='#e0ac86',long=True)),(850,176,dict(shirt='#d92332',skin='#8a5a3a')),(1000,190,dict(shirt='#1974ff')))):
        q=t-2.2-j*.12; x=x0+max(0,q)*290
        if x<dx: person(g,x,1000-lerp(0,40,cl((x-1300)/300)),h,ph=t*13+j if q>0 else None,face=1 if q>0 else -1,**kw)
    flash(g,t,1.0,.3); flash(g,t,3.6,.3); rain2(g,t,int(240*ss(t,2.0,5)),.2,a=.36)
def S3(g,t,d):
    g.rect(0,150,W,930,GRAY); f=6.3
    for i,t0 in enumerate((.3,2.0,5.0)):
        k=out(t,t0,.55)
        if k<=0: continue
        x=50+i*615; g.c.save(); g.c.translate(0,(1-k)*170); g.rect(x+6,212,590,830,NAVY,.1,26); g.rect(x,200,590,830,WHITE,1,26); g.c.save(); g.rpath(x+14,214,562,802,18); g.c.clip()
        deckbg(g,t,x=x,w=591,y0=205,y1=815,crop=(.02+.3*i,.40+.3*i)); g.c.save(); g.c.new_path(); g.c.rectangle(x,150,590,900); g.c.clip(); g.img(treeline(806,8,34,'#26343a',6+i),0,0); g.c.restore(); g.grad(x,800,590,230,['#3f8052','#2a5c3b'])
        if i==0: building(g,x+85,850,420,380); 
        if i==1: g.rect(x,850,590,120,'#3a3f4c'); car(g,x+295,925,500,'#1974ff')
        if i==2:
            tree(g,x+300,880,2.35,6*math.sin(t*2),'#25583c')
            a=bolta(t,f,.9)
            if a>0: boltr(g,x+370,205,x+305,545,13,a,5.5,60)
            if t>f: g.glow(x+300,560,230,'#ffb347',.75*math.exp(-(t-f)*.8)); 
            person(g,x+190 if t<f-.7 else x+190-(t-f+.7)*330,900,170,shirt='#ffb81c',ph=None if t<f-.7 else t*14,face=1 if t<f-.7 else -1)
        rain2(g,t,90,.15,a=.4,x0=x,x1=x+590,y0=214,y1=1030,seed=i); g.c.restore(); badge(g,x+500,300,56,i<2,pop(t,t0+.9 if i<2 else 6.0)); g.c.restore()
def S4(g,t,d):
    clr=ss(t,2.2,6.2); g.img(sky('#2b7de0','#7fb8f2','#dcecf8'),0,0)
    if clr>0: sx,sy=1560,lerp(760,330,clr); g.glow(sx,sy,380,'#fff0b0',.9*clr); g.circ(sx,sy,92,'#ffd64a',clr)
    if clr<1: deckbg(g,t,y1=900,a=1-clr,flip=True)
    a=bolta(t,1.3,.6)
    if a>0: boltr(g,500,190,440,890,7,a,5.5,190)
    g.img(treeline(884,10,44,mix('#26343a','#3c7a58',clr) if clr in (0,1) else mix('#26343a','#3c7a58',round(clr*12)/12),6),0,0)
    ground(g,880,mix('#2f6045','#4fa868',clr),'#2a5c3b'); house(g,120,960,330,190,'#e6ecf5','#33466f'); tree(g,560,960,.95,5*math.sin(t*2),mix('#25583c','#2f7a4f',clr))
    rain2(g,t,int(240*(1-ss(t,1.8,3.6))),.2,a=.36)
    R=300; cx,cy=1010,610; n=lerp(30,26.6,cl((t-.2)/1.1)) if t<1.3 else 30 if t<2.0 else 30*(1-ss(t,2.0,6.2)*1)
    if t>=2: n=30*(1-cl((t-2.0)/4.1))
    g.circ(cx,cy,R+34,NAVY,.25); g.circ(cx,cy,R+22,WHITE); g.circ(cx,cy,R,GRAY)
    g.c.new_path(); g.c.move_to(cx,cy); g.c.arc(cx,cy,R-12,-math.pi/2,-math.pi/2+2*math.pi*max(n/30,.0001)); g.c.close_path(); g.col(BLUE if n>.4 else GOOD); g.c.fill()
    g.circ(cx,cy,R*.66,WHITE)
    for i in range(30): a_=i*math.pi/15; r1=R+2; r0=R-(24 if i%5==0 else 12); g.line([(cx+math.cos(a_)*r0,cy+math.sin(a_)*r0),(cx+math.cos(a_)*(r1-6),cy+math.sin(a_)*(r1-6))],5,WHITE)
    p=1+.12*math.exp(-(t-1.3)*6) if t>=1.3 else 1
    if n>.4: g.text(str(math.ceil(n-.001)),cx,cy+48,190*p,NAVY,1,.5); g.text('MIN',cx,cy+112,52,BLUE,1,.5)
    else: badge(g,cx,cy,150,True,pop(t,6.05))
    flash(g,t,1.3,.35)
# hail hits: time, x, y of the first impact, sideways speed after it, kind
HAIL=[(5.35,1035,1000,60,'g'),(5.75,1330,498,-250,'r'),(6.3,1865,1010,-70,'g'),(6.75,1345,600,-210,'w'),(7.25,1640,772,230,'h'),(7.7,1560,580,240,'w'),(8.1,1050,1015,50,'g'),(8.55,1450,632,-190,'w'),(9.05,1500,498,300,'r'),(9.3,1850,1000,-60,'g')]
@functools.lru_cache(None)
def hpath(i):
    """bounce each stone: first impact, then hood or road, losing energy every time"""
    t0,x,y,vx,k=HAIL[i]; R=21+i%3*3; gy=[1012,1036,1024][i%3]; vy=-(520 if k!='g' else 430); P=[]; dt=1/240; n=0; y-=R
    for s in range(int(2.6/dt)):
        P.append((x,y,s*dt)); vy+=1700*dt; x+=vx*dt; ny=y+vy*dt
        for sy,ok in ((772-R,abs(x-1442)<352),(gy-R,True)):
            if vy>0 and y<=sy<ny and ok: ny=sy; vy=-vy*.52; vx*=.86; n+=1; vy=0 if abs(vy)<60 else vy
        y=min(ny,gy-R)
    return P,R
def crackweb(g,x,y,k,seed,size):
    r=random.Random(seed); n=13; an=[2*math.pi*(i+r.uniform(-.3,.3))/n for i in range(n)]; ln=[size*r.uniform(.65,1.15)*k for _ in an]; jit=[r.uniform(-.09,.09) for _ in an]
    pt=lambda i,f:(x+math.cos(an[i%n]+jit[i%n]*f*2)*ln[i%n]*f,y+math.sin(an[i%n]+jit[i%n]*f*2)*ln[i%n]*f*.85)
    for i in range(n): g.line([(x,y),pt(i,.35),pt(i,.7),pt(i,1)],3.4,WHITE,.95)
    for f in (.16,.34,.56,.8): g.line([pt(i,f*(1+.12*((i*7)%3-1))) for i in range(n+1)],2.4,WHITE,.8)
    g.circ(x,y,9*k,WHITE,.9)
def hailcar(g,t):
    cx=1442; red='#e2492f'; dk=mix(red,'#000000',.25); c=g.c
    hits=[h for h in HAIL if h[4]!='g' and t>=h[0]]; jolt=sum(7*math.exp(-(t-h[0])*11)*math.cos((t-h[0])*42) for h in hits)
    g.ell(cx,1034,440,20,'#000000',.3)
    for s in (-1,1): g.rect(cx+s*300-50,900,100,134,'#15171d',1,22)
    c.save(); c.translate(0,jolt); P=lambda *q:[(cx+a,b) for a,b in q]
    def shape(p,col,w=26): c.new_path(); [c.line_to(*q) for q in p]; c.close_path(); g.col(col); c.fill_preserve(); c.set_line_width(w); c.stroke()
    shape(P((-196,512),(196,512),(300,700),(-300,700)),red,30)                                  # cabin
    for s in (-1,1): g.line([(cx+s*300,680),(cx+s*352,668)],14,dk); g.rect(cx+s*376-34,640,68,46,red,1,16)   # mirrors
    glass=P((-184,524),(184,524),(276,692),(-276,692)); c.new_path(); [c.line_to(*q) for q in glass]; c.close_path()
    gr=cairo.LinearGradient(0,524,0,692); gr.add_color_stop_rgb(0,*rgb('#7f9cc0')); gr.add_color_stop_rgb(1,*rgb('#bcd6f2')); c.set_source(gr); c.fill()
    c.save(); c.new_path(); [c.line_to(*q) for q in glass]; c.close_path(); c.clip()
    for s in (-1,1): g.rect(cx+s*118-52,606,104,120,'#3a4c70',.75,26); g.rect(cx+s*118-28,572,56,44,'#3a4c70',.75,14)
    g.poly(P((-120,520),(-60,520),(-150,700),(-215,700)),WHITE,.16)
    ws=[h for h in HAIL if h[4]=='w']; third=ws[2][0]
    for i,(h,size) in enumerate(zip(ws,(105,165,330))):
        if t>=h[0]: crackweb(g,h[1],h[2],out(t,h[0],.22),5+i,size)
    if t>=third:                                                                                # the glass gives way
        k=out(t,third,.18); r=random.Random(2); H_=[(1450+math.cos(a*.524)*92*k*r.uniform(.7,1.2),628+math.sin(a*.524)*54*k*r.uniform(.7,1.2)) for a in range(12)]
        g.poly(H_,'#101a30'); g.line(H_+H_[:1],5,WHITE,.95)
    c.restore()
    shape(P((-316,722),(316,722),(368,800),(-368,800)),mix(red,'#ffffff',.08),30)                 # hood
    g.line(P((-150,722),(-190,808)),5,dk); g.line(P((150,722),(190,808)),5,dk)
    g.rect(cx-392,796,784,164,red,1,44); g.rect(cx-392,908,784,64,dk,1,28)
    g.rect(cx-170,832,340,62,'#22283a',1,16); [g.rect(cx-150,846+j*17,300,5,'#5b6474') for j in range(3)]
    for s in (-1,1): g.rect(cx+s*285-76,824,152,68,'#fff3c4',1,28); g.rect(cx+s*285-60,836,120,26,WHITE,.8,13); g.rect(cx+s*300-34,926,68,22,AMBER,1,10)
    c.restore()
    if t>=third and t-third<1.5:                                                                 # shards
        r=random.Random(6); q=t-third
        for j in range(24):
            vx,vy=r.uniform(-420,420),r.uniform(-560,-80); X=1450+vx*q; Y=630+vy*q+850*q*q
            if Y<1050: c.save(); c.translate(X,Y); c.rotate(q*r.uniform(-9,9)); s=r.uniform(8,20); g.poly([(-s,-s*.4),(s,-s*.2),(s*.1,s*.8)],'#dcebfa',.95); c.restore()
    for i,h in enumerate(HAIL):
        q=t-h[0]; path,R=hpath(i)
        if q<-.42 or q>=2.55: continue
        if q<0: X,Y=h[1]-h[3]*.25*q*0+q*-60*-1,h[2]-R+q*1700; a=1
        else: X,Y,_=path[int(q*240)]; a=1-ss(q,2.2,2.55)
        if q<0: g.line([(X,Y-90),(X,Y-24)],R*.9,WHITE,.22)
        if 0<=q<.22: c.new_path(); c.arc(h[1],h[2],20+q*260,0,7); g.col(WHITE,.7*(1-q/.22)); c.set_line_width(6); c.stroke()
        g.circ(X,Y,R,'#c9dcf0',a); g.circ(X-R*.12,Y-R*.12,R*.78,'#e4effa',a); g.circ(X-R*.3,Y-R*.32,R*.36,WHITE,a)
    k=pop(t,5.2)                                                                                 # label and size comparison
    if k>0:
        c.save(); c.translate(1442,300); c.scale(max(k,.01),max(k,.01)); g.rect(-440,-80,880,160,WHITE,1,18); g.rect(-440,-80,20,160,AMBER); g.text('1+ INCH',-388,36,100,NAVY)
        g.circ(140,0,60,'#9aa3b2'); [g.line([(140+math.cos(a_*.13)*55,math.sin(a_*.13)*55),(140+math.cos(a_*.13)*60,math.sin(a_*.13)*60)],2.5,'#6b7488') for a_ in range(48)]; g.circ(140,0,51,'#c3cad6'); g.text('25¢',140,15,40,'#5b6474',1,.5)
        g.text('=',242,24,66,NAVY,1,.5); g.circ(344,0,61,'#c9dcf0'); g.circ(337,-7,46,'#e4effa'); g.circ(328,-17,22,WHITE); c.restore()
def S5(g,t,d):
    deckbg(g,t,y1=895,flip=True); g.img(treeline(884,10,38,'#243036',8),0,0); ground(g,880,'#3b6f4c','#254a36')
    gust=.62+.38*math.sin(t*2.3)*math.sin(t*1.1+1); gust=cl(gust,.35,1)*ss(t,.3,1.6)
    # wind, full width until the hail half slides in
    k=out(t,4.6,.6); wr=lerp(W+20,964,k); g.c.save(); g.c.new_path(); g.c.rectangle(0,150,wr,930); g.c.clip()
    if k<1: tree(g,1230,945,1.5,95*gust+8*math.sin(t*14+2),'#2a6343'); house(g,1420,930,300,175,'#dfe6f1','#33466f'); tree(g,1800,940,1.2,85*gust+8*math.sin(t*13+3),'#25583c')
    house(g,60,930,300,175,'#c8d4e4','#2c3d63'); tree(g,520,945,1.75,95*gust+8*math.sin(t*14),'#2a6343'); tree(g,830,935,1.1,80*gust+8*math.sin(t*13+1),'#25583c')
    r=random.Random(9)
    for i in range(30):
        y=r.uniform(430,960); L=r.uniform(140,330); x=(r.uniform(0,2300)+t*r.uniform(1100,1700))%2300-350; g.line([(x,y),(x+L,y+6*math.sin(t*5+i))],5,WHITE,.35)
    for i in range(50):
        x=(r.uniform(0,2100)+t*r.uniform(700,1200))%2100-80; y=r.uniform(480,960)+22*math.sin(t*5+i); g.c.save(); g.c.translate(x,y); g.c.rotate(t*8+i); g.ell(0,0,12,6,'#7fae5e' if i%2 else '#5b4431'); g.c.restore()
    x=(t*520)%2200-200; g.c.save(); g.c.translate(x,900-abs(math.sin(t*4))*90); g.c.rotate(t*6); g.rect(-34,-44,68,88,'#4c5364',1,8); g.rect(-40,-52,80,14,'#6b7488',1,5); g.c.restore()
    rain2(g,t,280,.8,a=.34); g.c.restore()
    # RIGHT: hail
    if k>0:
        x0=lerp(W+20,964,k); g.c.save(); g.c.new_path(); g.c.rectangle(x0,150,W-x0,930); g.c.clip(); g.c.translate(x0-964,0)
        deckbg(g,t,x=960,w=960,y1=895,crop=(.0,.5)); g.c.save(); g.c.new_path(); g.c.rectangle(964,150,W,H); g.c.clip(); g.img(treeline(884,10,38,'#243036',12),0,0); g.c.restore(); ground(g,880,'#3b6f4c','#254a36'); g.rect(964,930,W,H,'#3a3f4c')
        hailcar(g,t)
        g.c.restore(); g.rect(x0-8,150,16,930,WHITE)
    for tt,x,s in ((1.6,478,'58+ MPH'),):
        kk=pop(t,tt)
        if kk>0: g.c.save(); g.c.translate(x,300); g.c.scale(max(kk,.01),max(kk,.01)); g.rect(-280,-80,560,160,WHITE,1,18); g.rect(-280,-80,20,160,AMBER); g.text(s,10,36,100,NAVY,1,.5); g.c.restore()
def S6(g,t,d):
    deckbg(g,t,y1=1000); a=bolta(t,.9,.6)
    if a>0: boltr(g,190,180,130,985,7,a,5.5,190)
    g.img(treeline(988,14,60,'#243036',6),0,0); rain2(g,t,320,.4,a=.36)
    ground(g,985,'#3b6f4c','#254a36'); X,Y=340,330; hi=ss(t,2.4,3.2); cut_house(g,X,Y,t,hi,dark=.5*ss(t,2.8,3.6),crack=4.1)
    for j,(x0,x1,h,kw) in enumerate(((1130,745,196,dict(shirt='#1974ff')),(1060,560,176,dict(shirt='#c94f7c',hair='#5a3417',skin='#e0ac86',long=True)))):
        q=max(0,t-1.3-j*.15); x=max(X+x0-q*250-0,X+x1-60*0); mv=q>0 and x>X+x1
        person(g,x,Y+625,h,ph=t*10+j if mv else None,face=1 if q==0 else -1 if mv or j==0 else 1,**kw)
    badge(g,X+430+372,Y+325,44,True,pop(t,3.4)); flash(g,t,.9,.3)
V={'tornado':dict(title='TORNADO SAFETY',end=['TAKE SHELTER','RIGHT AWAY'],endat=5.6,sc=[(T1,7,''),(T2,10,'LOWEST FLOOR, INSIDE ROOM'),(T3,9,'COVER YOUR HEAD'),(T4,10,'LEAVE MOBILE HOMES EARLY'),(T5,11,'FIND STURDY SHELTER'),(T6,9,'HAVE MULTIPLE ALERTS')]),
 'flood':dict(title='FLOOD SAFETY',end=['TURN AROUND,',"DON'T DROWN"],endat=6.6,sc=[(F1,8,''),(F2,14,"IT DOESN'T TAKE MUCH"),(F3,12,"TURN AROUND, DON'T DROWN"),(F4,9,'GET TO HIGHER GROUND'),(F5,10,'HARDER TO SEE AT NIGHT')]),
 'storm':dict(title='THUNDERSTORM SAFETY',end=['WHEN THUNDER ROARS,','GO INDOORS'],endat=5.7,sc=[(S1,7,''),(S2,7,'HEAR THUNDER? GO INDOORS'),(S3,9,'GET INSIDE'),(S4,7,'WAIT 30 MINUTES'),(S5,10,'SEVERE THUNDERSTORM WARNING'),(S6,9,'AWAY FROM WINDOWS')])}
def frame(surf,kind,i,t):
    v=V[kind]; fn,d,title=v['sc'][i]; g=G(surf); g.c.save(); fn(g,t,d); g.c.restore(); hd=Hdr(kind); last=i==len(v['sc'])-1
    if i==0:
        k=out(t,.1,.7); q=ss(t,d-1.1,d-.35) if kind!='storm' else ss(t,2.5,3.5); h=lerp(330,150,q)
        g.c.save(); g.c.translate(0,-(1-k)*340); g.grad(0,0,W,h,[hd.a,hd.b],True); g.rect(0,h-9,W,9,hd.l)
        sz=lerp(118 if kind!='storm' else 104,74,q); kk=out(t,.5,.6)*(1-ss(t,d-.3,d-.05)); g.text(v['title'],52-(1-out(t,.5,.6))*200,(h-9)/2+sz*.355,sz,WHITE,kk)
        lw=int(lerp(330,186,q))//2*2; im=logo(lw); g.img(im,W-lw-34,(h-9-im.get_height())/2); g.c.restore()
        wipe(g,kind,max(t,.31),d)
    else:
        wipe(g,kind,t if not(last and t>1) else 1,d); hd.draw(g,150,title,t,show=1-ss(t,d-.3,d-.05) if not last else 1-ss(t,v['endat'],v['endat']+.25))
        if last: endcard(g,kind,t,v['endat'],v['end'])
