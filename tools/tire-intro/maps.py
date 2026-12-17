# Makes the two maps the scene needs: tileable asphalt (height + tint) and the raised sidewall lettering.
import sys, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from PIL import Image, ImageDraw, ImageFont
out, font = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(4)
N = 2048                                   # 1 m tile, 0.49 mm per pixel
yy, xx = np.mgrid[0:N, 0:N] / N
P = np.stack([xx.ravel(), yy.ravel()], 1)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def fnoise(beta, lo=1):                    # tileable 1/f noise, 0 mean, unit std
    f = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None]) * N
    s = np.fft.fft2(rng.normal(size=(N, N))) * np.where(f >= lo, np.maximum(f, 1.0) ** -beta, 0)
    a = np.fft.ifft2(s).real; return (a - a.mean()) / a.std()
warp = np.stack([fnoise(1.6, 30).ravel(), fnoise(1.6, 30).ravel()], 1) * .0006
def stones(n, gap):
    g = int(np.sqrt(n)); gy, gx = np.mgrid[0:g, 0:g]
    pts = (np.stack([gx.ravel(), gy.ravel()], 1) + .5 + rng.uniform(-.46, .46, (g * g, 2))) / g
    d, i = cKDTree(pts % 1, boxsize=1).query((P + warp) % 1, k=2, workers=-1)
    return ss(0, gap, d[:, 1] - d[:, 0]).reshape(N, N), i[:, 0].reshape(N, N), g * g
a, ia, na = stones(17000, .0030); b, ib, nb = stones(90000, .0012)
ha, hb = rng.uniform(.1, 1, na), rng.uniform(.2, 1, nb)
tilt = rng.normal(0, 1, (na, 2))
big = a * ha[ia]; small = b * hb[ib]
mask = ss(.15, .45, big)
h = np.maximum(big * 1.9, small * .75 + .12) + .10 * fnoise(1.1, 60) * (.4 + .6 * mask) + .35 * fnoise(1.9, 2)   # mm
h -= h.mean()
tint = np.where(big * 1.9 > small * .75 + .12, rng.uniform(.35, 1, na)[ia] ** 1.6, rng.uniform(.2, .5, nb)[ib]) * (.8 + .2 * fnoise(1.0, 80).clip(-1, 1))
np.savez_compressed(out + '/asphalt.npz', h=h.astype(np.float32))
Image.fromarray((np.clip(tint, 0, 1) * 255).astype(np.uint8)).save(out + '/asphalt_tint.png')
hh = (h - h.min()) / (h.max() - h.min()); Image.fromarray((hh * 65535).astype(np.uint16)).save(out + '/asphalt_h.png')
print('asphalt range mm', h.min(), h.max())

# sidewall: x = around the tyre (clockwise), y = bead (bottom) to shoulder (top). 63 mm tall, about 1.85 m long at mid height
W, H = 12288, 512
im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
def text(s, cx, cy, px, track, squash=1.0, fill=255):
    f = ImageFont.truetype(font, px); x = 0; pad = 40
    tw = int(sum(f.getlength(c) + track for c in s)); t = Image.new('L', (tw + pad * 2, px * 2), 0); td = ImageDraw.Draw(t)
    for c in s: td.text((pad + x, px // 4), c, font=f, fill=fill); x += f.getlength(c) + track
    bb = t.getbbox(); t = t.crop(bb); t = t.resize((int(t.width * squash), t.height), Image.LANCZOS)
    im.paste(255, (int(cx * W - t.width / 2), int(cy * H - t.height / 2)), t)
# pixel aspect: 12288 px / 1.85 m = 6.6 px/mm around; 512 / 63 mm = 8.1 px/mm radially
k = 6.6 / 8.1
for c in (.0, .5):
    text('FSE LA', (c + .25) % 1, .45, 300, 40, k * 1.25)
    text('305/30 ZR20', (c + .06), .40, 150, 10, k)
    text('MOTORSPORT', (c + .435), .40, 150, 22, k)
    text('TUBELESS  RADIAL', (c + .06), .66, 48, 8, k); text('ROTATION', (c + .435), .66, 48, 12, k)
A = np.asarray(im, np.float32) / 255
row = (np.arange(H) + .5) / H              # 0 = top = shoulder
fine = np.zeros((H, W), np.float32)
ang = np.arange(W)
rib = (.5 + .5 * np.sign(np.sin(ang * 2 * np.pi / 16)))            # fine serration band
band = ((row > .835) & (row < .93)).astype(np.float32)[:, None]
fine += band * rib[None] * .35
for r0 in (.12, .80, .955): fine += np.exp(-((row - r0) / .006) ** 2)[:, None].astype(np.float32) * .6
S = np.clip(np.maximum(A, fine), 0, 1); S = gaussian_filter1d(gaussian_filter1d(S, 1.2, axis=1, mode='wrap'), 1.2, axis=0)
Image.fromarray((S * 65535).astype(np.uint16)).save(out + '/sidewall.png')
