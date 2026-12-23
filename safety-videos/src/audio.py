# quiet synthetic weather bed (no samples): wind, rain, water, thunder
import numpy as np, wave
from scenes import V
SR=48000
def band(n,lo,hi,seed):
    x=np.random.default_rng(seed).standard_normal(n); F=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR)
    F*=1/(1+(f/hi)**4)*(1-1/(1+(f/max(lo,1))**4)); y=np.fft.irfft(F,n); return y/y.std()
MIX={'tornado':[(.2,1,0),(.15,.7,0),(0,.45,0),(.2,.8,0),(.2,.9,0),(0,.12,0)],'flood':[(1,.15,.5),(.6,.1,1),(.5,0,.8),(.8,.15,.7),(.8,.1,.35)],'storm':[(.5,.25,0),(.6,.3,0),(.6,.15,0),(.5,.1,0),(.6,1,0),(.5,.3,0)]}
TH={'storm':[(0,1.4),(0,3.3),(0,5.0),(1,1.0),(1,3.6),(2,6.3),(3,1.3),(5,.9)]}
for k in V:
    ds=[s[1] for s in V[k]['sc']]; st=np.cumsum([0]+ds); n=int(st[-1]*SR); t=np.arange(n)/SR
    def env(c):
        pts=[];vals=[]
        for i,d in enumerate(ds): pts+=[st[i]+.3,st[i+1]-.3]; vals+=[MIX[k][i][c]]*2
        return np.interp(t,pts,vals)
    e=V[k]['endat']+st[-2]; tail=np.interp(t,[0,.5,e,e+1.2,st[-1]-.8,st[-1]],[0,1,1,.35,.35,0]); ch=[]
    for c in range(2):
        gust=.65+.35*np.sin(t*1.3+c*.4)*np.sin(t*.47+1)
        y=.020*env(0)*band(n,1500,7000,1+c)+.060*env(1)*gust*band(n,90,420,11+c)+.030*env(2)*band(n,350,1300,21+c)
        for m,(i,o) in enumerate(TH.get(k,[])):
            a=int((st[i]+o+.35)*SR); L=min(n-a,int(3.6*SR)); u=np.arange(L)/SR
            y[a:a+L]+=.075*band(L,35,170,50+m)*(1-np.exp(-u*18))*np.exp(-u*1.15)*(.7+.3*np.sin(u*9+m))
        if k=='storm':   # hail knocks, and glass on windshield hits
            from scenes import HAIL
            for m,h in enumerate(HAIL):
                a=int((st[4]+h[0])*SR); L=int(.5*SR); u=np.arange(L)/SR; w=h[4]=='w'
                y[a:a+L]+=(.05 if h[4]!='g' else .02)*band(L,160,1400,70+m)*np.exp(-u*38)
                if w: y[a:a+L]+=(.05 if m==7 else .022)*band(L,3000,9000,90+m)*np.exp(-u*(9 if m==7 else 26))
        if k=='flood':   # splashes, sign and tree-trunk impacts
            for m,(s_,o,g_) in enumerate(((0,1.55,1.),(0,2.15,.8),(0,3.15,1.),(0,4.75,1.),(0,5.75,.9),(0,6.5,.7),(1,2.75,.7),(1,6.15,1.),(1,7.2,1.),(1,8.35,.9),(1,9.15,1.2),(1,9.65,1.),(1,11.35,1.4),(1,12.2,.9),(1,12.9,1.2))):
                a=int((st[s_]+o)*SR); L=int(1.1*SR); u=np.arange(L)/SR; y[a:a+L]+=.045*g_*band(L,500,5000,120+m+c*40)*(1-np.exp(-u*45))*np.exp(-u*4.6)
                if (s_,o) in ((0,4.75),(1,11.35)): y[a:a+L]+=.065*g_*band(L,45,260,170+m)*np.exp(-u*11)
        ch.append(y*tail)
    Y=np.tanh(np.stack(ch,1)*1.0); print(k,'peak',round(20*np.log10(abs(Y).max()),1),'dB rms',round(20*np.log10(Y.std()),1))
    with wave.open(f'{k}.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y*32767).astype('<i2').tobytes())
