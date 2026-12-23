# CWG Tornado Safety, real-photo edition.  python3 tornado_real.py <photo dir> [still t1 t2 ...]
import sys,os,subprocess,wave
import numpy as np, cv2
from multiprocessing import Pool
from lib import *
cv2.setNumThreads(1)
R=os.path.abspath(sys.argv[1]); OUT='CWG Tornado Safety Real.mp4'
S=[0,10,20,29,39,51,59.5]
TT=['TORNADO SAFETY','LOWEST FLOOR, INSIDE ROOM','COVER YOUR HEAD','LEAVE MOBILE HOMES EARLY','FIND STURDY SHELTER','HAVE MULTIPLE ALERTS']
XF=.4
# name, start, end, (cx,cy,zoom) from, to, (gain, saturation), credit
SH=[('chick',0,2.9,(960,850,1.03),(975,830,1.10),(1.05,1),'Jeremy Grams / NOAA SPC  |  Oklahoma, 2011'),
 ('candor',2.9,7.2,(1010,935,1.04),(1090,980,1.20),(.94,.95),'NWS Raleigh  |  Candor, NC'),
 ('kank',7.2,10,(766,585,1.27),(790,585,1.34),(1,.35),'W.G. Gorman  |  Indiana, 1963'),
 ('cfd',10,13.1,(960,800,1.03),(960,790,1.12),(.92,.92),'Algorhythms  |  Charlotte, NC'),
 ('bath1',13.1,20,(960,760,1.02),(900,800,1.16),(1,1),'Alf van Beem'),
 ('drill',20,24.6,None,None,(1,1),'NOAA'),
 ('helmet',24.6,29,(960,800,1.02),(960,820,1.14),(1,1),'Otoomet'),
 ('mh3',29,32.6,(960,640,1.02),(900,650,1.10),(.94,.95),'Michael Mancino / FEMA  |  Minnesota'),
 ('mh1',32.6,35.3,(850,440,2.24),(870,450,2.36),(.96,.95),'NWS Newport/Morehead City, NC'),
 ('jeff',35.3,39,(960,740,1.03),(1010,735,1.13),(.92,.92),'Nyttend  |  Jefferson, NC'),
 ('ohio',39,44.1,(960,560,1.0),(950,590,1.05),(1.02,1.1),'Ohio DOT traffic camera'),
 ('i75',44.1,47.6,(800,610,1.28),(740,640,1.42),(.72,.6),'Michael Rivera'),
 ('ditch2',47.6,51,(800,790,1.22),(820,800,1.36),(.8,.75),'Leonhard Lenz'),
 ('phone',51,53.4,(945,640,1.05),(955,633,1.15),(.95,1),'NeONBRAND (screen added)'),
 ('radio',53.4,55.9,(960,640,1.03),(960,560,1.14),(.95,1),'Lg q60.avi, CC BY 4.0'),
 ('chick',55.9,59.5,(960,870,1.10),(960,850,1.03),(.8,.9),'Jeremy Grams / NOAA SPC  |  Oklahoma, 2011')]
BADGE=[(11.0,13.0,True,1660,890),(14.6,19.8,True,1660,890),(36.2,38.8,True,1660,890),(45.0,47.4,False,1660,890)]
END=56.3
def grade(im,g,s):
    if s!=1: im=cv2.addWeighted(im,s,cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR),1-s,0)
    x=np.arange(256)/255; y=(x*g); y=y+.10*(y-.5)*(1-abs(2*y-1).clip(0,1))   # gentle contrast
    return cv2.LUT(im,(y.clip(0,1)*255).astype(np.uint8))
def phone(im):
    # alert card composited onto the phone's screen
    w,h=640,1128
    def f(g):
        g.grad(0,0,w,h,['#1b2333','#0b0f19']); g.rect(40,250,w-80,470,WHITE,.97,34)
        g.poly([(110,300),(150,370),(70,370)],BAD); g.text('!',110,360,52,WHITE,1,.5); g.text('ALERT',175,354,44,'#1b2333')
        g.text('TORNADO',w/2,480,92,BAD,1,.5); g.text('WARNING',w/2,570,92,BAD,1,.5); g.text('Take shelter now',w/2,655,46,'#1b2333',1,.5)
    s=layer(w,h,f); a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(h,w,4)[...,:3].copy()
    q=np.float32([[797,350],[1119,350],[1114,916],[797,914]]); M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q)
    n=cv2.warpPerspective(cv2.resize(a,(w,h)),M,(im.shape[1],im.shape[0]),flags=cv2.INTER_AREA)
    m=np.zeros(im.shape[:2],np.uint8); cv2.fillConvexPoly(m,q.astype(np.int32),255,cv2.LINE_AA); m3=cv2.merge([m]*3).astype(np.float32)/255
    return (im*(1-m3)+n*m3).astype(np.uint8)
