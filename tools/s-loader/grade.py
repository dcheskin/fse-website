# Linear EXR -> display PNG: bloom, halation, filmic curve, grain.  uv run --with numpy --with opencv-python-headless --with openexr python grade.py <src dir> <dst dir>
import os, sys, glob
import cv2, numpy as np, OpenEXR
def read_exr(p): return OpenEXR.File(p).channels()["RGBA"].pixels.astype(np.float32)[..., [2, 1, 0]]
def tonemap(x):
    A, B, C, D, E, F = 0.22, 0.30, 0.10, 0.20, 0.01, 0.30
    h = lambda v: ((v * (A * v + C * B) + D * E) / (v * (A * v + B) + D * F)) - E / F
    return h(x) / h(np.float32(6.0))
def grade(img, exposure=1.0, bloom=0.28, seed=0, grain=0.014):
    img = np.maximum(img[..., :3], 0) * exposure; h, w = img.shape[:2]
    lum = img.max(axis=2, keepdims=True); bright = img * np.clip((lum - 1.2) / 2.5, 0, 1); acc = np.zeros_like(img)
    for sig, wgt in ((w * .006, .34), (w * .02, .28), (w * .06, .22), (w * .16, .16)): acc += cv2.GaussianBlur(bright, (0, 0), sig) * wgt
    hal = cv2.GaussianBlur(bright, (0, 0), w * .035) * np.array([.05, .25, 1.0], np.float32)
    out = np.clip(tonemap(img + acc * bloom + hal * .10), 0, 1) ** (1 / 2.2)
    out = np.clip(out + (out - cv2.GaussianBlur(out, (0, 0), 1.0)) * .30, 0, 1)
    out = np.clip((out - .012) / (1 - .012), 0, 1); out = out * out * (3 - 2 * out) * .35 + out * .65
    g = np.random.default_rng(seed).normal(0, grain, (h, w, 1)).astype(np.float32)
    return (np.clip(out + g * (.35 + .65 * (1 - out)), 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
    for k, p in enumerate(sorted(glob.glob(os.path.join(src, "s*.exr")))):
        im = read_exr(p); print(os.path.basename(p), "max", float(im.max()), "mean", float(im.mean()))
        cv2.imwrite(os.path.join(dst, os.path.basename(p)[:-4] + ".png"), grade(im, seed=k))
