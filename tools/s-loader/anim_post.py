# Clip finishing in the "Coin Flip" manner: tracking boxes that follow the part, thermal / X-ray / ASCII passes, glitch cuts, one inverted flash.
# uv run --with numpy --with opencv-python-headless --with openexr --with pillow python anim_post.py <exr dir> <out dir>
import sys, os, json, glob, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import read_exr, grade
SRC, DST = sys.argv[1], sys.argv[2]; os.makedirs(DST, exist_ok=True)
TR = json.load(open(os.path.join(SRC, "tracks.json"))); FPS = 30; CUT1, CUT2 = 1.45, 2.85
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SEG = [dict(label="ROTOR-0410", sub="CARBON-CERAMIC · 410 MM · 72 VANES", tags=["PLATE", "VANE", "BOBBIN", "HUB"]),
       dict(label="EXHAUST-TI", sub="TITANIUM · 73 MM · PIE-CUT", tags=["LIP", "ROLL", "WELD", "PIPE"]),
       dict(label="S-0001", sub="FSE LA · IRVINE CA", tags=["TRACE", "FILL", "ORIGIN"])]
WHITE = (236, 239, 243)

def in_any(t, spans): return any(a <= t < b for a, b in spans)
THERMAL = [(.62, .80), (.90, .97), (1.95, 2.18)]
ASCII = [(1.06, 1.20), (2.98, 3.08)]
XRAY = [(2.36, 2.52), (.30, .37)]
INVERT = [(CUT2 - .034, CUT2 + .066)]
def glitch_amt(t):                                  # strong at the two cuts, plus a few single-frame hits
    g = max(0, 1 - abs(t - CUT1) / .13, 1 - abs(t - CUT2) / .13)
    for h in (.52, 2.22, 3.55, 4.02): g = max(g, .55 if abs(t - h) < .02 else 0)
    return g

def thermal(im):
    g = cv2.GaussianBlur(im.max(2), (0, 0), 1.6); lut = cv2.applyColorMap(np.clip(g.astype(np.float32) * 1.25, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
    return (lut * (np.clip(g / 14., 0, 1)[..., None])).astype(np.uint8)
def xray(im):
    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1.2).astype(np.float32)
    e = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)); e = np.clip(e / 60., 0, 1) ** .7
    base = g / 255. * .28
    return (np.clip(np.stack([(e * 1.0 + base), (e * .86 + base * .9), (e * .30 + base * .5)], -1), 0, 1) * 255).astype(np.uint8)
