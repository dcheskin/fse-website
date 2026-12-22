"""The FSE rotor assembly for the line-art stage: parts as fills + edges, written to one small binary.
python rotor.py out.bin   (needs numpy, shapely, triangle). Units: mm, z = wheel axis, + = outboard. Modelled from the owner's F1X photos.
Each part is one sector that repeats n times. Edges carry the normals of both faces, so the page can decide per view
which smooth edges are outlines."""
import sys, json, struct, numpy as np, triangle
from shapely.geometry import Polygon, LineString, MultiLineString, Point
from shapely.ops import unary_union
TAU = 2*np.pi; STEP = TAU/288                                   # every round surface uses the same 1.25 degree facets
class Part:
    def __init__(s, name, n=1): s.name, s.n, s.T, s.dark, s.nosil, s.L = name, n, [], [], [], []
    def tri(s, a, dark=0, nosil=0): a = np.asarray(a, float).reshape(-1, 3, 3); s.T.append(a); s.dark.append(np.full(len(a), dark)); s.nosil.append(np.full(len(a), nosil))
    def quads(s, A, B, dark=0, nosil=0, closed=False, flip=False):
        """strip between two polylines"""
        A, B = np.asarray(A, float), np.asarray(B, float)
        if closed: A, B = np.vstack([A, A[:1]]), np.vstack([B, B[:1]])
        a, b, c, d = A[:-1], A[1:], B[1:], B[:-1]; t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        t = t[np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 1e-7]; s.tri(t[:, ::-1] if flip else t, dark, nosil)
    def sheet(s, poly, f, n, lines=(), dark=0):
        """triangulated flat outline with holes, mapped by f(x, y) -> xyz; n(centres) = wanted normal"""
        V, S, H = [], [], []; idx = {}
        def vid(p):
            k = (round(p[0], 4), round(p[1], 4))
            if k not in idx: idx[k] = len(V); V.append(k)
            return idx[k]
        def loop(c):
            q = [vid(p) for p in list(c.coords)[:-1]]; S.extend([(a, b) for a, b in zip(q, q[1:]+q[:1]) if a != b])
        loop(poly.exterior)
        for h in poly.interiors: loop(h); H.append(Polygon(h).representative_point().coords[0])
        for l in lines:
            q = [vid(p) for p in l.coords]; S.extend([(a, b) for a, b in zip(q[:-1], q[1:]) if a != b])
        d = dict(vertices=np.array(V), segments=np.array(S)); 
        if H: d["holes"] = np.array(H)
        r = triangle.triangulate(d, "p"); P = f(r["vertices"][:, 0], r["vertices"][:, 1]); t = P[r["triangles"]]
        N = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); w = n(t.mean(1)); flip = (N*w).sum(1) < 0; t[flip] = t[flip][:, ::-1]; s.tri(t, dark)
    def line(s, pts): s.L.append(np.asarray(pts, float))
def arc(r, a0, a1, z=0.):
    k = max(1, int(round((a1-a0)/STEP))); a = np.linspace(a0, a1, k+1); return np.stack([r*np.cos(a), r*np.sin(a), np.full(k+1, z)], 1)
def circ(x, y, r, k=16): a = np.arange(k)/k*TAU; return np.stack([x+r*np.cos(a), y+r*np.sin(a)], 1)
def xy(z): return lambda x, y: np.stack([x, y, np.full(len(x), float(z))], 1)
UP, DN = (lambda c: np.array([[0, 0, 1.]])), (lambda c: np.array([[0, 0, -1.]]))
def z3(p, z): return np.column_stack([p, np.full(len(p), float(z))])
def rounded(P, R, k=7):
    """polygon (counter clockwise) with round corners -> points, outward normals"""
    P = np.asarray(P, float); out, nn = [], []; n = len(P); R = np.broadcast_to(R, n)
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]; u = (b-a)/np.linalg.norm(b-a); v = (c-b)/np.linalg.norm(c-b); cr = u[0]*v[1]-u[1]*v[0]; th = np.arctan2(cr, u@v); r = R[i]
        t = r*np.tan(abs(th)/2); n0 = np.array([u[1], -u[0]]); sg = np.sign(cr) or 1; ce = b-u*t-n0*r*sg
        for q in np.linspace(0, th, k): m = np.array([n0[0]*np.cos(q)-n0[1]*np.sin(q), n0[0]*np.sin(q)+n0[1]*np.cos(q)]); out.append(ce+m*r*sg); nn.append(m)
    return np.array(out), np.array(nn)
