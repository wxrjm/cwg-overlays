import subprocess,os,sys,time,base64,asyncio
from multiprocessing import Pool
from shot import serve
from playwright.sync_api import sync_playwright
J=[('slim',0,735,'slimA'),('slim',735,1470,'slimB'),('w3',0,360,'w3'),('w6',0,345,'w6'),('w2',0,285,'w2'),('w4',0,270,'w4'),('w5',0,255,'w5'),('w1',0,240,'w1'),('w0',0,150,'w0')]
def one(j):
    n,a,b,o=j; t0=time.time(); p=serve(); tmp=f'seg/tmp_{o}.mp4'
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','18','-threads','1','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',tmp],stdin=subprocess.PIPE)
    with sync_playwright() as pw:
        br=pw.chromium.launch(); g=br.new_page(); g.goto(f'http://127.0.0.1:{p}/film.html'); g.evaluate('init()')
        for f in range(a,b,6):
            for d in g.evaluate('([n,a,b])=>{const r=[];for(let f=a;f<b;f++)r.push(grab(n,f/30));return r}',[n,f,min(b,f+6)]): ff.stdin.write(base64.b64decode(d))
        br.close()
    ff.stdin.close(); assert ff.wait()==0; os.rename(tmp,f'seg/{o}.mp4'); return o,b-a,round(time.time()-t0)
if __name__=='__main__':
    os.makedirs('seg',exist_ok=True); S=sys.argv[1:]; t=time.time()
    with Pool(2) as p:
        for r in p.imap_unordered(one,[j for j in J if not S or j[3] in S]): print(*r,'| total',round(time.time()-t),flush=True)
