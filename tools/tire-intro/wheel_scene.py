# FSE opening, second half: forged wheel + tyre + wet track, built around the rotor from tools/rotor-intro/rotor_scene.py.
# Blender -b --factory-startup -P wheel_scene.py -- --shots 1,5 --w 1600 --h 900 --samples 96 --maps ~/fse-tire/maps --out ~/fse-tire/out
import sys, os, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "rotor_scene.py")).read()
exec(compile(src[:src.index("# ───────────────────────── lights")], "rotor_scene.py", "exec"))   # rotor, materials, helpers
SHOTS = [int(x) for x in arg("--shots", "1").split(",")]
RW, RH = arg("--w", 1600, int), arg("--h", 900, int)
MAPS = os.path.expanduser(arg("--maps", "~/fse-tire/maps"))

R_T = 0.340; GROUND = -(R_T - 0.0035); YC = 0.006       # tyre radius, road height, tyre centre plane
def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mesh_np(name, co, quads, smooth=True, uv=None, attrs=None):
    me = bpy.data.meshes.new(name); nq = len(quads)
    me.vertices.add(len(co)); me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.loops.add(nq * 4); me.loops.foreach_set("vertex_index", quads.astype(np.int32).ravel())
    me.polygons.add(nq); me.polygons.foreach_set("loop_start", np.arange(0, nq * 4, 4, dtype=np.int32))
    try: me.polygons.foreach_set("loop_total", np.full(nq, 4, np.int32))
    except Exception: pass
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.full(nq, smooth))
    if uv is not None:
        l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", uv.astype(np.float32).ravel())
    for k, v in (attrs or {}).items():
        a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set("value", v.astype(np.float32).ravel())
    me.validate(); return me

# ───────── tyre ─────────
def spline(pts, n):
    P = np.array(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-2][None]])
def tyre_mesh(NA=3000):
    # half section (r, w) from crown to bead, w = distance from the centre plane
    half = [(0.3400, 0.0), (0.3397, 0.040), (0.3388, 0.080), (0.3368, 0.112), (0.3330, 0.1305), (0.3265, 0.1420), (0.3160, 0.1495),
            (0.3030, 0.1530), (0.2900, 0.1525), (0.2790, 0.1490), (0.2715, 0.1455), (0.2690, 0.1450), (0.2672, 0.1400), (0.2600, 0.1330)]
    h = spline(half, 60); d = np.r_[0, np.cumsum(np.hypot(*np.diff(h, axis=0).T))]
    s = np.arange(0, d[-1], 0.00065); h = np.stack([np.interp(s, d, h[:, 0]), np.interp(s, d, h[:, 1])], 1)
    prof = np.vstack([np.stack([h[::-1, 0], -h[::-1, 1]], 1), h[1:]])                    # front bead -> crown -> back bead
    arc = np.r_[-s[::-1], s[1:]]                                                         # lateral distance along the surface
    tn = np.gradient(prof, axis=0); tn /= np.linalg.norm(tn, axis=1)[:, None]
    nr, nw = tn[:, 1], -tn[:, 0]                                                         # outward normal (r, w)
    ang = np.arange(NA) * 2 * pi / NA; S = ang * R_T * 1000; A = arc * 1000              # mm
    Sg, Ag = S[None], A[:, None]
    def groove(dist, half_w, depth, wall=0.9): return depth * (1 - sst(half_w - wall * .35, half_w + wall, np.abs(dist)))
    H = np.zeros((len(A), NA))
    for c, w in ((-62, 4.4), (-21, 5.0), (22, 5.0), (64, 4.0)): H = np.maximum(H, groove(Ag - c, w, 6.4))
    P = 2 * pi * R_T * 1000 / 60
    def saw(x): return (x + P / 2) % P - P / 2
    aA = np.abs(Ag)
    bend = 11 * np.sin(np.clip((aA - 66) / 80, 0, 1) * pi / 2)
    sh = sst(70, 73, aA) * (1 - sst(141, 150, aA))                                       # shoulder slots run over the edge
    H = np.maximum(H, groove(saw(Sg - bend * 1.7 + np.where(Ag > 0, P / 2, 0)), 1.9, 5.2) * sh)
    for lo, hi, off, sl in ((-58, -33, 0, .55), (-16, 6, 9, -.45), (27, 47, 19, .55)):    # hooked sipes that stop inside the rib
        m = sst(lo, lo + 1.5, Ag) * (1 - sst(hi - 6, hi, Ag))
        H = np.maximum(H, groove(saw(Sg - sl * Ag - off - 3 * np.sin(Ag / 9)), 1.15, 4.6) * m)
    dr = H / 1000
    R = prof[:, 0][:, None] - dr * nr[:, None]; Wd = prof[:, 1][:, None] - dr * nw[:, None]
    co = np.stack([R * np.cos(ang)[None], YC + Wd, R * np.sin(ang)[None]], -1).reshape(-1, 3)
    M = len(A); i, j = np.mgrid[0:M - 1, 0:NA]; j2 = (j + 1) % NA
    q = np.stack([i * NA + j, (i + 1) * NA + j, (i + 1) * NA + j2, i * NA + j2], -1).reshape(-1, 4)
    front = prof[:, 1] < 0; v = np.where(front, (prof[:, 0] - .2665) / (.3295 - .2665), -5.0); v[prof[:, 0] > .3290] = 5.0
    u0, u1 = 1 - j / NA, 1 - (j + 1) / NA
    uv = np.stack([np.stack([u0, v[i]], -1), np.stack([u0, v[i + 1]], -1), np.stack([u1, v[i + 1]], -1), np.stack([u1, v[i]], -1)], 2).reshape(-1, 2)
    groove_a = np.repeat((dr / .0064)[..., None], 1, -1).ravel()
    tread = np.repeat((1 - sst(118, 134, np.abs(A)))[:, None], NA, 1).ravel()
    return mesh_np("Tyre", co, q, uv=uv, attrs={"groove": groove_a, "tread": tread})
