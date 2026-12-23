from sky import *; from PIL import Image; import sys
U=460; HH=650
sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
os.makedirs('hi',exist_ok=True); a=time.time()
sv=lambda n,o:Image.fromarray(o).save(f'hi/{n}.webp',quality=90,method=2)
SG,SL,SX,PN=36,40,8,96
for i in range(PN):
    if os.path.exists(f'hi/p{i:02d}.webp') and i<int(sys.argv[1]): continue
    L=i/PN; g=sm(-.05,.40,L)*.97+.03; d=sm(.50,1.02,L); r=sm(.26,.42,L)*(1-sm(.68,.96,L))
    o=storm(1020,HH,U,510,HH-10,i/8,grow=g,decay=d,rain=r,**PLAIN); fade=sm(0,.05,L)*(1-sm(.93,1,L)); o[...,3]=(o[...,3]*fade).astype('u1'); sv(f'p{i:02d}',o)
print('plain',time.time()-a,flush=True)
fr=[]
for i in range(SG+SL+SX):
    g=.03+.97*sm(-.05,1,min(1,i/SG)); o=storm(1360,HH,U,465,HH-10,i/8,grow=g,rain=sm(.62,1,i/SG),**SUPER)
    if i<SG: o[...,3]=(o[...,3]*sm(0,5,i)).astype('u1'); sv(f's{i:02d}',o)
    else: fr.append(o)
for i in range(SL):
    o=fr[i]
    if i>=SL-SX: pass
    if i<SX:  # seam: fade from the frames past the end into the start
        k=(i+1)/(SX+1); x,y=fr[SL+i].astype('f4'),o.astype('f4'); al=x[...,3:]*(1-k)+y[...,3:]*k; c=(x[...,:3]*x[...,3:]*(1-k)+y[...,:3]*y[...,3:]*k)/np.maximum(al,1e-3); 
        o2=np.dstack([c,al]).clip(0,255).astype('u1'); sv(f'm{i:02d}',o2); sv(f's{SG+i:02d}',o) # s36.. = first pass, no seam
    else: sv(f'm{i:02d}',o)
print('super',time.time()-a,flush=True)
sv('layer',storm(1900,300,U,950,290,4,mode=1,rain=1,**PLAIN))
for j,(t,g) in enumerate(((2,.10),(31,.16),(57,.13))): sv(f'c{j}',storm(460,190,U,230,250,t,grow=g,rain=0,**PLAIN))
print('done',time.time()-a,flush=True)