def solid(s, pts, nrm, z0, z1, c0=0., c1=0., holes=(), hd=None):
    """extrude an outline from z0 to z1 with chamfers; holes = list of point loops, hd = blind depth or None for through"""
    a, b = pts-nrm*c0, pts-nrm*c1; rows = [z3(a, z0)]+([z3(pts, z0+c0)] if c0 else [])+([z3(pts, z1-c1)] if c1 else [])+[z3(b, z1)]
    for p, q in zip(rows[:-1], rows[1:]): s.quads(p, q, closed=True)
    s.sheet(Polygon(b, holes), xy(z1), UP); s.sheet(Polygon(a, holes if hd is None else ()), xy(z0), DN)
    for h in holes:
        h = np.asarray(h); e = z0 if hd is None else z1-hd; s.quads(z3(h, z1), z3(h, e), dark=1, closed=True)
        if hd is not None: s.sheet(Polygon(h), xy(e), UP, dark=1)
def rev(s, prof, a0, a1, flip=False):
    """profile [(r, z)...] turned round the axis"""
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]): s.quads(arc(max(r0, 1e-6), a0, a1, z0), arc(max(r1, 1e-6), a0, a1, z1), flip=flip)

# ---------------- ring: one 30 degree sector = two slot pairs, one lug
ring = Part("ring", 12); A = TAU/12; RO, RI, HT = 190., 108., 17.; ch = 1.4
g = np.arange(0, 25)*STEP
def onrim(r):
    def f(u, z):                                                # u = angle in facet steps; straight between the facet corners
        i = np.clip(np.floor(u+1e-9), 0, 23); t = u-i; a, b = i*STEP, (i+1)*STEP; return np.stack([r*(np.cos(a)*(1-t)+np.cos(b)*t), r*(np.sin(a)*(1-t)+np.sin(b)*t), z], 1)
    return f
slots = []
for c in (6, 18):
    for zc in (-6.1, 6.1):
        w, r = 4.05, 3.9; k = r/(RO*STEP)                       # half length in steps, half height in mm
        th = np.linspace(-np.pi/2, np.pi/2, 8); R_ = np.stack([c+w-k+k*np.cos(th), zc+r*np.sin(th)], 1); L_ = np.stack([c-w+k-k*np.cos(th), zc-r*np.sin(th)], 1); slots.append(np.vstack([R_, L_]))
P = Polygon([(i, -HT+ch) for i in range(25)]+[(i, HT-ch) for i in range(24, -1, -1)], slots)
cuts = []
for i in range(1, 24):
    q = LineString([(i, -HT+ch), (i, HT-ch)]).difference(unary_union([Polygon(h) for h in slots])); cuts += list(q.geoms) if hasattr(q, "geoms") else [q]
# cut points on a slot outline must be corners of that outline too
def pin(loop):
    o = []
    for a, b in zip(loop, np.roll(loop, -1, 0)):
        o.append(a); lo, hi = sorted((a[0], b[0])); ks = [k for k in range(int(np.ceil(lo+1e-6)), int(np.floor(hi-1e-6))+1)]
        for k in (ks if b[0] > a[0] else ks[::-1]): t = (k-a[0])/(b[0]-a[0]); o.append(a+(b-a)*t)
    return np.array(o)