def mat_rubber():
    mat = bpy.data.materials.new("Rubber"); nt, n, l = nodes_of(mat)
    out = N(n, 'ShaderNodeOutputMaterial'); b = N(n, 'ShaderNodeBsdfPrincipled'); l.new(b.outputs[0], out.inputs['Surface'])
    tc = N(n, 'ShaderNodeTexCoord'); uv = N(n, 'ShaderNodeUVMap')
    im = N(n, 'ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(MAPS, "sidewall.png")); im.image.colorspace_settings.name = 'Non-Color'; im.extension = 'CLIP'
    l.new(uv.outputs[0], im.inputs['Vector'])
    gr = N(n, 'ShaderNodeAttribute', attribute_name='groove'); tr = N(n, 'ShaderNodeAttribute', attribute_name='tread')
    n1 = N(n, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 900; n1.inputs['Detail'].default_value = 5
    n2 = N(n, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 14; n2.inputs['Detail'].default_value = 5
    # scuffing on the tread runs around the tyre: noise stretched along the rolling direction, in (angle, y)
    sep = N(n, 'ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sep.inputs[0])
    at = N(n, 'ShaderNodeMath', operation='ARCTAN2'); l.new(sep.outputs['Z'], at.inputs[0]); l.new(sep.outputs['X'], at.inputs[1])
    cb = N(n, 'ShaderNodeCombineXYZ'); l.new(at.outputs[0], cb.inputs['X']); 
    ym = N(n, 'ShaderNodeMath', operation='MULTIPLY'); ym.inputs[1].default_value = 40; l.new(sep.outputs['Y'], ym.inputs[0]); l.new(ym.outputs[0], cb.inputs['Y'])
    n3 = N(n, 'ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 22; n3.inputs['Detail'].default_value = 7; l.new(cb.outputs[0], n3.inputs['Vector'])
    for k in (n1, n2): l.new(tc.outputs['Object'], k.inputs['Vector'])
    ramp = N(n, 'ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = .3; ramp.inputs['From Max'].default_value = .75; ramp.inputs['To Min'].default_value = .011; ramp.inputs['To Max'].default_value = .030
    l.new(n2.outputs['Fac'], ramp.inputs['Value'])
    sc = N(n, 'ShaderNodeMapRange'); sc.inputs['From Min'].default_value = .45; sc.inputs['From Max'].default_value = .8; sc.inputs['To Max'].default_value = .035; l.new(n3.outputs['Fac'], sc.inputs['Value'])
    sc2 = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(sc.outputs[0], sc2.inputs[0]); l.new(tr.outputs['Fac'], sc2.inputs[1])
    add = N(n, 'ShaderNodeMath', operation='ADD'); l.new(ramp.outputs[0], add.inputs[0]); l.new(sc2.outputs[0], add.inputs[1])
    dk = N(n, 'ShaderNodeMapRange'); dk.inputs['To Min'].default_value = 1; dk.inputs['To Max'].default_value = .25; l.new(gr.outputs['Fac'], dk.inputs['Value'])
    mu = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(add.outputs[0], mu.inputs[0]); l.new(dk.outputs[0], mu.inputs[1])
    cc = N(n, 'ShaderNodeCombineColor'); [l.new(mu.outputs[0], cc.inputs[c]) for c in ('Red', 'Green', 'Blue')]; l.new(cc.outputs[0], b.inputs['Base Color'])
    rr = N(n, 'ShaderNodeMapRange'); rr.inputs['From Min'].default_value = .3; rr.inputs['From Max'].default_value = .7; rr.inputs['To Min'].default_value = .40; rr.inputs['To Max'].default_value = .60; l.new(n2.outputs['Fac'], rr.inputs['Value'])
    rl = N(n, 'ShaderNodeMath', operation='MULTIPLY_ADD'); rl.inputs[1].default_value = -.22; l.new(im.outputs['Color'], rl.inputs[0]); l.new(rr.outputs[0], rl.inputs[2]); l.new(rl.outputs[0], b.inputs['Roughness'])
    b1 = N(n, 'ShaderNodeBump'); b1.inputs['Strength'].default_value = 1; b1.inputs['Distance'].default_value = .0022; l.new(im.outputs['Color'], b1.inputs['Height'])
    b2 = N(n, 'ShaderNodeBump'); b2.inputs['Strength'].default_value = .35; b2.inputs['Distance'].default_value = .0003; l.new(n1.outputs['Fac'], b2.inputs['Height']); l.new(b1.outputs[0], b2.inputs['Normal'])
    b3 = N(n, 'ShaderNodeBump'); b3.inputs['Distance'].default_value = .0005; l.new(tr.outputs['Fac'], b3.inputs['Strength']); l.new(n3.outputs['Fac'], b3.inputs['Height']); l.new(b2.outputs[0], b3.inputs['Normal'])
    l.new(b3.outputs[0], b.inputs['Normal'])
    return mat

# ───────── rim: lathe-turned barrel + ten forged spokes that split in two, fused with a fine remesh so every corner has a real fillet ─────────
M_RIM = mat_metal("RimSatin", (0.20, 0.205, 0.215), rough=0.27, bevel_r=0.0008)
M_LIP = mat_metal("RimCut", (0.50, 0.51, 0.53), rough=0.22, radial_aniso=0.6, bevel_r=0.0005)
M_NUT = mat_metal("NutRed", (0.46, 0.010, 0.012), rough=0.28, radial_aniso=0.35, bevel_r=0.0007)
rim = bpy.data.objects.new("Rim", None); link(rim); spin = bpy.data.objects.new("Spin", None); link(spin); rim.parent = spin
tyre_e = bpy.data.objects.new("TyreE", None); link(tyre_e); tyre_e.parent = spin
def bar(bm, path):
    """path: list of (point2d xz, tangent2d, half width, y front, y back). I-beam section with a milled channel in the face."""
    rings = []
    for (px, pz), (tx, tz), hw, yf, yb in path:
        nx, nz = -tz, tx; c = min(hw * .42, .0035); ch = hw * .46; cd = min(.0035, hw * .5)
        sec = [(-hw, yb), (-hw, yf + c), (-hw + c, yf), (-ch, yf), (-ch * .62, yf + cd), (ch * .62, yf + cd), (ch, yf), (hw - c, yf), (hw, yf + c), (hw, yb)]
        rings.append([bm.verts.new((px + nx * a, y, pz + nz * a)) for a, y in sec])
    for A, B in zip(rings, rings[1:]):
        for k in range(len(A)): bm.faces.new((A[k], A[(k + 1) % len(A)], B[(k + 1) % len(A)], B[k]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
def spoke_face(r):   # concave: deep at the hub, out to the lip
    t = np.clip((r - .045) / (.252 - .045), 0, 1); return -.092 - .038 * t ** 1.7 + .010 * np.sin(t * pi)
def spoke_back(r):
    t = np.clip((r - .045) / (.252 - .045), 0, 1); return -.0655 - .040 * t ** 1.2
bm = bmesh.new(); NS_ = 10
for k in range(NS_):
    a = 2 * pi * (k + .5) / NS_ + pi / 2
    def at(r, off):
        ang = a + off / r; return (r * cos(ang), r * sin(ang))
    tr = []
    for r in np.linspace(.040, .172, 12):
        hw = .0135 - .0035 * float(sst(.05, .15, r)); tr.append((at(r, 0), (cos(a), sin(a)), hw, float(spoke_face(r)), float(spoke_back(r))))
    bar(bm, tr)
    for sg in (-1, 1):
        pts = []
        for r in np.linspace(.140, .254, 16):
            off = sg * (.0035 + .0335 * float(sst(.135, .262, r)) ** 1.0); pts.append((r, np.array(at(r, off))))
        path = []
        for q_, (r, p) in enumerate(pts):
            t = pts[min(q_ + 1, 15)][1] - pts[max(q_ - 1, 0)][1]; t /= np.linalg.norm(t)
            path.append((tuple(p), tuple(t), .0064 + .0022 * float(sst(.225, .254, r)), float(spoke_face(r)), float(spoke_back(r))))
        bar(bm, path)
revolve_bm(bm, [(.0375, -.0655), (.0375, -.0935), (.0395, -.0955), (.056, -.0955), (.060, -.0925), (.0615, -.0655)], seg=180)
revolve_bm(bm, [(.2470, -.1180), (.2520, -.1300), (.2560, -.1300), (.2560, -.0950), (.2470, -.0950)], seg=360)
star = new_obj("Star", finish(bm, "Star"), M_RIM, rim)
m = star.modifiers.new("rm", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .00085
m2 = star.modifiers.new("sm", 'SMOOTH'); m2.factor = .5; m2.iterations = 5
barrel = [(.2660, -.1445), (.2668, -.1425), (.2668, -.1395), (.2640, -.1375), (.2560, -.1290), (.2545, -.1100), (.2430, -.0900), (.2400, -.0400), (.2400, .0900), (.2530, .1150), (.2560, .1410), (.2660, .1500), (.2660, .1560),
          (.2600, .1560), (.2500, .1430), (.2480, .1180), (.2350, .0930), (.2350, -.0420), (.2385, -.0930), (.2500, -.1130), (.2515, -.1290), (.2590, -.1380), (.2610, -.1445)]
new_obj("Barrel", revolve("Barrel", barrel, seg=360), M_RIM, rim)
new_obj("Lip", revolve("Lip", [(.2598, -.14455), (.2608, -.1456), (.2658, -.1456), (.2669, -.1446), (.2669, -.1440), (.2598, -.1440)], seg=360), M_LIP, rim)
# centre-lock nut: toothed collar, dished face, locking pin
bm = bmesh.new(); revolve_bm(bm, [(.0155, -.0900), (.0155, -.1060), (.0175, -.1120), (.0285, -.1120), (.0310, -.1095), (.0325, -.1010), (.0372, -.0975), (.0372, -.0900)], seg=180)
nut = new_obj("Nut", finish(bm, "Nut"), M_NUT, rim)
bm = bmesh.new()
for k in range(12): cyl_bm(bm, .0335 * cos(2 * pi * k / 12), .0335 * sin(2 * pi * k / 12), .0040, -.1200, -.0990, seg=24)
cm = bpy.data.meshes.new("nutc"); bm.to_mesh(cm); bm.free(); boolean_cut(nut, cm)
new_obj("Pin", revolve("Pin", [(.0001, -.1080), (.0085, -.1080), (.0100, -.1065), (.0100, -.1000), (.0150, -.0990), (.0150, -.0900), (.0001, -.0900)], seg=96), M_STEEL, rim)
# valve
bm = bmesh.new(); va = pi / 2 + 2 * pi / NS_ * .5 * 0 + pi / NS_ * 0
revolve_bm(bm, [(.0001, -.1390), (.0032, -.1390), (.0036, -.1380), (.0036, -.1290), (.0050, -.1280), (.0050, -.1180), (.0001, -.1180)], seg=24, center=(.2440 * cos(va), .2440 * sin(va)))
new_obj("Valve", finish(bm, "Valve"), M_BACK, rim)
tyre = new_obj("Tyre", tyre_mesh(), mat_rubber(), tyre_e)
print("TYRE", len(tyre.data.polygons), round(time.time() - T_START, 1))

# ───────── wet track ─────────
Hm = np.load(os.path.join(MAPS, "asphalt.npz"))["h"] / 1000.0; HN = Hm.shape[0]
def samp(x, y):
    u, v = (x % 1) * HN, (y % 1) * HN; i, j = np.floor(v).astype(int), np.floor(u).astype(int); fv, fu = v - i, u - j
    g = lambda a, b: Hm[a % HN, b % HN]
    return (g(i, j) * (1 - fu) + g(i, j + 1) * fu) * (1 - fv) + (g(i + 1, j) * (1 - fu) + g(i + 1, j + 1) * fu) * fv
def water(x, y):     # slow hills and hollows: puddles collect in the hollows (metres above mean road)
    w = (np.sin(x * 2.1 + 1.2 * np.sin(y * 1.7)) + np.sin(y * 2.9 + 1.4 * np.sin(x * 1.3) + 1) + .6 * np.sin(x * 5.3 + y * 3.1) + .4 * np.sin(y * 9.1 - x * 4.2)) / 3
    p = lambda cx, cy, rx, ry, h: h * np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** 1.5)
    return -.0011 + .0012 * w + p(.12, -.62, .62, .36, .0030) + p(-.75, -.10, .42, .30, .0024) + p(.9, .5, .5, .4, .002)
def road(name, x0, x1, y0, y1, step, zoff=0.0):
    xs, ys = np.arange(x0, x1, step), np.arange(y0, y1, step); X, Y = np.meshgrid(xs, ys)
    h = samp(X, Y); w = water(X, Y); z = np.maximum(h, w); wet = sst(-.00015, .00025, w - h)
    co = np.stack([X, Y, z + zoff], -1).reshape(-1, 3); nx = len(xs); i, j = np.mgrid[0:len(ys) - 1, 0:nx - 1]
    q = np.stack([i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j], -1).reshape(-1, 4)
    return mesh_np(name, co, q, attrs={"wet": wet})
def mat_road(far=False):
    mat = bpy.data.materials.new("Road" + str(far)); nt, n, l = nodes_of(mat)
    out = N(n, 'ShaderNodeOutputMaterial'); b = N(n, 'ShaderNodeBsdfPrincipled'); l.new(b.outputs[0], out.inputs['Surface'])
    tc = N(n, 'ShaderNodeNewGeometry')
    im = N(n, 'ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(MAPS, "asphalt_tint.png")); im.image.colorspace_settings.name = 'Non-Color'; l.new(tc.outputs['Position'], im.inputs['Vector'])
    big = N(n, 'ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 1.7; big.inputs['Detail'].default_value = 6; l.new(tc.outputs['Position'], big.inputs['Vector'])
    mr = N(n, 'ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .008; mr.inputs['To Max'].default_value = .085; l.new(im.outputs['Color'], mr.inputs['Value'])
    bg_ = N(n, 'ShaderNodeMapRange'); bg_.inputs['From Min'].default_value = .3; bg_.inputs['From Max'].default_value = .7; bg_.inputs['To Min'].default_value = .55; bg_.inputs['To Max'].default_value = 1.1; l.new(big.outputs['Fac'], bg_.inputs['Value'])
    mu = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(mr.outputs[0], mu.inputs[0]); l.new(bg_.outputs[0], mu.inputs[1])
    cc = N(n, 'ShaderNodeCombineColor'); [l.new(mu.outputs[0], cc.inputs[c]) for c in ('Red', 'Green', 'Blue')]; l.new(cc.outputs[0], b.inputs['Base Color'])
    ro = N(n, 'ShaderNodeMapRange'); ro.inputs['From Min'].default_value = .35; ro.inputs['From Max'].default_value = .65; ro.inputs['To Min'].default_value = .20; ro.inputs['To Max'].default_value = .48; l.new(big.outputs['Fac'], ro.inputs['Value'])
    if not far:
        wt = N(n, 'ShaderNodeAttribute', attribute_name='wet')
        mx = N(n, 'ShaderNodeMix', data_type='FLOAT'); l.new(wt.outputs['Fac'], mx.inputs['Factor']); l.new(ro.outputs[0], mx.inputs['A']); mx.inputs['B'].default_value = .035; l.new(mx.outputs['Result'], b.inputs['Roughness'])
        nn = N(n, 'ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 1400; nn.inputs['Detail'].default_value = 4; l.new(tc.outputs['Position'], nn.inputs['Vector'])
        inv = N(n, 'ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1; l.new(wt.outputs['Fac'], inv.inputs[1])
        bp = N(n, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = .0003; l.new(inv.outputs[0], bp.inputs['Strength']); l.new(nn.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    else:
        l.new(ro.outputs[0], b.inputs['Roughness'])
        hi = N(n, 'ShaderNodeTexImage'); hi.image = bpy.data.images.load(os.path.join(MAPS, "asphalt_h.png")); hi.image.colorspace_settings.name = 'Non-Color'; l.new(tc.outputs['Position'], hi.inputs['Vector'])
        bp = N(n, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = .0030; bp.inputs['Strength'].default_value = .8; l.new(hi.outputs['Color'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return mat

# ───────── lights ─────────
world = bpy.data.worlds.new("World"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0, 0, 0, 1)
LIGHTS = {}
def panel(name, sx, sz, loc, color, strength, at=(0, 0, 0)):
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-sx / 2, 0, -sz / 2), (sx / 2, 0, -sz / 2), (sx / 2, 0, sz / 2), (-sx / 2, 0, sz / 2))])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); mt = mat_emit(name + "_m", color, strength)
    o = new_obj(name, me, mt); o.location = loc; o.visible_camera = False
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('Y', 'Z').to_euler()
    nt = mt.node_tree; em = [x for x in nt.nodes if x.bl_idname == 'ShaderNodeEmission'][0]      # soft edges, so puddles never mirror a hard rectangle
    g = N(nt.nodes, 'ShaderNodeTexCoord'); sp = N(nt.nodes, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Object'], sp.inputs[0]); fac = None
    for ax, size in (('X', sx), ('Z', sz)):
        ab = N(nt.nodes, 'ShaderNodeMath', operation='ABSOLUTE'); nt.links.new(sp.outputs[ax], ab.inputs[0])
        mr = N(nt.nodes, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); mr.inputs['From Min'].default_value = size / 2; mr.inputs['From Max'].default_value = 0; nt.links.new(ab.outputs[0], mr.inputs['Value'])
        if fac is None: fac = mr.outputs[0]
        else:
            mm = N(nt.nodes, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(fac, mm.inputs[0]); nt.links.new(mr.outputs[0], mm.inputs[1]); fac = mm.outputs[0]
    ml = N(nt.nodes, 'ShaderNodeMath', operation='MULTIPLY'); ml.inputs[1].default_value = strength * 2.6; nt.links.new(fac, ml.inputs[0]); nt.links.new(ml.outputs[0], em.inputs['Strength'])
    LIGHTS[name] = (o, [x for x in mt.node_tree.nodes if x.bl_idname == 'ShaderNodeEmission'][0]); return o

cam_data = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_data); link(cam); scene.camera = cam
cam_data.sensor_fit = 'VERTICAL'; cam_data.sensor_height = 36; cam_data.sensor_width = 64
cam_data.clip_start = .004; cam_data.dof.use_dof = True
def look(pos, at, lens, focus, fstop, f):
    cam.location = pos; cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam_data.lens = lens; cam_data.dof.focus_distance = (Vector(focus) - Vector(pos)).length; cam_data.dof.aperture_fstop = fstop
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

# ───────── render settings ─────────
cy = scene.cycles
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = (d.type == 'METAL')
    cy.device = 'GPU' if any(d.type == 'METAL' for d in prefs.devices) else 'CPU'
except Exception as e: print("GPU setup failed, CPU:", e)
cy.samples = SAMPLES; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02; cy.use_denoising = True
cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.sample_clamp_indirect = 6.0
scene.render.use_motion_blur = True; scene.render.motion_blur_shutter = 0.5
for o in bpy.data.objects:
    try: o.cycles.motion_steps = 5
    except Exception: pass
scene.render.resolution_x = RW; scene.render.resolution_y = RH; scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'OPEN_EXR'; scene.render.image_settings.color_depth = '16'
scene.view_settings.view_transform = 'Standard'
exec(compile(open(os.path.join(HERE, arg("--scene", "shots.py"))).read(), "scene", "exec"))