_atlas = {}
def ascii_pass(im, cw=10, ch=17):
    if 'g' not in _atlas:
        f = ImageFont.truetype(MONO, 15); chars = " .:-=+*#%@"; _atlas['g'] = []
        for c in chars:
            t = Image.new('L', (cw, ch), 0); ImageDraw.Draw(t).text((1, -1), c, font=f, fill=255); _atlas['g'].append(np.array(t, np.float32) / 255.)
        _atlas['g'] = np.stack(_atlas['g'])
    h, w = im.shape[:2]; ny, nx = h // ch, w // cw
    g = cv2.resize(im.max(2), (nx, ny), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.
    idx = np.clip((g ** .7 * 9.99).astype(int), 0, 9); cells = _atlas['g'][idx]                      # ny, nx, ch, cw
    out = cells.transpose(0, 2, 1, 3).reshape(ny * ch, nx * cw) * (.45 + .55 * np.repeat(np.repeat(g, ch, 0), cw, 1) ** .5)
    full = np.zeros((h, w), np.float32); full[:ny * ch, :nx * cw] = out
    return (np.stack([full * .95, full, full * .97], -1) * 255).astype(np.uint8)
def glitch(im, amt, rng):
    out = im.copy(); h, w = im.shape[:2]
    for _ in range(int(2 + amt * 9)):
        y = int(rng.uniform(.08, .92) * h); hh = int(rng.choice((2, 4, 8, 14, 30)) * (.5 + amt)); dx = int(rng.uniform(-1, 1) * w * .16 * amt)
        out[y:y + hh] = np.roll(im[y:y + hh], dx, 1)
        if rng.random() < .6: out[y:y + hh, :, 2] = np.roll(im[y:y + hh, :, 2], dx + int(10 * amt), 1); out[y:y + hh, :, 0] = np.roll(im[y:y + hh, :, 0], dx - int(10 * amt), 1)
        if rng.random() < .22 * amt: out[y:y + max(hh // 3, 2)] = rng.choice(((240, 240, 240), (230, 200, 40), (40, 20, 230)))
    if amt > .6:                                                                                    # block displacement
        for _ in range(3):
            x, y, s = int(rng.uniform(.1, .7) * w), int(rng.uniform(.1, .7) * h), int(rng.uniform(.08, .22) * w)
            out[y:y + s, x:x + s] = np.roll(out[y:y + s, x:x + s], int(rng.uniform(-.5, .5) * s), 1)
    return out
def bbox(im, thr=22):
    m = cv2.erode((im.max(2) > thr).astype(np.uint8), np.ones((5, 5))) > 0; ys, xs = np.where(m)
    return None if len(xs) < 200 else (xs.min(), ys.min(), xs.max(), ys.max())
def hud(im, tr, f, t, dark=False):
    h, w = im.shape[:2]; k = w / 1080.; seg = SEG[tr["seg"]]; ts = t - (0, CUT1, CUT2)[tr["seg"]]
    if ts < .12 and int(ts * FPS) % 2 == 1: return im                                              # the lock flickers on
    col = (20, 20, 22, 240) if dark else (*WHITE, 235); pil = Image.fromarray(im[..., ::-1].copy()); d = ImageDraw.Draw(pil, 'RGBA')
    f1 = ImageFont.truetype(MONO, int(19 * k)); f2 = ImageFont.truetype(MONO, int(12.5 * k)); rng = np.random.default_rng(f // 3 + 7)
    bb = bbox(im if not dark else 255 - im)
    if bb is not None:
        p = int(22 * k); x0, y0, x1, y1 = max(bb[0] - p, int(26 * k)), max(bb[1] - p, int(54 * k)), min(bb[2] + p, w - int(26 * k)), min(bb[3] + p, h - int(54 * k)); c = int(26 * k)
        for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)): d.line([(x + sx * c, y), (x, y), (x, y + sy * c)], fill=col, width=max(int(2 * k), 1))
        d.text((x0, y0 - int(28 * k)), seg["label"], font=f1, fill=col); d.text((x0, y1 + int(9 * k)), seg["sub"], font=f2, fill=col[:3] + (190,))
        d.text((x1 - int(92 * k), y0 - int(22 * k)), "%04d %03d" % (x1 - x0, y1 - y0), font=f2, fill=col[:3] + (190,))
    for i, tag in enumerate(seg["tags"]):                                                          # markers ride on real points of the part
        key = "p%d" % i
        if key not in tr: continue
        x, y = tr[key][0] * w, tr[key][1] * h
        if not (20 < x < w - 150 * k and 20 < y < h - 20): continue
        b = int(6 * k); d.rectangle([x - b, y - b, x + b, y + b], outline=col, width=1); d.line([(x + b, y), (x + b + 16 * k, y - 10 * k)], fill=col, width=1)
        txt = "%s-%04d" % (tag, 6400 + (f * (7 + i * 3)) % 97 * (i + 3)); tw = d.textlength(txt, font=f2); tx, ty = x + b + 16 * k, y - 19 * k
        d.rectangle([tx, ty, tx + tw + 8 * k, ty + 17 * k], fill=(245, 245, 245, 215) if dark else (6, 6, 7, 205)); d.text((tx + 4 * k, ty + 1), txt, font=f2, fill=col)
        d.text((tx, ty + 19 * k), "%05.1f %05.1f" % (x, y), font=ImageFont.truetype(MONO, int(9.5 * k)), fill=col[:3] + (150,))
    d.line([(w / 2 - 8 * k, h / 2), (w / 2 + 8 * k, h / 2)], fill=col[:3] + (80,)); d.line([(w / 2, h / 2 - 8 * k), (w / 2, h / 2 + 8 * k)], fill=col[:3] + (80,))
    d.text((int(26 * k), h - int(30 * k)), "FSE//SCAN  %s  F%03d" % ("%02d:%02d" % (int(t), int(t % 1 * FPS)), f), font=f2, fill=col[:3] + (150,))
    return np.array(pil)[..., ::-1].copy()

frames = sorted(glob.glob(os.path.join(SRC, "a*.exr")))
for p in frames:
    f = int(os.path.basename(p)[1:5]); t = (f - 1) / FPS; tr = TR[str(f)]; rng = np.random.default_rng(f)
    im = grade(read_exr(p), seed=f, grain=.016)
    if in_any(t, THERMAL): im = thermal(im)
    elif in_any(t, XRAY): im = xray(im)
    elif in_any(t, ASCII): im = ascii_pass(im)
    inv = in_any(t, INVERT)
    if inv: im = 255 - im
    if t < 4.45: im = hud(im, tr, f, t, dark=inv)                                                   # the last beat is clean: just the S
    g = glitch_amt(t)
    if g > 0: im = glitch(im, g, rng)
    cv2.imwrite(os.path.join(DST, "f%04d.png" % f), im)
print("frames", len(frames))
