import numpy as np,time,sys
from sky3d import storm,ceiling
FL=[(1.4,(.02,.62,-.10)),(3.3,(-.30,.45,-.14)),(5.0,(.12,.84,-.06))]
u8=lambda a:(np.clip(a,0,1)*255+.5).astype('u1')
def tone(c): return 1-np.exp(-c*1.25)*(1-0) if 0 else np.where(c<.75,c,.75+.25*(1-np.exp(-(c-.75)/.25)))
SW,SH,U=1280,494,400; HX,HY=587,490
CW,CH=960,375
if __name__=='__main__':
    a=time.time()
    b=np.lib.format.open_memmap('storm.npy','w+','u1',(72,SH,SW,4))
    for i in range(72): o=storm(SW,SH,U,HX,HY,i/10,[[0,0,0,0]]); o[...,:3]=tone(o[...,:3]); b[i]=u8(o)[...,[2,1,0,3]]
    print('storm',time.time()-a,flush=True); f=[]
    for t,p in FL: f.append(u8((storm(SW,SH,U,HX,HY,t,[[*p,1.]])-storm(SW,SH,U,HX,HY,t,[[*p,0.]]))[...,:3])[...,::-1])
    np.save('flash.npy',np.array(f))
    c=np.lib.format.open_memmap('deck.npy','w+','u1',(102,CH,CW,3))
    for i in range(102): c[i]=u8(ceiling(CW,CH,520,CH+8,2+i/10))[...,::-1]
    print('all',time.time()-a)
