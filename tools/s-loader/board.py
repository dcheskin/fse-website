# Adds the scan overlays to concept 1 and writes the concept board.  uv run --with numpy --with opencv-python-headless --with pillow python board.py <graded dir>
import sys, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
SRC = sys.argv[1]; ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); OUT = os.path.join(ROOT, 'files', 's-logo-concepts', '3d'); os.makedirs(OUT, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def bbox(im, thr=26):
    m = im.max(2) > thr; m = cv2.erode(m.astype(np.uint8), np.ones((5, 5))) > 0; ys, xs = np.where(m); return xs.min(), ys.min(), xs.max(), ys.max()
def hud(im, label, sub, tags, seed):
    h, w = im.shape[:2]; x0, y0, x1, y1 = bbox(im); p = 26; x0, y0, x1, y1 = max(x0 - p, 30), max(y0 - p, 60), min(x1 + p, w - 30), min(y1 + p, h - 60)
    pil = Image.fromarray(im[..., ::-1]); d = ImageDraw.Draw(pil, 'RGBA'); f1 = ImageFont.truetype(FONT, 19); f2 = ImageFont.truetype(FONT, 13); c = 30; col = (235, 238, 242, 235)
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)): d.line([(x + sx * c, y), (x, y), (x, y + sy * c)], fill=col, width=2)
    d.text((x0, y0 - 30), label, font=f1, fill=col); d.text((x0, y1 + 10), sub, font=f2, fill=(170, 174, 180, 230))
    r = np.random.default_rng(seed)
    for t in tags:                                   # small tracking markers that sit on the part
        for _ in range(60):
            x, y = int(r.uniform(x0 + 40, x1 - 120)), int(r.uniform(y0 + 40, y1 - 40))
            if im[y, x].max() > 60: break
        d.rectangle([x - 5, y - 5, x + 5, y + 5], outline=col, width=1); d.line([(x + 5, y), (x + 22, y)], fill=col, width=1)
        tw = d.textlength(t, font=f2); d.rectangle([x + 22, y - 9, x + 30 + tw, y + 9], fill=(8, 8, 9, 200)); d.text((x + 26, y - 8), t, font=f2, fill=col)
    d.line([(w // 2 - 9, h // 2), (w // 2 + 9, h // 2)], fill=(235, 238, 242, 90)); d.line([(w // 2, h // 2 - 9), (w // 2, h // 2 + 9)], fill=(235, 238, 242, 90))
    return np.array(pil)[..., ::-1].copy()
def thermal(im, x_from):
    g = cv2.GaussianBlur(im.max(2), (0, 0), 2); t = cv2.applyColorMap(cv2.normalize(g, None, 0, 255, cv2.NORM_MINMAX), cv2.COLORMAP_INFERNO)
    t = (t * (g[..., None] > 10)).astype(np.uint8); out = im.copy(); out[:, x_from:] = t[:, x_from:]; out[:, x_from - 1:x_from + 1] = (240, 240, 240); return out
def glitch(im, seed, n=5):
    r = np.random.default_rng(seed); out = im.copy(); h, w = im.shape[:2]
    for _ in range(n):
        y = int(r.uniform(.15, .85) * h); hh = int(r.choice((3, 5, 9, 16))); dx = int(r.uniform(-60, 60)); out[y:y + hh] = np.roll(im[y:y + hh], dx, 1); out[y:y + hh, :, 2] = np.roll(im[y:y + hh, :, 2], dx + 8, 1)
    return out
L = lambda n: cv2.imread(os.path.join(SRC, "s%s.png" % n))
F = {k: L(k) for k in [a + b for a in "12345" for b in "abc"]}
F['1a'] = hud(F['1a'], "ROTOR-0410", "CARBON-CERAMIC · 410 MM · 72 VANES", ["PLATE-F", "HAT-10B", "BORE-7.5"], 1)
F['1b'] = hud(glitch(thermal(F['1b'], 640), 2, 3), "EXHAUST-TI", "GRADE 2 TITANIUM · 73 MM · THERMAL PASS", ["LIP-ROLL", "WELD-01"], 2)
F['1c'] = hud(glitch(F['1c'], 3, 2), "S-0001", "FSE LA · IRVINE CA · TRACE 86%", ["FILL-66", "HEAD"], 3)
for k, v in F.items(): cv2.imwrite(os.path.join(OUT, k + ".jpg"), v, [cv2.IMWRITE_JPEG_QUALITY, 90])
ROWS = [("01", "Scan &amp; Trace", "Closest to the Coin Flip clip. Each part is scanned (tracking boxes, thermal pass, glitch cuts); a red laser traces the S and chrome fills in behind it."),
        ("02", "Heat Line", "The rotor at full heat hands over to a white-hot point that draws the S as a steel bar; it cools from yellow to red to bare steel behind the point."),
        ("03", "Bent Pipe", "The exhaust tip pulls a pie-cut titanium pipe behind it, welded segment by segment, with real heat colours at every weld. The finished pipe is the S."),
        ("04", "Rubber", "A tyre lays the S down on asphalt as a burnout mark, tail lights glowing at the head. (Replaces the aerial track idea: at logo proportions it looked like a slot-car set.)"),
        ("05", "Machined", "A gold end mill cuts the S into a black anodised billet; chips fly, the cut shows bright aluminium.")]
css = "body{font-family:var(--font-sans,system-ui);color:var(--foreground)}h2{font-size:17px;margin:22px 0 4px}h2 b{color:#ef0000;font:600 12px var(--font-mono,monospace);letter-spacing:.08em;margin-right:8px}p{margin:0 0 8px;font-size:14px;line-height:1.45;color:var(--muted-foreground,#999)}.r{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}.r img{width:100%;display:block;border-radius:6px}"
html = "<!DOCTYPE html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>FSE S loader, 3D concepts</title><style>%s</style></head><body>" % css
for n, (num, name, txt) in enumerate(ROWS, 1):
    html += "<h2><b>%s</b>%s</h2><p>%s</p><div class=r>%s</div>" % (num, name, txt, "".join("<img src='%s/%d%s.jpg' alt='%s frame %s'>" % (OUT, n, c, name, c) for c in "abc"))
open(os.path.join(ROOT, 'files', 's-logo-concepts', 'index.html'), 'w').write(html + "</body></html>")
