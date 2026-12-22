"""Panel kernel for the FSE showcase car.

Every body panel is drawn as an outline in the pixels of a side photo, given a half-width
(distance from the car's centre line) by a smooth height field, and lifted into real 3D through
the calibrated camera. Panels get rolled edges and real gaps. Units: metres.
Axes: x along the car (front axle = 0, rear +), w = outward half width, z up."""
import os
import numpy as np
from scipy.interpolate import CubicSpline, RBFInterpolator
from scipy.spatial import cKDTree
from matplotlib.path import Path
import triangle

HERE = os.path.dirname(os.path.abspath(__file__))
CAM = np.load(os.path.join(HERE, "cam.npy"))

def _ray(px):
    cx, cd, cz, yaw, pit, rol, F = CAM
    u = np.asarray(px, float) - [960, 380]
    c, s = np.cos(-rol), np.sin(-rol)
    u = np.stack([c*u[:, 0]-s*u[:, 1], s*u[:, 0]+c*u[:, 1]], 1)
    X = u[:, 0]/F; Z = -u[:, 1]/F; Y = np.ones(len(u))
    c, s = np.cos(pit), np.sin(pit); Z, Y = c*Z+s*Y, -s*Z+c*Y
    c, s = np.cos(yaw), np.sin(yaw); X, Y = c*X+s*Y, -s*X+c*Y
    return X, Y, Z

def lift(px, w):
    """photo pixels + half width -> (x, w, z)"""
    X, Y, Z = _ray(px)
    t = (CAM[1]-w)/Y
    return np.stack([CAM[0]+X*t, np.broadcast_to(w, X.shape), CAM[2]+Z*t], 1)

def curve(pts, step=0.8, closed=True):
    """Points (x, y) smooth, (x, y, 1) corner. Smooth spline between corners."""
    P = [(p[0], p[1]) for p in pts]; C = [len(p) > 2 and p[2] for p in pts]
    n = len(P)
    if closed:
        k = [i for i in range(n) if C[i]]
        if not k:
            Q = np.array(P+[P[0]], float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1)**.7)]
            cs = CubicSpline(t, Q, bc_type="periodic"); T = np.linspace(0, t[-1], 4000)
            return _resample(cs(T), step)[:-1]
        P = P[k[0]:]+P[:k[0]]+[P[k[0]]]; C = C[k[0]:]+C[:k[0]]+[True]
    else:
        C[0] = C[-1] = True
    out = []; i = 0
    while i < len(P)-1:
        j = i+1
        while not C[j]: j += 1
        Q = np.array(P[i:j+1], float)
        if len(Q) == 2: seg = Q
        else:
            t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1)**.7)]
            seg = CubicSpline(t, Q, bc_type="natural")(np.linspace(0, t[-1], 1500))
        out.append(_resample(seg, step)[:-1]); i = j
    r = np.concatenate(out)
    return r if closed else np.vstack([r, P[-1]])

def _resample(Q, step):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    n = max(2, int(np.ceil(s[-1]/step))+1); t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, Q[:, k]) for k in (0, 1)], 1)

