"""Wheels, brakes, wing, cabin and the dark inner structure."""
import numpy as np
from kernel import *
c = 1

def wheel(OUT, tag, xc, R, rim, wf, tw):
    """R tyre radius, rim = outer flange radius (mm), wf = half width of the outer rim face, tw tyre width"""
    T = np.array([xc, 0, R]); put = lambda n, mat, m: OUT.__setitem__(f"{n}{tag}", (mat, m[0]+T, m[1], m[2]))
    k = rim/265.; n = 9; sp = 360/n
    ro, rin = 247*k, 78*k
    hw = lambda r: np.interp(r/k, [60, 78, 100, 140, 190, 232, 247], [23, 17.5, 13.2, 10.2, 8.6, 8.2, 11.5])
    holes = []
    for i in range(n):
        m = np.radians(90+sp/2+sp*i); L, Rr = [], []
        for r in np.r_[rin+9, 100*k, 130*k, 170*k, 210*k, 234*k]:
            a = np.radians(sp/2)-np.arcsin(hw(r)/r); L.append((r*np.cos(m+a), r*np.sin(m+a))); Rr.append((r*np.cos(m-a), r*np.sin(m-a)))
        a1 = np.radians(sp/2)-np.arcsin(17*k/ro); arc = [(ro*np.cos(m+t), ro*np.sin(m+t)) for t in np.linspace(a1, -a1, 7)]
        tip = [(rin*np.cos(m), rin*np.sin(m))]
        holes.append(tip+L+arc+Rr[::-1])
    HL = [Line(h, True) for h in holes]
    def dep(q):
        r = np.hypot(q[:, 0], q[:, 1])/k
        w = np.interp(r, np.linspace(0, 270, 60), wf-.004-.046*np.clip((250-np.linspace(0, 270, 60))/190, 0, 1)**1.35)
        d = np.min([h.dist(q) for h in HL], 0); e = np.clip(d/7.5, 0, 1)
        fade = np.clip((r-58)/25, 0, 1)*np.clip((252-r)/14, 0, 1)
        return w+.0042*fade*(e*e*(3-2*e))
    circ = lambda r, m=60: [(r*np.cos(t), r*np.sin(t)) for t in np.linspace(0, 2*np.pi, m, endpoint=False)]
    put("spokes", "rim", panel(circ(253*k), dep, holes=holes, gap=0, r=.0025, deep=.034, grid=2.4, step=1.2, lift=mm))
    f = rim/1000
    put("flange", "rimlip", revolve([(f-.013, wf-.016), (f-.0115, wf-.0035), (f-.0095, wf-.001), (f-.003, wf), (f-.0008, wf-.0015), (f, wf-.004), (f-.001, wf-.010), (f-.008, wf-.014)], 360, 50))
    put("barrel", "rim", revolve([(f-.013, wf-.010), (f-.020, wf-.030), (f-.030, wf-.055), (f-.034, wf-.10), (f-.030, wf-tw+.03), (f-.012, wf-tw+.004), (f, wf-tw)], 256, 40))
    # centre lock
    h = wf-.046
    put("hubring", "rim", revolve([(.066*k, h-.006), (.064*k, h+.005), (.058*k, h+.009), (.047, h+.009), (.045, h+.004)], 160, 45))
    put("nut", "nut", revolve([(.0445, h-.002), (.0445, h+.020), (.042, h+.0235), (.034, h+.0235), (.032, h+.021)], 12*8, 35))
    put("cap", "carbon", revolve([(.0325, h+.012), (.0325, h+.0195), (.029, h+.0225), (.015, h+.0245), (.0001, h+.025)], 96, 30))
    # tyre
    s0 = wf+.004; b = f-.004; H = R-b
    pr = [(b-.002, wf-.012), (b+.004, wf-.004), (b+.012, s0+.002), (b+.018, s0+.0045), (b+.022, s0+.0040), (b+.0225, s0+.0025), (b+.40*H, s0+.0050), (b+.62*H, s0+.0042), (b+.625*H, s0+.0050), (b+.66*H, s0+.0048), (b+.665*H, s0+.0036), (b+.80*H, s0-.0010), (b+.90*H, s0-.0075), (b+.965*H, s0-.0165), (R-.0012, s0-.027), (R, s0-.040)]
    q = np.array(pr); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; tt = np.sort(np.r_[t, np.linspace(0, t[-1], 60)])
    from scipy.interpolate import PchipInterpolator
    side = np.stack([PchipInterpolator(t, q[:, 0])(tt), PchipInterpolator(t, q[:, 1])(tt)], 1); side = side[np.r_[True, np.linalg.norm(np.diff(side, axis=0), axis=1) > 2e-4]]
    y = s0-.040; tread = []
    for g in (.045, .10, .15):
        if g < tw-.06: tread += [(R, s0-g), (R-.006, s0-g-.0015), (R-.006, s0-g-.010), (R, s0-g-.0115)]
    prof = [tuple(p) for p in side]+tread+[(R, wf-tw+.03), (R-.012, wf-tw+.004), (b+.3*H, wf-tw-.004), (b, wf-tw+.006)]
    put("tyre", "rubber", revolve(prof, 512, 28))
    # brake: F1X style ring, hat, bobbins, caliper
    ro2 = .200 if tag == "F" else .196; ri = ro2*.585; yo = wf-.088; th = .036
    holes = []
    for i in range(24):
        for j, r in enumerate((.65, .75, .85, .94)):
            a = np.radians(i*15+j*5.2); holes.append([(1000*ro2*r*np.cos(a)+3.2*np.cos(u), 1000*ro2*r*np.sin(a)+3.2*np.sin(u)) for u in np.linspace(0, 2*np.pi, 12, endpoint=False)])
    put("disc", "disc", panel(circ(ro2*1000-1, 90), lambda q: np.full(len(q), yo), holes=[circ(ri*1000)]+holes, gap=0, r=.0012, deep=.014, grid=9, step=1.2, lift=mm))
    put("discback", "disc", revolve([(ri, yo-.014), (ri, yo-th), (ro2, yo-th), (ro2, yo)], 256, 30))
    put("hat", "hat", revolve([(ri+.010, yo-.012), (ri+.010, yo+.002), (ri+.007, yo+.004), (ri-.004, yo+.004), (ri-.012, yo+.008), (ri-.017, yo+.026), (ri-.024, yo+.031), (.045, yo+.031)], 200, 40))
    bb = []
    for i in range(10):
        a = 2*np.pi*i/10; v, nn, ff = revolve([(.0085, -.002), (.0085, .004), (.0070, .0055), (.0001, .0055)], 24, 40); bb.append((v+[(ri+.001)*np.cos(a), yo+.004, (ri+.001)*np.sin(a)], nn, ff))
    put("bobbins", "chrome", join(bb))
    # caliper on the trailing side of the front wheel / leading side of the rear
    s = 1 if tag == "F" else -1; a0, a1 = np.radians([-36, 30]); r0, r1 = ro2*.70*1000, ro2*1.165*1000
    A = np.linspace(a0, a1, 9); pol = lambda r, a: (s*r*np.cos(a), r*np.sin(a))
    ol = [pol(r0+7, a0)+(c,)]+[pol(r1*(1-.035*abs(2*(u-a0)/(a1-a0)-1)**3), u) for u in A[0:]]+[pol(r0+7, a1)+(c,)]+[pol(r0-5*np.sin(np.pi*(u-a0)/(a1-a0)), u) for u in A[::-1][1:-1]]
    ol[1] = ol[1]+(c,); ol[9] = ol[9]+(c,)
    CL = Line([p[:2] for p in ol], True); yc = yo+.040
    def cd(q):
        d = CL.dist(q); rr = np.hypot(q[:, 0], q[:, 1]); w = yc-.012*(1-np.clip(d/14, 0, 1)**.8)**2
        for cx in np.radians([-21, -3, 15]):
            p0 = np.array(pol((r0+r1)/2+3, cx)); w = w+.0035*np.clip((23-np.hypot(*(q-p0).T))/3, 0, 1)
        return w-.006*np.exp(-((rr-(r0+r1)/2-34)/4)**2)
    put("caliper", "caliper", panel(ol, cd, gap=0, r=.004, deep=.085, grid=2.5, step=1.0, lift=mm, inward=(0, -1, 0)))

