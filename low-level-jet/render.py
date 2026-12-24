"""python3 render.py stills 3 9 15 ... -> /tmp/llj/*.jpg ; python3 render.py film -> ../severe-explainers/cwg-low-level-jet.mp4"""
import sys, os, subprocess, pathlib, time
from multiprocessing import Pool
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent; O = pathlib.Path('/tmp/llj'); O.mkdir(exist_ok=True); FPS, N = 30, 900
def page(pw):
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page(viewport={'width': 1920, 'height': 1080})
    g.on('pageerror', lambda e: print('ERR', e)); g.goto(f'file://{R}/cwg-explain-low-level-jet-animated.html#film'); g.evaluate('document.fonts.ready.then(()=>1)'); g.wait_for_timeout(300); return b, g
def part(j):
    i, a, z = j; tmp = O / f'tmp{i}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-threads', '1', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', str(tmp)], stdin=subprocess.PIPE)
    with sync_playwright() as pw:
        b, g = page(pw)
        for f in range(a, z): g.evaluate('t=>draw(t)', f / FPS); ff.stdin.write(g.screenshot(type='jpeg', quality=92))
        b.close()
    ff.stdin.close(); assert ff.wait() == 0; os.rename(tmp, O / f'part{i}.mp4')
if sys.argv[1] == 'stills':
    with sync_playwright() as pw:
        b, g = page(pw)
        for t in sys.argv[2:]: g.evaluate('t=>draw(t)', float(t)); g.screenshot(path=str(O / f's{t}.jpg'), type='jpeg', quality=92)
        b.close()
else:
    t0 = time.time(); H = N // 2
    with Pool(2) as p: p.map(part, [(0, 0, H), (1, H, N)])
    (O / 'l.txt').write_text("file 'part0.mp4'\nfile 'part1.mp4'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', str(O / 'l.txt'), '-c', 'copy', '-movflags', '+faststart', str(R / 'severe-explainers/cwg-low-level-jet.mp4')], check=True); print('film', round(time.time() - t0), 's')