slots = [pin(h) for h in slots]; P = Polygon([(i, -HT+ch) for i in range(25)]+[(i, HT-ch) for i in range(24, -1, -1)], slots)
out = lambda c: c*[1, 1, 0]
ring.sheet(P, onrim(RO), out, cuts)
for h in slots:
    a, b = onrim(RO)(h[:, 0], h[:, 1]), onrim(RO-13)(h[:, 0], h[:, 1]); ring.quads(a, b, dark=1, closed=True); ring.sheet(Polygon(h), onrim(RO-13), out, dark=1)
drill = []                                                      # drilled face: swept rows, as on the real disc
for j in range(4):
    for i, r in enumerate((121, 136, 151, 166, 180)): a = (j+.5)*A/4+(i-2)*.030+(.0 if i % 2 else .022); drill.append(circ(r*np.cos(a), r*np.sin(a), 2.5, 12))
for z, up in ((HT, 1), (-HT, -1)):
    o, i_ = arc(RO-ch, 0, A)[:, :2], arc(RI+ch, 0, A)[:, :2]; ring.sheet(Polygon(np.vstack([o, i_[::-1]]), drill), xy(z), UP if up > 0 else DN)
    for h in drill: ring.quads(z3(h, z), z3(h, z-up*7), dark=1, nosil=1, closed=True, flip=up > 0); ring.sheet(Polygon(h), xy(z-up*7), UP if up > 0 else DN, dark=1)
    ring.quads(arc(RO-ch, 0, A, z), arc(RO, 0, A, z-up*ch), flip=up > 0); ring.quads(arc(RI+ch, 0, A, z), arc(RI, 0, A, z-up*ch), flip=up < 0)
bore = [np.stack([c+circ(0, 0, 1.0, 10)[:, 0]*2.4/(RI*STEP), zc+circ(0, 0, 1.0, 10)[:, 1]*2.4], 1) for c in (2.5, 21.5) for zc in (-7, 7)]
cuts = []; bore = [pin(h) for h in bore]; B_ = unary_union([Polygon(h) for h in bore])
for i in range(1, 24): q = LineString([(i, -HT+ch), (i, HT-ch)]).difference(B_); cuts += list(q.geoms) if hasattr(q, "geoms") else [q]
ring.sheet(Polygon([(i, -HT+ch) for i in range(25)]+[(i, HT-ch) for i in range(24, -1, -1)], bore), onrim(RI), lambda c: -out(c), cuts)
for h in bore: ring.quads(onrim(RI)(h[:, 0], h[:, 1]), onrim(RI+8)(h[:, 0], h[:, 1]), dark=1, nosil=1, closed=True, flip=True)
# lug, standing on the bore
wl, wt = 7*STEP, 4.6*STEP; ca = A/2; op = arc(RI, ca-wl, ca+wl)[:, :2]; ip = arc(95.5, ca-wt, ca+wt)[:, :2]; lug = np.vstack([op, ip[::-1]]); hole = circ(101.5*np.cos(ca), 101.5*np.sin(ca), 4.3, 14)
for z, up in ((9, 1), (-9, -1)): ring.sheet(Polygon(lug, [hole]), xy(z), UP if up > 0 else DN)
k = len(op); side = np.vstack([op[-1:], ip[::-1], op[:1]]); ring.quads(z3(side, -9), z3(side, 9)); ring.quads(z3(hole, 9), z3(hole, -9), dark=1, closed=True, nosil=1)

