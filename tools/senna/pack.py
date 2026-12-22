"""Frames and paintings → the small pictures the page loads. python pack.py <frames dir> <paintings dir> [repo]"""
import sys, os, json, numpy as np; from PIL import Image
fr, bg = sys.argv[1:3]; repo = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); out = repo+"/src/assets/showcase"; os.makedirs(out+"/car", exist_ok=True)
boxes, total = {}, 0
for kind, n in (("drive", 32), ("zoom", 40)):
    for i in range(n):
        p = f"{fr}/{kind}_{i:03d}.png"; k = f"{kind[0]}{i:02d}"
        if not os.path.exists(p): continue
        im = Image.open(p).convert("RGBA"); a = np.asarray(im)[..., 3] > 3; f = 1920/im.width
        if not a.any(): boxes[k] = [0, 0, 1, 1]; continue
        ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]; x0, y0, x1, y1 = xs[0], ys[0], xs[-1]+1, ys[-1]+1; q = 74 if k in ("d31", "z00") else 66
        im.crop((x0, y0, x1, y1)).save(f"{out}/car/{k}.avif", quality=q, speed=5); boxes[k] = [round(float(v*f), 1) for v in (x0, y0, x1, y1)]; total += os.path.getsize(f"{out}/car/{k}.avif")
json.dump(boxes, open(repo+"/src/data/showcase-frames.json", "w"), separators=(",", ":")); print(len(boxes), "frames", total//1024, "KB")
if "--paint" in sys.argv or not os.path.exists(out+"/sky.avif"):
    Image.open(bg+"/sky.png").convert("RGB").save(out+"/sky.avif", quality=50, speed=4); g = Image.open(bg+"/ground.png"); g.save(out+"/ground.avif", quality=52, speed=4); print({k: os.path.getsize(f"{out}/{k}.avif")//1024 for k in ("sky", "ground")})
