"""Seek-render a GSAP page frame by frame with Playwright (no HyperFrames needed).
usage: python render.py OUT_DIR FPS DURATION [PAGE] [t1,t2,...]
 - full render:  python render.py work/out 30 13.4 page/index.html
 - snapshots:    python render.py work/snap 30 13.4 page/index.html 0.5,2.6,9.8
The page must expose window.__ready (Promise) and window.__render(t) (async; sets footage frame + tl.time(t)).
Then: ffmpeg -framerate 30 -i OUT_DIR/%05d.jpg -c:v libx264 -crf 16 -pix_fmt yuv420p v.mp4"""
import sys, os, asyncio
from playwright.async_api import async_playwright
OUT, FPS, DUR = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
PAGE = sys.argv[4] if len(sys.argv) > 4 else "page/index.html"
TIMES = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width":1920,"height":1080})
        errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type=="error" and errs.append(m.text))
        await pg.goto("file://"+os.path.abspath(PAGE))
        await pg.evaluate("window.__ready")
        ts = TIMES or [i/FPS for i in range(int(round(DUR*FPS)))]
        for n,t in enumerate(ts):
            await pg.evaluate(f"window.__render({t})")
            name = f"t{t:05.2f}.jpg" if TIMES else f"{n:05d}.jpg"
            await pg.screenshot(path=os.path.join(OUT,name), type="jpeg", quality=94)
            if n%60==0: print(n, flush=True)
        print("errors:", errs[:5])
        await b.close()
asyncio.run(main())