# ---------------- hat (bell)
hat = Part("hat", 12); ea = arc(92, -A/2, A/2)[:, :2]; an = np.arctan2(ea[:, 1], ea[:, 0]); prof = 92+13.5*np.clip(np.cos(an/(5.2*STEP)*np.pi/2), 0, 1)**.55*(np.abs(an) < 5.2*STEP); eo = np.stack([prof*np.cos(an), prof*np.sin(an)], 1)
inn = arc(79, -A/2, A/2)[:, :2]; bolt = circ(101.5, 0, 4.2, 14); win = [np.array([(rr*np.cos(t), rr*np.sin(t)) for rr, t in [(88.5, x) for x in np.linspace(-4.4*STEP, 4.4*STEP, 6)]+[(83.5, x) for x in np.linspace(4.4*STEP, -4.4*STEP, 6)]])]
for z, up in ((15, 1), (9, -1)): hat.sheet(Polygon(np.vstack([eo, inn[::-1]]), [bolt]+win), xy(z), UP if up > 0 else DN)
hat.quads(z3(eo, 9), z3(eo, 15)); [hat.quads(z3(h, 15), z3(h, 9), dark=1, closed=True) for h in [bolt]+win]
rev(hat, [(79, 15), (77.5, 17), (74.5, 43), (71, 47)], -A/2, A/2); rev(hat, [(79, 9), (70, 40), (68, 42)], -A/2, A/2, flip=True)
top = Part("hattop", 5); a5 = TAU/5; o5 = lambda r: arc(r, -36*np.pi/180, 36*np.pi/180)[:, :2]     # 57.6 facets do not fit five sectors: use its own steps
def arcn(r, a, k=48): t = np.linspace(-a/2, a/2, k+1); return np.stack([r*np.cos(t), r*np.sin(t)], 1)
drive = [circ(54, 0, 8.2, 20), circ(54*np.cos(a5/2.0001*.999)*1, 54*np.sin(a5/2.0001*.999), .01, 3)][:1]+[circ(56*np.cos(s*.40), 56*np.sin(s*.40), 3.2, 12) for s in (-1, 1)]
for z, up in ((47, 1), (42, -1)): top.sheet(Polygon(np.vstack([arcn(71 if up > 0 else 68, a5), arcn(38, a5)[::-1]]), drive), xy(z), UP if up > 0 else DN)
top.quads(z3(arcn(38, a5), 47), z3(arcn(38, a5), 42)); [top.quads(z3(h, 47), z3(h, 42), dark=1, closed=True) for h in drive]

# ---------------- bobbins: bolt, collar and nut in every lug
bob = Part("bobbins", 12)
def turned(s, cx, cy, prof, k=20):
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        if r0 == 0: s.sheet(Polygon(circ(cx, cy, r1, k)), xy(z0), DN)
        elif r1 == 0: s.sheet(Polygon(circ(cx, cy, r0, k)), xy(z0), UP)
        elif z0 == z1: s.sheet(Polygon(circ(cx, cy, max(r0, r1), k), [circ(cx, cy, min(r0, r1), k)]), xy(z0), UP if r1 < r0 else DN)
        else: s.quads(z3(circ(cx, cy, r0, k), z0), z3(circ(cx, cy, r1, k), z1), closed=True)
turned(bob, 101.5, 0, [(0, -13), (3.9, -13), (3.9, 9), (7.4, 9), (7.4, 11.5), (6.2, 11.5), (6.2, 17.4), (5.4, 18.2), (3.1, 18.2)]); bob.sheet(Polygon(circ(101.5, 0, 3.1, 6)), xy(16), UP, dark=1); bob.quads(z3(circ(101.5, 0, 3.1, 20), 18.2), z3(circ(101.5, 0, 3.1, 20), 16), closed=True, dark=1)
hx = circ(101.5, 0, 6.6, 6); no = np.array([[np.cos(t), np.sin(t)] for t in np.arange(6)/6*TAU]); solid(bob, hx, no, -19, -13, 0, 0)

# ---------------- hub: bearing housing, flange with drive pins, spindle
hub = Part("hub"); full = lambda r: circ(0, 0, r, 96)
turned(hub, 0, 0, [(0, -78), (30, -78), (33, -75), (33, -58), (45, -58), (47, -56), (47, -22), (45, -20), (45, -14), (66, -14), (68, -12), (68, 5), (66, 7), (35, 7), (35, 40), (33, 42), (33, 74), (31.5, 76), (22, 76)], 96)
hub.quads(z3(full(22), 76), z3(full(22), 50), closed=True, dark=1); hub.sheet(Polygon(full(22)), xy(50), UP, dark=1)
for i in range(5): t = i*TAU/5; turned(hub, 54*np.cos(t), 54*np.sin(t), [(7.6, 7), (7.6, 52), (6, 55), (0, 55)], 20)
for zc in (-50, -44, -38, -32): hub.line(np.vstack([z3(full(47.05), zc), z3(full(47.05), zc)[:1]]))

