# Grade linear EXR frames into display PNGs: bloom, halation, filmic tone curve, vignette, grain.
import os, sys, glob
import cv2, numpy as np, OpenEXR

def read_exr(p):
    px = OpenEXR.File(p).channels()["RGBA"].pixels.astype(np.float32)
    return px[..., [2, 1, 0]]   # to BGR for OpenCV

def tonemap(x):
    # per-channel filmic curve (Hable-like): hot orange rolls to yellow, then white — like a real sensor
    A, B, C, D, E, F = 0.22, 0.30, 0.10, 0.20, 0.01, 0.30
    def h(v): return ((v * (A * v + C * B) + D * E) / (v * (A * v + B) + D * F)) - E / F
    W = 6.0
    return h(x) / h(np.float32(W))

def grade(img, exposure=1.0, bloom=0.55, seed=0, fade=1.0, grain=0.018, out_size=None):
    img = np.maximum(img[..., :3].astype(np.float32), 0) * exposure     # BGR linear
    h, w = img.shape[:2]
    # bloom from the bright part only, several radii
    lum = img.max(axis=2, keepdims=True)
    bright = img * np.clip((lum - 1.2) / 2.5, 0, 1)
    acc = np.zeros_like(img)
    for sig, wgt in ((w * 0.006, 0.34), (w * 0.02, 0.28), (w * 0.06, 0.22), (w * 0.16, 0.16)):
        acc += cv2.GaussianBlur(bright, (0, 0), sig) * wgt
    # halation: red-orange scatter of the hottest highlights
    hal = cv2.GaussianBlur(bright, (0, 0), w * 0.035) * np.array([0.05, 0.25, 1.0], np.float32)
    img = img + acc * bloom + hal * 0.10
    # slight chromatic softness on highlights is skipped: keep it clean
    out = tonemap(img * 1.0)
    out = np.clip(out, 0, 1) ** (1 / 2.2)
    out = np.clip(out + (out - cv2.GaussianBlur(out, (0, 0), 1.0)) * 0.30, 0, 1)   # gentle sharpen against denoiser softness
    # contrast + deep blacks
    out = np.clip((out - 0.018) / (1 - 0.018), 0, 1)
    out = out * out * (3 - 2 * out) * 0.35 + out * 0.65
    # vignette to true black at the frame edge (the page behind is black)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    vig = np.clip(1 - (r - 0.62) / 0.38, 0, 1); vig = vig * vig * (3 - 2 * vig)
    out *= vig[..., None]
    rng = np.random.default_rng(seed)
    g = rng.normal(0, grain, (h, w, 1)).astype(np.float32)
    out = out + g * (0.35 + 0.65 * (1 - out)) * vig[..., None]
    out = np.clip(out * fade, 0, 1)
    if out_size and out_size != w:
        out = cv2.resize(out, (out_size, out_size), interpolation=cv2.INTER_AREA)
    return (out * 255 + 0.5).astype(np.uint8)

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    exposure = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    os.makedirs(dst, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(src, "f*.exr"))):
        im = read_exr(p)
        if im is None: print("cannot read", p); continue
        n = int(os.path.basename(p)[1:5])
        print(os.path.basename(p), im.shape, im.dtype, "max", float(im[..., :3].max()), "mean", float(im[..., :3].mean()))
        fade = min(1.0, (n - 1) / 7.0) if "--fade" in sys.argv else 1.0
        cv2.imwrite(os.path.join(dst, "g%04d.png" % n), grade(im, exposure, seed=n, fade=fade))