def build(OUT):
    wheel(OUT, "F", 0, .327, 264, .938, .250); wheel(OUT, "R", 2.67, .3485, 277, .945, .315)
    # ---- wing: section lofted across the car, tips swept up, centre raised
    sec = np.array([(0, .000), (.03, .017), (.09, .026), (.18, .025), (.28, .016), (.36, .006), (.395, .004), (.395, .001), (.34, -.002), (.24, -.008), (.13, -.014), (.05, -.013), (.01, -.008)])
    q = np.vstack([sec, sec[:1]]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; tt = np.linspace(0, t[-1], 90, endpoint=False); sec = np.stack([np.interp(tt, t, q[:, 0]), np.interp(tt, t, q[:, 1])], 1)
    ws = np.linspace(-.905, .905, 121); P = []
    A = lift(np.array([[1606., 138.], [1790., 100.]]), np.array([.90, .90])); x0, z0 = A[0, 0], A[0, 2]; ang = np.arctan2(A[1, 2]-z0, A[1, 0]-x0); ch = np.hypot(A[1, 0]-x0, A[1, 2]-z0)/.395
    for w in ws:
        u = abs(w)/.905; dz = .016*np.exp(-(u/.30)**4)-.010*np.exp(-((u-.55)/.22)**2); th = ang*(.45+.55*u**3); sc = ch*(1.0+.06*np.exp(-(u/.3)**4))
        P.append(np.stack([x0+.02*(1-u)+sc*(sec[:, 0]*np.cos(th)-sec[:, 1]*np.sin(th)), np.full(len(sec), w), z0+dz+sc*(sec[:, 0]*np.sin(th)+sec[:, 1]*np.cos(th))], 1))
    P = np.array(P); V, N, F = grid_mesh(P, closed_v=True); C = P.mean(1)
    if ((N.reshape(P.shape)-0)*(P-C[:, None])).sum() < 0: N = -N; F = F[:, ::-1]
    OUT["wing!"] = ("carbon", V, N, F)
    PY = [(1560,224,c),(1564,196),(1571,166),(1580,140),(1594,122),(1614,113),(1640,110),(1660,112.5),(1669,122,c),(1650,127),(1628,130),(1612,140),(1605,160),(1603,190),(1607,230,c)]
    PL = Line([p[:2] for p in PY], True)
    OUT["pylon"] = ("carbon",)+panel(PY, Depth([(1560,224,.44),(1600,120,.44),(1660,115,.44),(1607,230,.44)], 1e-5, rolls=[(PL, 9, .012)]), gap=.3, r=.001, deep=.03, inward=(0, -1, 0), sil=[PL])
    # ---- dark inner structure
    def box(x0, x1, w0, w1, z0, z1):
        v = np.array([(x, w, z) for x in (x0, x1) for w in (w0, w1) for z in (z0, z1)]); f = [(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]; return flat(v, f)
    OUT["floor!"] = ("under",)+join([box(-.75, 2.75, -.80, .80, .085, .12), box(-.75, -.42, -.55, .55, .11, .55), box(-.42, .42, -.50, .50, .11, .62), box(.42, .66, -.86, .86, .11, .60), box(1.78, 2.2, -.80, .80, .11, .72), box(2.2, 3.15, -.55, .55, .11, .72), box(3.15, 3.32, -.80, .80, .30, .70)])
    for tag, xc, R, r in (("F", 0, .327, .372), ("R", 2.67, .3485, .392)):
        V, N, F = revolve([(r, .93), (r+.012, .60), (r, .50), (.0001, .50)], 128, 30); a = V[F].mean(1); F = F[a[:, 2] > -.24]; OUT["liner"+tag] = ("under", V+[xc, 0, R], -N, F[:, ::-1])
    # ---- cabin
    from numpy import interp
    def seat(w0):
        path = np.array([(1.02,.30),(1.10,.265),(1.30,.245),(1.46,.27),(1.55,.36),(1.62,.55),(1.68,.75),(1.72,.90),(1.735,.99)]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; cs = CubicSpline(t, path); tt = np.linspace(0, t[-1], 60); C = cs(tt); d = cs(tt, 1); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1)
        hw = interp(tt/t[-1], [0, .2, .45, .62, .8, .9, 1], [.20, .24, .25, .25, .22, .14, .10]); wing = interp(tt/t[-1], [0, .3, .45, .7, .88, 1], [.06, .09, .12, .13, .07, .02]); u = np.linspace(-1, 1, 41)
        X = C[:, 0][:, None]-.36+nn[:, 0][:, None]*wing[:, None]*np.abs(u)**4; Z = C[:, 1][:, None]+nn[:, 1][:, None]*wing[:, None]*np.abs(u)**4; W = w0+hw[:, None]*u*(1-.12*np.abs(u)**6)
        return grid_mesh(np.stack([X, W, Z], 2), up=(-.5, 0, 1))
    OUT["seats!"] = ("alcantara",)+join([seat(.36), seat(-.36)])
    pads = []
    for w0 in (.36, -.36):
        for (x, z, l, h, a) in ((1.22, .285, .30, .035, .05), (1.60, .60, .035, .30, .22), (1.70, .86, .03, .13, .15)):
            u, v = np.meshgrid(np.linspace(0, np.pi, 24), np.linspace(0, 2*np.pi, 48), indexing="ij"); sg = lambda t, p: np.sign(t)*np.abs(t)**p
            E = np.stack([l/2*1.1*sg(np.sin(u)*np.cos(v), .5), .15*sg(np.sin(u)*np.sin(v), .5), h/2*1.1*sg(np.cos(u), .5)], 2); ca, sa = np.cos(a), np.sin(a); E = np.stack([ca*E[..., 0]+sa*E[..., 2], E[..., 1], -sa*E[..., 0]+ca*E[..., 2]], 2)
            V, N, F = grid_mesh(E, closed_v=True); 
            if (N*V).sum() < 0: N = -N; F = F[:, ::-1]
            pads.append((V+[x-.39, w0, z+.02], N, F))
    OUT["pads!"] = ("leather",)+join(pads)
    x = np.linspace(.42, .98, 40)-.16; w = np.linspace(-.78, .78, 60); X, Wd = np.meshgrid(x, w, indexing="ij"); hh = interp(X+.16, [.42, .60, .80, .90, .95, .98], [.72, .76, .775, .75, .68, .55])-.05*np.abs(Wd)**2+.03*np.exp(-((Wd+.36)/.16)**2-((X-.66)/.12)**2)
    OUT["dash!"] = ("alcantara",)+grid_mesh(np.stack([X, Wd, hh], 2), up=(.2, 0, 1))
    a = np.linspace(0, 2*np.pi, 96, endpoint=False); b = np.linspace(0, 2*np.pi, 20, endpoint=False); A_, B_ = np.meshgrid(a, b, indexing="ij"); rr = .165+.0155*np.cos(B_); sx = .0155*np.sin(B_); y = rr*np.cos(A_)*1.04; z = rr*np.sin(A_)*.92; ti = np.radians(24)
    OUT["steer!"] = ("alcantara",)+grid_mesh(np.stack([.80+sx*np.cos(ti)+z*np.sin(ti), -.36+y, .685+z*np.cos(ti)-sx*np.sin(ti)], 2), closed_u=True, closed_v=True)
    OUT["tub!"] = ("under",)+join([box(.5, 1.85, -.70, .70, .11, .20), box(1.78, 1.84, -.72, .72, .2, .80), box(.60, 1.75, -.07, .07, .2, .40)])