@functools.lru_cache(None)
def src(n):
    f={'phone':'phone1'}.get(n,n); im=cv2.imread(f'{R}/{f}.jpg')
    if n=='phone': im=phone(im)
    if n=='mh1': im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.6),-.35,0)
    return im
@functools.lru_cache(None)
def gsrc(i): s=SH[i]; return grade(src(s[0]),*s[5])
@functools.lru_cache(4)
def vid(n,k,i): return grade(cv2.imread(f'{R}/{"k" if n=="kank" else "o"}_{k:04d}.jpg'),*SH[i][5])
@functools.lru_cache(None)
def drillbg():
    im=src('drill'); h,w=im.shape[:2]; z=1920/w; b=cv2.resize(im,(480,int(480*h/w))); y=(b.shape[0]-270)//2+60
    b=cv2.GaussianBlur(b[y:y+270],(0,0),9); return cv2.resize(b,(1920,1080),interpolation=cv2.INTER_CUBIC)//2
def shot(i,t):
    n,a,b,k0,k1,gr,_=SH[i]; u=(t-a+XF/2)/(b-a+XF); u=min(max(u,0),1)
    if n=='drill':
        bg=drillbg().copy(); im=src('drill'); h,w=im.shape[:2]; z=(840+30*u)/h; M=np.float32([[z,0,960-w*z/2],[0,z,617-h*z/2]])
        x0,y0,x1,y1=[int(round(v)) for v in(960-w*z/2,617-h*z/2,960+w*z/2,617+h*z/2)]
        cv2.rectangle(bg,(x0-8,y0-8),(x1+8,y1+8),(255,255,255),-1,cv2.LINE_AA)
        f=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); bg[y0:y1,x0:x1]=f[y0:y1,x0:x1]; return bg
    if n=='kank': im=vid(n,min(150,max(1,int((t-a+XF)*30)+1)),i)
    elif n=='ohio': im=vid(n,min(157,max(1,int((t-a+XF/2)*28.6)+1)),i)
    else: im=gsrc(i)
    cx,cy,z=[lerp(p,q,u) for p,q in zip(k0,k1)]; hh,ww=im.shape[:2]
    cx=min(max(cx,960/z),ww-960/z); cy=min(max(cy,465/z),hh-465/z)   # never past the photo's edge
    assert cx-960/z>-1 and cx+960/z<ww+1 and cy-465/z>-1 and cy+465/z<hh+1,(n,cx,cy,z,ww,hh)
    return cv2.warpAffine(im,np.float32([[z,0,960-cx*z],[0,z,615-cy*z]]),(W,H),flags=cv2.INTER_LINEAR if z>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
hd=Hdr('tornado')
@functools.lru_cache(None)
def vig(): return layer(W,H,lambda g:g.grad(0,900,W,180,[(0,'#000000',0),(1,'#000000',.55)]))
def frame(t):
    i=max(j for j,s in enumerate(SH) if t>=s[1]); a=shot(i,t)
    for j,o in((i-1,SH[i][1]-t),(i+1,SH[i][2]-t)):       # crossfade centred on each cut
        if 0<=j<len(SH) and abs(o)<XF/2: k=.5-abs(o)/XF; a=cv2.addWeighted(a,1-k,shot(j,t),k,0)
    buf=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA); sf=cairo.ImageSurface.create_for_data(memoryview(buf).cast('B'),cairo.FORMAT_ARGB32,W,H,W*4); g=G(sf)
    g.img(vig(),0,0)
    c=SH[i][6]; g.text(c,37,1052,25,'#000000',.6); g.text(c,36,1050,25,WHITE,.92)
    for p,q,ok,x,y in BADGE:
        if p<=t<q: badge(g,x,y,82,ok,pop(t,p)*(1-ss(t,q-.2,q)))
    n=max(j for j in range(6) if t>=S[j]); u=t-S[n]; d=S[n+1]-S[n]
    if n==0:
        k=out(t,.1,.7); q=ss(t,2.2,3.0); h=lerp(330,150,q); g.c.save(); g.c.translate(0,-(1-k)*340)
        g.grad(0,0,W,h,[hd.a,hd.b],True); g.rect(0,h-9,W,9,hd.l); sz=lerp(118,74,q); g.text(TT[0],52-(1-out(t,.4,.6))*200,(h-9)/2+sz*.355,sz,WHITE,out(t,.4,.6)*(1-ss(u,d-.3,d-.05)))
        lw=int(lerp(330,186,q))//2*2; im=logo(lw); g.img(im,W-lw-34,(h-9-im.get_height())/2); g.c.restore()
    else: hd.draw(g,150,TT[n] if t<END else 'TAKE SHELTER RIGHT AWAY',u if t<END else t-END,show=(1-ss(u,d-.3,d-.05)) if n<5 else (1-ss(t,END-.25,END-.02) if t<END else 1))
    if t>58.9: g.rect(0,0,W,H,'#000000',ss(t,58.95,59.45))
    sf.flush(); return buf
