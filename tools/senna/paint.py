"""Paints the dusk racetrack: builds a clean picture, then lays it down again as oil strokes.
Frame pixels = the 1920 x 1080 car frame. Canvas covers x -300..2220, y -1700..1700. Two layers: sky (opaque) and ground (from the horizon down)."""
import sys, numpy as np, cv2
D, OUT = sys.argv[1], sys.argv[2]; PART = sys.argv[3]
X0, Y0, W, H = -300, -1700, 2520, 3400; F = 2437.; HZ = 517; ZC = 1.02
rng = np.random.default_rng(3)
def fbm(w, h, sx, sy, oct_, seed, gain=.5):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.
    for k in range(oct_):
        g = r.random((int(h/sy*2**k)+4, int(w/sx*2**k)+4)).astype(np.float32); o += a*cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); a *= gain
    return (o-o.min())/(o.max()-o.min())
ramp = lambda t, ts, cs: np.stack([np.interp(t, ts, [c[i] for c in cs]) for i in range(3)], -1).astype(np.float32)
hexc = lambda s: tuple(int(s[i:i+2], 16)/255 for i in (0, 2, 4))
yy = np.arange(H)+Y0; xx = np.arange(W)+X0
if PART == "clean":     # the picture to paint from; saved, so each layer is painted in its own small process
    # ---- sky, display colours
    sky = ramp(yy, [-1700, -1150, -600, -150, 150, 380, 517], [hexc(c) for c in ("34586b", "4d7787", "7c97a0", "a9a6a4", "cda892", "e0a987", "e6ab84")])[:, None].repeat(W, 1)
    gl = np.exp(-(((xx[None]-(-200))/1500.)**2+((yy[:, None]-430)/420.)**2)); sky += gl[..., None]*np.array([.075, .02, -.03])
    def shift(b, dx, dy): return cv2.warpAffine(b, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    def clouds(sky, seed, y0, y1, sx, sy, thr, soft, lit, shade, dens):
        n = fbm(W, H, sx, sy, 8, seed, .56); wx = (fbm(W, H, 300, 220, 5, seed+1)-.5)*190; wy = (fbm(W, H, 260, 160, 5, seed+2)-.5)*90
        n = cv2.remap(n, np.float32(np.arange(W)[None]+wx), np.float32(np.arange(H)[:, None]+wy), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        band = np.clip((yy-y0)/300., 0, 1)*np.clip((y1-yy)/300., 0, 1); q = n*(.55+.45*band[:, None])-thr; m = np.clip(q/soft, 0, 1); m = m*m*(3-2*m)
        l = np.zeros((H, W), np.float32)                                          # light comes from the lower left, felt at three sizes
        for sg, sh, k in ((5, 9, 1.4), (14, 26, 2.0), (42, 70, 2.2)): b = cv2.GaussianBlur(m*np.clip(q/soft, 0, 1.6), (0, 0), sg); l += k*(b-shift(b, sh, -sh*.7))
        l = np.clip(.46+l*.62, 0, 1); l = l*l*(3-2*l); thick = np.clip(q/soft/2.2, 0, 1); l = (l*(1-.35*thick))[..., None]
        c = np.array(shade)*(1-l)+np.array(lit)*l; a = (m*dens)[..., None]; return (sky*(1-a)+c*a).astype(np.float32)
    sky = clouds(sky, 21, -2200, -900, 1000, 300, .50, .26, hexc("f3b891"), hexc("6f7c8c"), .92)
    sky = clouds(sky, 35, -1000, 330, 760, 130, .60, .22, hexc("f6ad86"), hexc("9d8a92"), .85)
    sky = clouds(sky, 52, 60, 520, 900, 46, .61, .18, hexc("fabd93"), hexc("b98f8b"), .65)
    # ---- mountains with air in front of them
    T = np.load(D+"/terrain.npy"); dp = np.load(D+"/depth.npy")
    a = np.clip(T[..., 3:4], 0, 1); rgb = T[..., :3]/np.maximum(a, 1e-3); rgb = np.clip(rgb*1.05, 0, 4); rgb = (rgb/(1+rgb*.45)); rgb = np.where(rgb < .0031, rgb*12.92, 1.055*np.power(np.maximum(rgb, 1e-6), 1/2.4)-.055)
    z = dp[..., 0]/np.maximum(dp[..., 3], 1e-3)*13000; air = np.clip(1-np.exp(-z/15500), 0, .62)[..., None]; rows = np.linspace(0, 1, 1100)[:, None, None]
    airc = np.array(hexc("9c8b93"))*(1-rows)+np.array(hexc("d3a18c"))*rows; mt = rgb*(1-air)+airc*air
    r0 = (HZ-1000)-Y0; seg = sky[r0:r0+1100]; h_ = min(1100, H-r0); sky[r0:r0+h_] = seg[:h_]*(1-a[:h_])+mt[:h_]*a[:h_]
    # ---- ground by plane geometry
    gy = np.arange(HZ+1, Y0+H); d = ZC*F/(gy-HZ+.0); G = np.zeros((len(gy), W, 3), np.float32); gxm = (xx[None]-960)*d[:, None]/F
    big = fbm(W, len(gy), 700, 60, 5, 71); fine = fbm(W, len(gy), 60, 14, 5, 72)
    asph = np.array(hexc("5d5257"))*(1+.16*(big-.5)+.10*(fine-.5))[..., None]*np.interp(d, [2, 6, 15], [.80, 1., 1.16])[:, None, None]
    rub = np.exp(-((d-8.75)/.42)**2)+np.exp(-((d-10.55)/.42)**2); asph = asph*(1-.20*rub[:, None, None]); warm = np.exp(-((xx+200)/1300.)**2)[None, :, None]*np.array([.09, .035, -.01]); asph = asph+warm
    def grass(c0, c1, s): n = fbm(W, len(gy), 90, 26, 6, s, .6)[..., None]; return np.array(hexc(c0))*(1-n)+np.array(hexc(c1))*n+warm*.7
    gnear, gfar = grass("3a4530", "87794a", 81), grass("6f6c49", "b8935f", 82)
    stripe = (np.floor(gxm/1.25) % 2)[..., None]; kerb = np.array(hexc("c22a22"))*(1-stripe)+np.array(hexc("ece3d8"))*stripe; kerb = kerb*(.93+.14*(fine[..., None]))+warm*.5
    white = np.ones(3)*np.array(hexc("e9ded3"))
    D2 = d[:, None, None]; mask = lambda a_, b_: np.clip(np.minimum((D2-a_), (b_-D2))/np.maximum(D2*D2/(ZC*F), 1e-4)+.5, 0, 1)
    G = asph.copy()          # the near side stays plain dark asphalt: the menu of the page lies on it
    for a_, b_, c in ((16.0, 16.35, white), (16.6, 18.3, kerb), (18.3, 1e6, gfar)): G = G*(1-mask(a_, b_))+c*mask(a_, b_)
    G *= np.interp(d, [2, 4.4, 6.2, 8], [.42, .60, .84, 1])[:, None, None]
    hz = np.clip(1-np.exp(-(d-40)/420), 0, .5)[:, None, None]; G = G*(1-hz)+np.array(hexc("cf9f86"))*hz
    ground = np.zeros((H, W, 4), np.float32); ground[HZ+1-Y0:, :, :3] = G; ground[HZ+1-Y0:, :, 3] = 1
    # barrier and trees standing on the far grass
    def stand(dist, h, col, prof=None):
        yb = HZ+ZC*F/dist; top = HZ-(h-ZC)*F/dist
        t = np.full(W, top) if prof is None else yb-(yb-top)*prof
        m = (np.clip(yy[:, None]-t[None]+.5, 0, 1)*np.clip(yb-yy[:, None]+.5, 0, 1))[..., None]; c = col if col.ndim == 3 else np.broadcast_to(col, (H, W, 3)); ground[..., :3] = ground[..., :3]*(1-m)+c*m; ground[..., 3:] = np.maximum(ground[..., 3:], m)
    pf = np.clip(.35+.9*fbm(W, 8, 130, 8, 6, 91, .6)[3]*np.interp(xx, [-300, 300, 900, 1300, 1800, 2220], [1.0, .75, .25, .35, .8, 1.15]), .10, 1.4); tn = fbm(W, H, 40, 30, 5, 92)[..., None]
    stand(240, 11.5, np.array(hexc("3c4038"))*(1-tn)+np.array(hexc("8c6f50"))*tn+np.array([.05, .02, 0]), pf)
    stand(70, 1.15, np.array(hexc("a99c98"))*(.9+.2*tn)); stand(70, .78, np.array(hexc("6b6167"))); stand(70, .55, np.array(hexc("b3a49d"))); stand(70, .20, np.array(hexc("55524a")))
    cv2.imwrite(OUT+"/clean.jpg", (np.clip((sky*(1-ground[..., 3:])+ground[..., :3]*ground[..., 3:]), 0, 1)[..., ::-1]*255).astype(np.uint8))
    np.save(OUT+"/c_sky.npy", sky.astype(np.float16)); np.save(OUT+"/c_ground.npy", ground[380-Y0:].astype(np.float16))
# ---- the painter
def paint(img, layers, seed, alpha=None):
    ref = np.clip(img, 0, 1).astype(np.float32); can = cv2.GaussianBlur(ref, (0, 0), 30); r = np.random.default_rng(seed); h, w = ref.shape[:2]
    for R, step, T, L, br in layers:
        b = cv2.GaussianBlur(ref, (0, 0), R*.55); g = cv2.cvtColor(cv2.GaussianBlur(ref, (0, 0), R*1.1), cv2.COLOR_RGB2GRAY); gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=5); gy_ = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=5)
        jx, jy, jj = gx*gx, gy_*gy_, gx*gy_; s = R*2.2; jx, jy, jj = [cv2.GaussianBlur(q, (0, 0), s) for q in (jx, jy, jj)]; th = .5*np.arctan2(2*jj, jx-jy)+np.pi/2     # along the edges
        co = np.hypot(jx-jy, 2*jj)/(jx+jy+1e-9); en = jx+jy; flat = np.clip(1-en/np.percentile(en, 45), 0, 1); th = np.where(flat > .5, th*0+(fbm(w, h, 700, 300, 3, seed+R)-.5)*1.6, th)
        err = np.linalg.norm(can-b, axis=2); ys, xs = np.mgrid[0:h:step, 0:w:step]; ys = np.clip(ys+r.integers(-step//2, step//2+1, ys.shape), 0, h-1).ravel(); xs = np.clip(xs+r.integers(-step//2, step//2+1, xs.shape), 0, w-1).ravel()
        k = cv2.blur(err, (step, step))[ys, xs] > T; ys, xs = ys[k], xs[k]; o = r.permutation(len(xs)); ys, xs = ys[o], xs[o]; n = len(xs); print("layer", R, n, flush=True)
        ln = (L*R*r.uniform(.6, 1.35, n)); K = 5; pts = np.zeros((n, K, 2), np.float32); col0 = b[ys, xs]
        for sg in (1, -1):
            px, py = xs.astype(float), ys.astype(float); t = th[ys, xs]; dx, dy = np.cos(t)*sg, np.sin(t)*sg
            for q in range(1, K//2+1):
                px = px+dx*ln/K; py = py+dy*ln/K; ix, iy = np.clip(px, 0, w-1).astype(int), np.clip(py, 0, h-1).astype(int); t = th[iy, ix]; nx, ny = np.cos(t), np.sin(t); f = np.sign(nx*dx+ny*dy); f[f == 0] = 1; dx, dy = .5*dx+.5*nx*f, .5*dy+.5*ny*f; pts[:, K//2+q*sg] = np.stack([px, py], 1)
        pts[:, K//2] = np.stack([xs, ys], 1); dirv = pts[:, -1]-pts[:, 0]; nn = np.stack([-dirv[:, 1], dirv[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]+1e-6
        q_ = min(1, R/14); tone = (r.normal(0, 1, (n, 1))*.015+r.normal(0, .006, (n, 3)))*q_; c0 = np.clip(col0+tone, 0, 1); off = np.linspace(-1, 1, br); wl = max(1, int(round(2*R/br*1.25)))
        bt = (r.normal(0, 1, (n, br))*.013+off[None]*.010)*q_
        for i in range(n):
            for j in range(br):
                e = pts[i]+nn[i]*off[j]*R*.86; cut = 0 if br < 4 or r.random() > .25 else 1
                c = c0[i]+bt[i, j]; cv2.polylines(can, [np.round((e[cut:K-cut] if cut else e)*16).astype(np.int32)], False, (float(c[0]), float(c[1]), float(c[2])), wl, cv2.LINE_AA, 4)
    # canvas weave and a little relief
    g = cv2.cvtColor(can, cv2.COLOR_RGB2GRAY); hp = g-cv2.GaussianBlur(g, (0, 0), 2.2); em = hp-np.roll(np.roll(hp, 1, 0), 1, 1); return np.clip(can+em[..., None]*.40, 0, 1)
sL = [(34, 26, 0, 6.5, 13), (17, 14, .045, 7, 9), (8, 8, .065, 7, 5), (4, 5, .085, 6, 3), (2, 3, .11, 5, 1)]
gL = [(20, 15, 0, 9, 9), (9, 8, .040, 9, 5), (4, 5, .060, 8, 3), (2, 3, .08, 7, 1)]
if PART == "sky": cv2.imwrite(OUT+"/sky.png", (paint(np.load(OUT+"/c_sky.npy").astype(np.float32), sL, 5)[..., ::-1]*255).astype(np.uint8))
if PART == "ground":
    gg = np.load(OUT+"/c_ground.npy").astype(np.float32); fill = gg[..., :3]+(1-gg[..., 3:])*np.float32(hexc("9a8a74")); pg = paint(fill, gL, 6); pg = pg*.55+fill*.45; al = np.clip(cv2.GaussianBlur(gg[..., 3], (0, 0), 1.0), 0, 1)
    cv2.imwrite(OUT+"/ground.png", (np.dstack([pg[..., ::-1], al])*255).astype(np.uint8))
