import subprocess,os,sys,time
from multiprocessing import Pool
from scenes import *
NAMES={'tornado':'CWG Tornado Safety','flood':'CWG Flood Safety','storm':'CWG Thunderstorm Safety'}
def one(j):
    k,i=j; d=V[k]['sc'][i][1]; out=f'seg/{k}{i}.mp4'; tmp=f'seg/tmp_{k}{i}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','18','-threads','2','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',tmp],stdin=subprocess.PIPE)
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H)
    for f in range(int(d*FPS)): frame(s,k,i,f/FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,out); return j
if __name__=='__main__':
    os.makedirs('seg',exist_ok=True); sel=sys.argv[1:]; t=time.time()
    J=[(k,i) for k in V for i in range(len(V[k]['sc'])) if not sel or f'{k}{i}' in sel]; J.sort(key=lambda j:-V[j[0]]['sc'][j[1]][1])
    with Pool(2) as p:
        for j in p.imap_unordered(one,J): print(j,round(time.time()-t),flush=True)