# ---------------- centre-lock nut
nut = Part("nut"); th = []
for i in range(8):
    t = i*TAU/8; h = .24; th += [((37, 31.5)[abs(q) > h], t+q) for q in (-.36, -h-.001, -h, -.12, 0, .12, h, h+.001, .36)]
O = np.array([(r*np.cos(a), r*np.sin(a)) for r, a in th]); N0 = O/np.linalg.norm(O, axis=1)[:, None]
solid(nut, O, N0, 50, 68, 1.2, 2.2, [full(24)[::2]]); turned(nut, 0, 0, [(29.5, 68), (28, 72), (24, 72)], 48); nut.quads(z3(full(24)[::2], 72), z3(full(24)[::2], 50), closed=True, dark=1)

# ---------------- caliper: six-piston block over the right side of the disc, and the pads
cal = Part("caliper"); pol = lambda r, d: (r*np.cos(np.radians(d)), r*np.sin(np.radians(d)))
def sector(r0, r1, a, rad, k=7, bulge=None):
    m = 13; P0 = [pol(r1, x) for x in np.linspace(-a, a, m)]; Q0 = [pol(r0, x) for x in np.linspace(a*1.0, -a*1.0, m)]; R = [.01]*(2*m); R[0] = R[m-1] = R[m] = R[-1] = rad; return rounded(P0+Q0, R, k)
def sector2(r0, r1, a, rad):                                    # same, with few points along the arcs
    p, n = sector(r0, r1, a, rad, 6); keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-1]; return p[keep], n[keep]
bp, bn = sector2(124, 219, 35, 17)
bos = [(158, -21.5, 15), (160, 0, 17), (158, 21.5, 15)]
for s_ in (1, -1):
    q = Part("x"); solid(q, bp, bn, 26, 62, 1.5, 7); ip, in_ = sector2(139, 205, 28.5, 12)
    for r, d, R in bos: x, y = pol(r, d); turned(q, x, y, [(R, 62), (R, 65), (R-1.5, 66.5), (R-4, 66.5), (R-4, 65), (R*.36, 65), (R*.36, 67), (0, 67)], 40)
    t = np.concatenate(q.T); 
    if s_ < 0: t = (t*[1, 1, -1])[:, ::-1]
    cal.tri(t, 0)
def bar(a0, a1, r0, r1): m = [pol(r1, x) for x in np.linspace(a0, a1, 5)]+[pol(r0, x) for x in np.linspace(a1, a0, 5)]; return rounded(m, .01, 2)
for a0, a1 in ((-33.5, -24), (-4.5, 4.5), (24, 33.5)):
    p, n = bar(a0, a1, 200, 217); keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-1]; p = p[keep]; cal.quads(z3(p, -26), z3(p, 26), closed=True)
# FSE in single strokes on the outer face, read from the wheel side
def ln(pts, cx, cy, s, z): cal.line([(cx+x*s, cy+y*s, z) for x, y in pts])
import math
S_ = [(.42+.42*math.cos(t), .75+.25*math.sin(t)) for t in np.linspace(.5, 4.71, 12)]+[(.42+.42*math.cos(t), .25+.25*math.sin(t)) for t in np.linspace(1.57, -2.64, 12)]
for d in (0,):
    s = 13; x0 = 184.5; y0 = -20
    for i, G in enumerate(([[(0, 0), (0, 1)], [(0, 1), (.8, 1)], [(0, .52), (.7, .52)]], [S_], [[(.8, 1), (0, 1), (0, 0), (.8, 0)], [(0, .52), (.7, .52)]])):
        for l in G: cal.line([(x0+13-(1-y)*s, y0+16-(i*15+x*s-0), 62.15) for x, y in l] if False else [(x0+13-(1-y)*s, -(i*15+x*s-20.5), 62.15) for x, y in l])