class Line:
    """distance to an open or closed polyline, in pixels"""
    def __init__(s, pts, closed=False):
        s.P = curve(pts, .25, closed) if len(pts) < 400 else np.asarray(pts)
        s.t = cKDTree(s.P); s.closed = closed
        d = np.gradient(s.P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-12; s.n = np.stack([-d[:, 1], d[:, 0]], 1)
    def dist(s, q): return s.t.query(q)[0]
    def signed(s, q):
        i = s.t.query(q)[1]; v = q-s.P[i]; return (v*s.n[i]).sum(1)

class Depth:
    """half width over the photo: thin plate through control points, plus rolls and creases"""
    def __init__(s, pts, smooth=0.0, rolls=(), feats=()):
        a = np.array([p[:3] for p in pts], float)
        s.f = RBFInterpolator(a[:, :2]/100, a[:, 2], kernel="thin_plate_spline", smoothing=smooth)
        s.rolls = rolls; s.feats = feats
    def __call__(s, q):
        q = np.asarray(q, float); w = s.f(q/100)
        for kind, L, *a in s.feats:
            if kind == "step":      # raised by A on the left-normal side
                w = w+a[0]*.5*(1+np.tanh(L.signed(q)/a[1]))
            elif kind == "ridge":   # height A, half-width s px, crest softness e
                d = np.sqrt(L.dist(q)**2+a[2]**2)-a[2]; w = w+a[0]*np.exp(-(d/a[1])**1.5)
        for L, H, W in s.rolls:
            d = np.clip(L.dist(q), .015, H)
            w = w-W*(1-np.sqrt(np.clip(1-(1-d/H)**2, 0, 1)))
        return w

_lift = lift
def panel(outline, depth, holes=(), gap=.9, r=.0025, deep=.03, grid=4.0, sil=None, step=.8, inward=None, lift=_lift):
    """Trimmed, lifted panel with a rolled edge. gap = pixels shaved off every edge (half a shut line).
    sil: list of (curve) where extra rows are packed because the surface turns over there."""
    B = [curve(outline, step)]+[curve(h, step) for h in holes]
    loops = []
    for k, b in enumerate(B):
        area = .5*np.sum(b[:, 0]*np.roll(b[:, 1], -1)-np.roll(b[:, 0], -1)*b[:, 1])
        if (area < 0) != (k > 0): b = b[::-1]      # outer +, holes -
        t = np.roll(b, -1, 0)-np.roll(b, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-12
        o = np.stack([t[:, 1], -t[:, 0]], 1)       # points out of the material
        loops.append((b-o*gap, o))
    path = [Path(np.vstack([l[0], l[0][:1]])) for l in loops]
    def inside(q):
        m = path[0].contains_points(q)
        for p in path[1:]: m &= ~p.contains_points(q)
        return m
    allb = np.vstack([l[0] for l in loops]); kt = cKDTree(allb)
    lo, hi = loops[0][0].min(0), loops[0][0].max(0)
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0], grid), np.arange(lo[1], hi[1], grid*.866))
    gx[1::2] += grid/2; q = np.stack([gx.ravel(), gy.ravel()], 1)
    rows = [q[inside(q)]]
    if sil is not None:
        for L in sil:
            P = L.P[::4]; N = L.n[::4]
            for d in (.12, .4, .9, 1.7, 2.8, 4.2):
                for sg in (1, -1):
                    e = P+N*d*sg; e = e[inside(e)]; rows.append(e[np.abs(L.dist(e)-d) < .05])
    ins = np.vstack(rows)
    if sil is not None:
        dist = kt.query(ins)[0]; ins = ins[dist > .1]
        # drop near duplicates
        t = cKDTree(ins); keep = np.ones(len(ins), bool)
        for a, b in t.query_pairs(.35): 
            if keep[a] and keep[b]: keep[max(a, b) if a > len(rows[0]) else a] = False
        ins = ins[keep]
    else: ins = ins[kt.query(ins)[0] > 1.2]
    V = np.vstack([allb, ins]); seg = []; o = 0
    for l, _ in loops:
        n = len(l); i = np.arange(n); seg.append(np.stack([i, (i+1) % n], 1)+o); o += n
    d = dict(vertices=V, segments=np.vstack(seg))
    if len(loops) > 1:
        H = []
        for l, _ in loops[1:]:
            tr = triangle.triangulate(dict(vertices=l, segments=np.stack([np.arange(len(l)), (np.arange(len(l))+1) % len(l)], 1)), "p")
            t0 = tr["triangles"]; a = tr["vertices"][t0]; e1, e2 = a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]; ar = np.abs(e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]); H.append(a[ar.argmax()].mean(0))
        d["holes"] = np.array(H)
    T = triangle.triangulate(d, "p"); V = T["vertices"]; F = T["triangles"]
    def pos(q): return lift(q, depth(q))
    e = .02; P = pos(V)
    dx = (pos(V+[e, 0])-pos(V-[e, 0])); dy = (pos(V+[0, e])-pos(V-[0, e]))
    N = np.cross(dx, dy); N /= np.linalg.norm(N, axis=1)[:, None]+1e-15
    N[N[:, 1] < 0] *= -1     # outward = +w
    a = P[F]; fn = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); fl = (fn*N[F[:, 0]]).sum(1) < 0; F[fl] = F[fl][:, ::-1]
    # rolled edge
    vs, ns, fs = [P], [N], [F]; base = 0; cnt = len(P); ang = np.linspace(0, np.pi/2, 6)[1:]
    for b, out in loops:
        n = len(b); i0 = np.arange(n)+base; base += n
        p, nn = P[i0], N[i0]; tg = np.roll(p, -1, 0)-np.roll(p, 1, 0); tg /= np.linalg.norm(tg, axis=1)[:, None]+1e-12
        t = np.cross(tg, nn); t /= np.linalg.norm(t, axis=1)[:, None]+1e-12
        q3 = lift(b+out*.05, depth(b))-p; edge = np.abs(nn[:, 1]) < .35
        sg = np.where(edge, -t[:, 1], (t*q3).sum(1)); t[sg < 0] *= -1
        for _ in range(2): t = t+np.roll(t, 1, 0)+np.roll(t, -1, 0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-12
        prev = i0
        dn = -nn if inward is None else np.broadcast_to(np.asarray(inward, float), nn.shape)
        ring = [(p+t*r*np.sin(a)-nn*r*(1-np.cos(a)), nn*np.cos(a)+t*np.sin(a)) for a in ang]
        ring += [(ring[-1][0]+dn*deep*.5, t), (ring[-1][0]+dn*deep, t)]
        for rp, rn in ring:
            idx = np.arange(n)+cnt; cnt += n; vs.append(rp); ns.append(rn)
            j = (np.arange(n)+1) % n
            q = np.stack([prev, prev[j], idx[j], idx], 1)
            f = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
            allv = np.vstack(vs); allnn = np.vstack(ns)
            a3 = allv[f]; nf = np.cross(a3[:, 1]-a3[:, 0], a3[:, 2]-a3[:, 0]); fl = (nf*allnn[f].mean(1)).sum(1) < 0
            f[fl] = f[fl][:, ::-1]; fs.append(f); prev = idx
    return np.vstack(vs), np.vstack(ns), np.vstack(fs).astype(np.int32)

def grid_mesh(P, closed_u=False, closed_v=False, flip=False, up=None):
    """(m, n, 3) points -> V, N, F with smooth normals"""
    m, n = P.shape[:2]
    def df(A, ax, cl):
        if cl: return np.roll(A, -1, ax)-np.roll(A, 1, ax)
        return np.gradient(A, axis=ax)
    N = np.cross(df(P, 0, closed_u), df(P, 1, closed_v)); N /= np.linalg.norm(N, axis=2)[..., None]+1e-15
    if flip: N = -N
    if up is not None: N[(N*np.asarray(up)).sum(2) < 0] *= -1
    i = np.arange(m if closed_u else m-1); j = np.arange(n if closed_v else n-1); I, J = np.meshgrid(i, j, indexing="ij")
    a = (I*n+J).ravel(); b = (((I+1) % m)*n+J).ravel(); c = (((I+1) % m)*n+(J+1) % n).ravel(); d = (I*n+(J+1) % n).ravel()
    F = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); V = P.reshape(-1, 3); NN = N.reshape(-1, 3)
    t = V[F]; fn = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); fl = (fn*NN[F].sum(1)).sum(1) < 0; F[fl] = F[fl][:, ::-1]
    return V, NN, F.astype(np.int32)

