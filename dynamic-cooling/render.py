"""Films the page to MP4 (1080p30). Needs playwright, Chrome and ffmpeg.
    python render.py                       whole video, 2 workers
    python render.py still OUT_DIR 2 7 10  single moments as JPEG"""
import subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FPS, LEN, N = 30, 20, 2

def page(p):
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.on("pageerror", lambda e: print("ERR", e)); pg.on("console", lambda m: m.type == "error" and print(m.text[:400]))
    pg.goto((ROOT / "cwg-explain-dynamic-cooling.html").as_uri() + "?t=1"); pg.wait_for_function("window.ready", timeout=120000)
    return b, pg

def shot(pg, t):
    pg.evaluate("t=>seek(t)", t)
    return pg.screenshot(type="jpeg", quality=92, timeout=120000)

def part(i):
    a, z = i * FPS * LEN // N, (i + 1) * FPS * LEN // N
    out = f"/tmp/dyn{i}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-vf", "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, pg = page(p)
        for f in range(a, z):
            ff.stdin.write(shot(pg, f / FPS))
            if f % 60 == 0: print(f, flush=True)
        b.close()
    ff.stdin.close(); assert ff.wait() == 0
    return out

if __name__ == "__main__":
    if sys.argv[1:2] == ["still"]:
        with sync_playwright() as p:
            b, pg = page(p)
            for t in sys.argv[3:]:
                s = time.time(); Path(sys.argv[2], f"s{t}.jpg").write_bytes(shot(pg, float(t))); print(t, round(time.time() - s, 2))
            b.close()
    else:
        with Pool(N) as pool: parts = pool.map(part, range(N))
        Path("/tmp/dyn.txt").write_text("".join(f"file '{x}'\n" for x in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/dyn.txt", "-c", "copy", "-movflags", "+faststart", str(ROOT / "cwg-explain-dynamic-cooling.mp4")], check=True)
        print("done")