pad = Part("pads"); pp, pn = sector2(118, 187, 27, 7)
for s_ in (1, -1):
    q = Part("x"); solid(q, pp, pn, 17.4, 25.6, .8, 0)
    t = np.concatenate(q.T); pad.tri((t*[1, 1, -1])[:, ::-1] if s_ < 0 else t, 0)

# ---------------- cooling air: centre lines that leave through the vents
air = Part("air", 24)
for zc in (-6.1, 6.1):
    for da in (-.035, .035):
        t = np.linspace(0, 1, 15); r = 112+t*160; a = 6*STEP+da+t*t*.62+.02; air.line(np.stack([r*np.cos(a), r*np.sin(a), zc+np.sign(zc)*t**3*16+0*t], 1))

# ---------------- write
def finish(p):
    T = np.concatenate(p.T) if p.T else np.zeros((0, 3, 3)); dark = np.concatenate(p.dark) if p.T else np.zeros(0); ns = np.concatenate(p.nosil) if p.T else np.zeros(0)
    N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); l = np.linalg.norm(N, axis=1); ok = l > 1e-6; T, N, dark, ns = T[ok], N[ok]/l[ok, None], dark[ok], ns[ok]; m = len(T); E = {}
    copies = [0] if p.n == 1 else [-1, 0, 1]                      # neighbours on both sides close the seams
    for c in copies:
        a = c*TAU/p.n; R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); Tc, Nc = T@R.T, N@R.T; K = np.round(Tc*50).astype(int)
        for i in range(m):
            for j in range(3):
                u, v = tuple(K[i, j]), tuple(K[i, (j+1) % 3])
                if u == v: continue
                E.setdefault((min(u, v), max(u, v)), []).append((c, i, Tc[i, j], Tc[i, (j+1) % 3], Nc[i], ns[i]))
    e = []
    for (u, v), L in E.items():
        if not any(q[0] == 0 for q in L): continue
        if p.n > 1 and any(q[0] == -1 for q in L): continue      # a seam edge belongs to one side only
        n0 = L[0][4]; n1 = L[1][4] if len(L) > 1 else -n0; d = float(n0@n1)
        if len(L) == 1 or d < .86: hard = 1
        elif d > .99995: continue
        else: hard = 0
        if not hard and max(q[5] for q in L): continue
        e.append((L[0][2], L[0][3], n0, n1, hard))
    for l in p.L:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; s /= s[-1]
        for a, b, x, y in zip(l[:-1], l[1:], s[:-1], s[1:]): e.append((a, b, np.array([x, y, 0]), np.zeros(3), 2))
    return T, N, dark, e
blob, head = b"", []
for p in (ring, hat, top, bob, hub, nut, cal, pad, air):
    T, N, dark, e = finish(p); V = np.round(T.reshape(-1, 3)*100).astype("<i2"); nn = np.round(np.repeat(N, 3, 0)*127).astype("i1"); fl = np.repeat(dark, 3).astype("i1")[:, None]
    f = V.tobytes()+np.hstack([nn, fl]).tobytes(); a = np.array([np.r_[q[0], q[1]] for q in e]); en = np.array([np.r_[q[2], q[4], q[3], 0] for q in e]); ln_ = np.array([[127, 127, 127, 1, 127, 127, 127, 1]])
    f2 = np.round(a*100).astype("<i2").tobytes()+np.round(en*ln_).astype("i1").tobytes(); head.append(dict(name=p.name, n=p.n, verts=len(V), edges=len(e), fill=len(blob), line=len(blob)+len(f))); blob += f+f2; blob += b"\0"*(-len(blob) % 4)
    print(p.name, "x", p.n, "tris", len(T), "edges", len(e), "hard", sum(q[4] == 1 for q in e))
h = json.dumps(head, separators=(",", ":")).encode(); h += b" "*(-len(h) % 4); open(sys.argv[1], "wb").write(struct.pack("<I", len(h))+h+blob); print(len(blob)+len(h), "bytes")