def seg(n):
    o=f'seg_{n}.mp4'; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-threads','2','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','tmp_'+o],stdin=subprocess.PIPE)
    for f in range(round(S[n]*30),round(S[n+1]*30)): p.stdin.write(frame(f/30).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+o,o); return o
def audio():   # quiet synthetic wind, rain and thunder. No alert tones: EAS/WEA tones may not be used in videos
    SR=48000; N=int(S[-1]*SR); t=np.arange(N)/SR
    def band(n,lo,hi,s):
        x=np.random.default_rng(s).standard_normal(n); F=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR); F*=1/(1+(f/hi)**4)*(1-1/(1+(f/lo)**4)); y=np.fft.irfft(F,n); return y/y.std()
    p=[0,9.6,10.6,12.8,13.6,28.6,29.6,38.6,39.4,47,48,51,56,58.6,59.5]
    wind=np.interp(t,p,[1,1,.7,.7,.3,.3,.6,.7,1,1,.7,.25,.9,.6,0]); rn=np.interp(t,p,[.3,.3,.3,.3,.1,.1,.2,.3,1,1,.5,.05,.4,.2,0]); ch=[]
    for c in(0,1):
        gust=.65+.35*np.sin(t*1.3+c*.4)*np.sin(t*.47+1); y=.022*rn*band(N,1500,7000,1+c)+.062*wind*gust*band(N,60,420,11+c)
        for m,s in enumerate((.6,7.4,39.8,56.2)):
            a=int(s*SR); L=min(N-a,int(3.6*SR)); u=np.arange(L)/SR; y[a:a+L]+=.075*band(L,35,170,50+m)*(1-np.exp(-u*18))*np.exp(-u*1.15)
        ch.append(y*np.minimum(1,t/.4)*np.clip((S[-1]-t)/.6,0,1))
    Y=np.tanh(np.stack(ch,1)); w=wave.open('bed.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y*32767).astype('<i2').tobytes()); w.close(); print('peak dB',round(20*np.log10(abs(Y).max()),1))
def frames():   # unpack the two clips into 30 fps stills the renderer reads
    for c,k in(('kank.mp4','k'),('ohio.webm','o')):
        if not os.path.exists(f'{R}/{k}_0001.jpg'): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{R}/{c}','-vf','fps=30','-q:v','2','-an',f'{R}/{k}_%04d.jpg'],check=True)
if __name__=='__main__':
    frames()
    if len(sys.argv)>2:
        for x in sys.argv[3:]: cv2.imwrite(f'still_{float(x):05.1f}.jpg',frame(float(x))[...,:3],[1,90])
    else:
        with Pool(2) as p: L=sorted(p.imap_unordered(seg,sorted(range(6),key=lambda n:S[n]-S[n+1])))
        audio(); open('l.txt','w').write(''.join(f"file '{x}'\n" for x in L))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i','l.txt','-i','bed.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',OUT],check=True)