def revolve(prof, seg=256, sharp=30):
    """prof: [(r, y)] outline, y along the axle (outward +). Returns mesh in wheel axes (x, w, z), creased at sharp corners."""
    p = np.array(prof, float); a = np.linspace(0, 2*np.pi, seg, endpoint=False); parts = []; run = [0]
    d = np.diff(p, axis=0); an = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    cuts = [0]+[i for i in range(1, len(p)-1) if abs((an[i]-an[i-1]+180) % 360-180) > sharp]+[len(p)-1]
    for i0, i1 in zip(cuts[:-1], cuts[1:]):
        q = p[i0:i1+1]; P = np.stack([np.outer(np.cos(a), q[:, 0]), np.tile(q[:, 1], (seg, 1)), np.outer(np.sin(a), q[:, 0])], 2)
        t = np.gradient(q, axis=0) if len(q) > 2 else np.tile(q[1]-q[0], (2, 1)); n2 = np.stack([t[:, 1], -t[:, 0]], 1); n2 /= np.linalg.norm(n2, axis=1)[:, None]+1e-12
        V, N, F = grid_mesh(P, closed_u=True)
        N = np.stack([np.outer(np.cos(a), n2[:, 0]), np.tile(n2[:, 1], (seg, 1)), np.outer(np.sin(a), n2[:, 0])], 2).reshape(-1, 3)
        tt = V[F]; fn = np.cross(tt[:, 1]-tt[:, 0], tt[:, 2]-tt[:, 0]); fl = (fn*N[F].sum(1)).sum(1) < 0; F[fl] = F[fl][:, ::-1]
        parts.append((V, N, F))
    return join(parts)

def join(parts):
    o = 0; V, N, F = [], [], []
    for v, n, f in parts: V.append(v); N.append(n); F.append(f+o); o += len(v)
    return np.vstack(V), np.vstack(N), np.vstack(F)

def flat(V, F):
    V = np.asarray(V, float); F = np.asarray(F); t = V[F]; n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-15
    return t.reshape(-1, 3), np.repeat(n, 3, 0), np.arange(len(F)*3).reshape(-1, 3).astype(np.int32)

def mm(q, w): q = np.asarray(q); return np.stack([q[:, 0]*.001, np.broadcast_to(w, len(q)), q[:, 1]*.001], 1)
