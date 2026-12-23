"""Films the explainers. Created by Ricky Matthews for the Carolina Weather Group
   python film.py shear|form OUT.mp4           full film (two processes)
   python film.py shear|form still T out.jpg   one frame"""
import sys,os,subprocess,importlib,time
from multiprocessing import Pool
from kit import *
XF=.6
def frame(m,t):
    def one(t):
        b=np.zeros((H,W,4),np.uint8);s=cairo.ImageSurface.create_for_data(b,cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s);m.scene(b,c,t);s.flush();return b
    b=one(t);import cv2
    for k in m.CUTS:
        if k<=t<k+XF:b=cv2.addWeighted(b,sm((t-k)/XF),one(k-1/FPS*.5),1-sm((t-k)/XF),0)
    if t>m.LOOP-XF:b=cv2.addWeighted(one(t-m.LOOP),sm((t-m.LOOP+XF)/XF),b,1-sm((t-m.LOOP+XF)/XF),0)
    b=np.ascontiguousarray(b);b[...,3]=255;s=cairo.ImageSurface.create_for_data(b,cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s)
    for a,e,n,txt,col in m.CAP:
        if a<=t<e:caption(c,n,txt,min(ramp(t,a+.15,a+.65),1-ramp(t,e-.35,e)),col)
    header(c,m.TITLE);credit(c,m.CR);s.flush();return b
def seg(j):
    n,i,a,e,out=j;m=importlib.import_module(n);import cv2;cv2.setNumThreads(1)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-threads','1','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',out+'.tmp.mp4'],stdin=subprocess.PIPE)
    for f_ in range(a,e):p.stdin.write(frame(m,f_/FPS).tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(out+'.tmp.mp4',out);print(n,i,'done',flush=True);return out
if __name__=='__main__':
    n=sys.argv[1];m=importlib.import_module(n)
    if sys.argv[2]=='still':
        import cv2;[cv2.imwrite(sys.argv[4]%i if '%' in sys.argv[4] else sys.argv[4],frame(m,float(t))[...,:3],[1,92]) for i,t in enumerate(sys.argv[3].split(','))];sys.exit()
    N=int(m.LOOP*FPS);K=300;d=f'/tmp/w/seg_{n}';os.makedirs(d,exist_ok=True)
    J=[(n,i,a,min(N,a+K),f'{d}/{i:02}.mp4') for i,a in enumerate(range(0,N,K))]
    with Pool(2) as p:p.map(seg,[j for j in J if not os.path.exists(j[4])],1)
    open(f'{d}/l.txt','w').write(''.join(f"file '{j[4]}'\n" for j in J));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{d}/l.txt','-c','copy','-movflags','+faststart',sys.argv[2]],check=True);print('wrote',sys.argv[2])
