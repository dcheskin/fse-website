# FSE "S draws itself" loader: five 3D looks, rendered with Cycles. Reuses the rotor from tools/rotor-intro/rotor_scene.py.
# Blender -b --factory-startup -P scene.py -- --shots 1a,1b,1c --res 1080 --samples 128 --out ~/fse-s/out
import sys, os, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "rotor_scene.py")).read()
exec(compile(src[:src.index("# ───────────────────────── lights")], "rotor_scene.py", "exec"))   # rotor, materials, helpers
SHOTS = arg("--shots", "1a").split(",")
rnd = np.random.default_rng(11)

# ───────── helpers ─────────
def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grid_mesh(name, co, close_u=False, close_v=True, caps=False, attrs=None, sharp=38):
    """co[n, m, 3]: n rings along the path, m points round the section."""
    n, m = co.shape[:2]; nu = n if close_u else n - 1; mv = m if close_v else m - 1
    i, j = np.mgrid[0:nu, 0:mv]; i2 = (i + 1) % n; j2 = (j + 1) % m
    q = np.stack([i * m + j, i2 * m + j, i2 * m + j2, i * m + j2], -1).reshape(-1, 4); nq = len(q)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * m); me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.loops.add(nq * 4); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel())
    me.polygons.add(nq); me.polygons.foreach_set("loop_start", np.arange(0, nq * 4, 4, dtype=np.int32))
    try: me.polygons.foreach_set("loop_total", np.full(nq, 4, np.int32))
    except Exception: pass
    me.update(calc_edges=True)
    for k, v in (attrs or {}).items():
        a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set("value", np.asarray(v, np.float32).ravel())
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    if caps and not close_u:
        bm.faces.new([bm.verts[j] for j in range(m)]); bm.faces.new([bm.verts[(n - 1) * m + j] for j in reversed(range(m))])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    try: me.set_sharp_from_angle(angle=radians(sharp))
    except Exception: pass
    return me
def set_attr(me, name, v):
    a = me.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set("value", np.asarray(v, np.float32).ravel())
def vco(me):
    c = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c); return c.reshape(-1, 3)

# ───────── the S: one stroke, flat bars + half-round turns, leaning 12° (same geometry as the 2D mark) ─────────
K = 0.0027; SHEAR = math.tan(radians(12))
def s_path(step=0.0004, scale=1.0):
    pts = [np.stack([np.linspace(150, 86, 400), np.full(400, 52.)], 1)]
    th = np.radians(np.linspace(-90, -270, 700)); pts.append(np.stack([86 + 24 * np.cos(th), 76 + 24 * np.sin(th)], 1)[1:])
    pts.append(np.stack([np.linspace(86, 114, 200), np.full(200, 100.)], 1)[1:])
    th = np.radians(np.linspace(-90, 90, 700)); pts.append(np.stack([114 + 24 * np.cos(th), 124 + 24 * np.sin(th)], 1)[1:])
    pts.append(np.stack([np.linspace(114, 50, 400), np.full(400, 148.)], 1)[1:])
    p = np.vstack(pts); z = (100 - p[:, 1]) * K; x = (p[:, 0] - 100) * K + SHEAR * z
    P = np.stack([x, z], 1) * scale; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = np.arange(0, d[-1], step * scale)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1), s
def frames2(P):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    return T, np.stack([-T[:, 1], T[:, 0]], 1)          # tangent, left normal (in the XZ plane)
def sweep(name, P, prof, f0=0.0, f1=1.0, caps=True, attrs=None, sharp=38, close_v=True):
    """prof[m, 2] = (across the stroke, depth along Y; -Y faces the camera)."""
    n = len(P); a, b = int(f0 * (n - 1)), max(int(f1 * (n - 1)), int(f0 * (n - 1)) + 2)
    T, Nn = frames2(P); Pp, Np = P[a:b + 1], Nn[a:b + 1]
    co = np.zeros((len(Pp), len(prof), 3))
    co[..., 0] = Pp[:, None, 0] + prof[None, :, 0] * Np[:, None, 0]
    co[..., 2] = Pp[:, None, 1] + prof[None, :, 0] * Np[:, None, 1]
    co[..., 1] = prof[None, :, 1]
    at = {k: np.repeat(np.asarray(v)[a:b + 1, None], len(prof), 1) for k, v in (attrs or {}).items()}
    return grid_mesh(name, co, caps=caps, attrs=at, sharp=sharp, close_v=close_v)
def rrect(w, y0, y1, r, k=10):
    c = []; hw = w / 2
    for cx, cy, a0 in ((hw - r, y1 - r, 0), (-hw + r, y1 - r, 90), (-hw + r, y0 + r, 180), (hw - r, y0 + r, 270)):
        for t in np.radians(np.linspace(a0, a0 + 90, k)): c.append((cx + r * np.cos(t), cy + r * np.sin(t)))
    return np.array(c)
def circle(r, m, y=0.0):
    t = np.linspace(0, 2 * pi, m, endpoint=False); return np.stack([r * np.cos(t), y + r * np.sin(t)], 1)
SP, SS = s_path(); SLEN = SS[-1]
W_S = 17 * K                                              # stroke width, 46 mm

# ───────── materials ─────────
def principled(name):
    mat = bpy.data.materials.new(name); nt, n, l = nodes_of(mat)
    out = N(n, 'ShaderNodeOutputMaterial'); b = N(n, 'ShaderNodeBsdfPrincipled'); l.new(b.outputs[0], out.inputs['Surface'])
    return mat, n, l, b
def ramp(n, stops):
    r = N(n, 'ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for el, (p, c) in zip(e, stops): el.position = p; el.color = (*c, 1)
    return r
def mat_titanium():
    """Burnt titanium: colour follows the 'tint' attribute (0 = bare metal, 1 = on the weld)."""
    mat, n, l, b = principled("Titanium"); b.inputs['Metallic'].default_value = 1
    at = N(n, 'ShaderNodeAttribute', attribute_name='tint'); tc = N(n, 'ShaderNodeTexCoord')
    nz = N(n, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 55; nz.inputs['Detail'].default_value = 5; l.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = N(n, 'ShaderNodeMath', operation='MULTIPLY_ADD'); ad.inputs[1].default_value = .22; l.new(nz.outputs['Fac'], ad.inputs[0]); l.new(at.outputs['Fac'], ad.inputs[2])
    sb = N(n, 'ShaderNodeMath', operation='SUBTRACT'); sb.inputs[1].default_value = .11; sb.use_clamp = True; l.new(ad.outputs[0], sb.inputs[0])
    r = ramp(n, [(0, (.58, .56, .54)), (.16, (.70, .62, .44)), (.30, (.80, .58, .24)), (.44, (.72, .34, .16)), (.56, (.50, .14, .56)),
                 (.68, (.12, .18, .80)), (.80, (.14, .46, .88)), (.90, (.52, .72, .82)), (1, (.70, .70, .70))])
    l.new(sb.outputs[0], r.inputs['Fac']); l.new(r.outputs['Color'], b.inputs['Base Color'])
    # brushed along the tube: fine streaks in roughness and bump
    st = N(n, 'ShaderNodeTexNoise'); st.inputs['Scale'].default_value = 900; st.inputs['Detail'].default_value = 3; l.new(tc.outputs['Object'], st.inputs['Vector'])
    mr = N(n, 'ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .16; mr.inputs['To Max'].default_value = .34; l.new(st.outputs['Fac'], mr.inputs['Value']); l.new(mr.outputs[0], b.inputs['Roughness'])
    bp = N(n, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .08; bp.inputs['Distance'].default_value = .00006; l.new(st.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return mat
def mat_hot_steel():
    """Forged steel that glows by the 'heat' attribute (0 cold, 1 white-hot)."""
    mat, n, l, b = principled("HotSteel"); b.inputs['Metallic'].default_value = 1
    at = N(n, 'ShaderNodeAttribute', attribute_name='heat'); tc = N(n, 'ShaderNodeTexCoord')
    nz = N(n, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 420; nz.inputs['Detail'].default_value = 8; l.new(tc.outputs['Object'], nz.inputs['Vector'])
    big = N(n, 'ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 45; big.inputs['Detail'].default_value = 4; l.new(tc.outputs['Object'], big.inputs['Vector'])
    cr = ramp(n, [(.3, (.34, .33, .32)), (.7, (.52, .51, .50))]); l.new(big.outputs['Fac'], cr.inputs['Fac']); l.new(cr.outputs['Color'], b.inputs['Base Color'])
    mr = N(n, 'ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .16; mr.inputs['To Max'].default_value = .36; l.new(nz.outputs['Fac'], mr.inputs['Value']); l.new(mr.outputs[0], b.inputs['Roughness'])
    bp = N(n, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .18; bp.inputs['Distance'].default_value = .00012; l.new(nz.outputs['Fac'], bp.inputs['Height'])
    bev = bevel_normal(n, l, .0015); l.new(bev.outputs['Normal'], bp.inputs['Normal']); l.new(bp.outputs[0], b.inputs['Normal'])
    # scale flakes cool faster: the glow is mottled
    hm = N(n, 'ShaderNodeMath', operation='MULTIPLY_ADD'); hm.inputs[1].default_value = .10; l.new(nz.outputs['Fac'], hm.inputs[0]); l.new(at.outputs['Fac'], hm.inputs[2])
    hs = N(n, 'ShaderNodeMath', operation='SUBTRACT'); hs.inputs[1].default_value = .05; hs.use_clamp = True; l.new(hm.outputs[0], hs.inputs[0])
    tm = N(n, 'ShaderNodeMapRange'); tm.inputs['To Min'].default_value = 750; tm.inputs['To Max'].default_value = 2300; l.new(hs.outputs[0], tm.inputs['Value'])
    bb = N(n, 'ShaderNodeBlackbody'); l.new(tm.outputs[0], bb.inputs['Temperature']); l.new(bb.outputs[0], b.inputs['Emission Color'])
    pw = N(n, 'ShaderNodeMath', operation='POWER'); pw.inputs[1].default_value = 3.2; l.new(hs.outputs[0], pw.inputs[0])
    ml = N(n, 'ShaderNodeMath', operation='MULTIPLY'); ml.inputs[1].default_value = 55; l.new(pw.outputs[0], ml.inputs[0]); l.new(ml.outputs[0], b.inputs['Emission Strength'])
    return mat
def mat_milled():
    """Freshly milled aluminium: bright, fine feed lines."""
    mat, n, l, b = principled("AlMilled"); b.inputs['Metallic'].default_value = 1; b.inputs['Base Color'].default_value = (.90, .905, .91, 1)
    tc = N(n, 'ShaderNodeTexCoord'); mp = N(n, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 40); l.new(tc.outputs['Object'], mp.inputs[0])
    w = N(n, 'ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 60; w.inputs['Detail'].default_value = 3; l.new(mp.outputs[0], w.inputs['Vector'])
    mr = N(n, 'ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .09; mr.inputs['To Max'].default_value = .20; l.new(w.outputs['Fac'], mr.inputs['Value']); l.new(mr.outputs[0], b.inputs['Roughness'])
    bp = N(n, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .12; bp.inputs['Distance'].default_value = .00004; l.new(w.outputs['Fac'], bp.inputs['Height'])
    bev = bevel_normal(n, l, .0004); l.new(bev.outputs['Normal'], bp.inputs['Normal']); l.new(bp.outputs[0], b.inputs['Normal'])
    return mat
M_CHROME = mat_metal("Chrome", (.93, .93, .94), rough=.045, bevel_r=.0012)
M_TI = mat_titanium(); M_HOT = mat_hot_steel()
M_SOOT = mat_plain("Soot", (.012, .011, .010), rough=.75, metallic=.3)
M_LASER = mat_emit("Laser", (1.0, .02, .0), 14.0)
M_WHITEHOT = mat_emit("WhiteHot", (1.0, .72, .38), 60.0)
M_AL_FACE = mat_metal("AlFace", (.035, .035, .040), rough=.30, radial_aniso=.6, bevel_r=.0005)
for _n in M_AL_FACE.node_tree.nodes:
    if _n.bl_idname == "ShaderNodeTexNoise" and abs(_n.inputs["Scale"].default_value - 60) < 1: _n.inputs["Scale"].default_value = 1400
M_AL_MILL = mat_milled()
M_TIN = mat_metal("TiN", (.83, .60, .22), rough=.20, bevel_r=.0003)
M_HOLDER = mat_metal("Holder", (.10, .10, .105), rough=.32, radial_aniso=.5)

GROUPS = {}
# ───────── rotor group ─────────
GROUPS['rotor'] = [o for o in bpy.data.objects if o.type == 'MESH']
def set_heat(h):
    for o in [rotor] + list(rotor.children_recursive): o["heat"] = h

# ───────── chrome / hot S bar ─────────
def s_bar(name, mat, f1=1.0, depth=.030, heat_fn=None):
    prof = rrect(W_S, -depth / 2, depth / 2, .005)
    at = {'heat': heat_fn(SS)} if heat_fn else None
    return new_obj(name, sweep(name, SP, prof, 0, f1, attrs=at), mat)
def s_tube(name, mat, r, y, f0, f1, m=20):
    return new_obj(name, sweep(name, SP, circle(r, m, y), f0, f1, sharp=80), mat)
def head_xy(f): i = int(f * (len(SP) - 1)); return SP[i], frames2(SP)[0][i]
def ball(name, mat, r, loc):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = new_obj(name, me, mat); o.location = loc; return o

# ───────── titanium exhaust ─────────
R_PIPE = W_S / 2
def exhaust_pipe(name, f1=1.0, m=384):
    """Pie-cut pipe along the S: a weld bead every 15° on the bends, heat colours bleeding out of each weld."""
    arc = pi * 24 * K; ln = 64 * K; mid = 28 * K
    welds = [0.004, ln * .5, ln] + [ln + arc * k / 12 for k in range(1, 13)] + [ln + arc + mid * .5] + [ln + arc + mid + arc * k / 12 for k in range(0, 13)] + [ln * 1.5 + 2 * arc + mid]
    # sheared path is a little longer than the unsheared one: rescale the weld positions to the real length
    welds = np.array(welds) * SLEN / (2 * ln + 2 * arc + mid)
    step = 4; P = SP[::1]; n = int(f1 * (len(P) - 1)) + 1; P = P[:n]; s = SS[:n]
    w = np.abs(s[:, None] - welds[None]).min(1)                                         # metres to the nearest weld
    T, Nn = frames2(P); th = np.linspace(0, 2 * pi, m, endpoint=False)
    # stack-of-dimes: the bead is a row of overlapping puddles round the tube
    pud = .5 + .5 * np.cos(2 * pi * (th[None] * R_PIPE / .0026 + (s[:, None] * 0)))
    wj = w[:, None] + .0006 * (pud - .5)
    bead = .00075 * np.exp(-(wj / .0019) ** 2) * (.72 + .28 * pud)
    r = R_PIPE + bead
    co = np.zeros((n, m, 3)); c, sn = np.cos(th)[None], np.sin(th)[None]
    co[..., 0] = P[:, None, 0] + r * c * Nn[:, None, 0]; co[..., 2] = P[:, None, 1] + r * c * Nn[:, None, 1]; co[..., 1] = r * sn
    # inside of a bend runs hotter: more colour there
    kap = np.gradient(np.unwrap(np.arctan2(T[:, 1], T[:, 0]))) / np.gradient(s); kap = np.convolve(kap, np.ones(81) / 81, 'same')
    inner = np.clip(kap[:, None] * c * R_PIPE * 4.0, -1, 1) * .5 + .5
    reach = .0095 + .008 * inner
    tint = np.clip(1 - wj / reach, 0, 1) ** .8
    me = grid_mesh(name, co, caps=False, attrs={'tint': tint}, sharp=80)
    return new_obj(name, me, M_TI)
def exhaust_tip(name):
    """Double-wall tip, rolled lip. Local axis Y, the mouth at -Y."""
    L = .105
    prof = [(R_PIPE, .012), (R_PIPE, 0), (R_PIPE + .0005, -.004), (.0300, -.022), (.0338, -.032), (.0345, -.040), (.0345, -L + .006),
            (.0352, -L + .003), (.0362, -L + .0012), (.0366, -L - .0010), (.0360, -L - .0030), (.0345, -L - .0040), (.0325, -L - .0034), (.0312, -L - .0016), (.0306, -L + .002),
            (.0304, -L + .012), (.0304, -.030), (.0222, -.006), (.0222, .012)]
    o = new_obj(name, revolve(name, prof, seg=256), M_TI)
    y = vco(o.data)[:, 1]; rr = np.hypot(vco(o.data)[:, 0], vco(o.data)[:, 2])
    t = np.clip(1 - (y + L + .004) / .085, 0, 1) ** 1.25 * .86                           # blued at the mouth, straw further back
    t = np.maximum(t, np.clip(1 - np.abs(y) / .006, 0, 1))                               # weld to the pipe
    set_attr(o.data, 'tint', t)
    inner = new_obj(name + "In", revolve(name + "In", [(.0001, .010), (.0221, .010), (.0221, -.0065), (.0303, -.0305), (.0303, -L + .010), (.0298, -L + .010), (.0298, -.030), (.0216, -.006), (.0216, .0095), (.0001, .0095)], seg=128), M_SOOT, o)
    # perforated core you see when you look in
    bm = bmesh.new(); revolve_bm(bm, [(.0150, -.070), (.0158, -.070), (.0158, .010), (.0150, .010)], seg=96)
    core = new_obj(name + "Core", finish(bm, name + "Core"), M_HOLDER, o)
    bm = bmesh.new()
    for k in range(18):
        for j in range(9):
            a = 2 * pi * (k + .5 * (j % 2)) / 18; d = Vector((cos(a), 0, sin(a))); yc = -.064 + j * .0075
            mtx = Matrix.Translation(Vector((0, yc, 0)) + d * .0154) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=.0019, radius2=.0019, depth=.006, matrix=mtx)
    cm = bpy.data.meshes.new("corecut"); bm.to_mesh(cm); bm.free(); boolean_cut(core, cm)
    return o
def orient_tip(o, f):
    p, t = head_xy(f); o.location = (p[0], 0, p[1])
    o.rotation_euler = Vector((-t[0], 0, -t[1])).to_track_quat('Y', 'Z').to_euler()      # local -Y (the mouth) points along travel
def stub_pipe(name, parent):
    bm = bmesh.new(); revolve_bm(bm, [(R_PIPE - .0012, .010), (R_PIPE, .010), (R_PIPE, .40), (R_PIPE - .0012, .40)], seg=192)
    o = new_obj(name, finish(bm, name), M_TI, parent); y = vco(o.data)[:, 1]
    set_attr(o.data, 'tint', np.clip(1 - (y - .010) / .05, 0, 1) * .5); return o

# ───────── rubber: the S laid down as a tyre mark on asphalt ─────────
MAPS = os.path.expanduser(arg("--maps", "~/fse-tire/maps")); RS = 6.5          # S is 1.7 m tall, the mark is one tyre wide (0.30 m)
def road_vec(n, l):
    tc = N(n, 'ShaderNodeTexCoord'); sp = N(n, 'ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sp.inputs[0])
    cb = N(n, 'ShaderNodeCombineXYZ'); l.new(sp.outputs['X'], cb.inputs['X']); l.new(sp.outputs['Z'], cb.inputs['Y']); return cb.outputs[0]
def road_img(n, l, vec, fn):
    im = N(n, 'ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(MAPS, fn), check_existing=True); im.image.colorspace_settings.name = 'Non-Color'; l.new(vec, im.inputs['Vector']); return im
def mat_road():
    mat, n, l, b = principled("RoadTop"); v = road_vec(n, l); tint = road_img(n, l, v, "asphalt_tint.png"); hi = road_img(n, l, v, "asphalt_h.png")
    big = N(n, 'ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 1.3; big.inputs['Detail'].default_value = 6; l.new(v, big.inputs['Vector'])
    mr = N(n, 'ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .010; mr.inputs['To Max'].default_value = .10; l.new(tint.outputs['Color'], mr.inputs['Value'])
    bg_ = N(n, 'ShaderNodeMapRange'); bg_.inputs['From Min'].default_value = .3; bg_.inputs['From Max'].default_value = .7; bg_.inputs['To Min'].default_value = .6; bg_.inputs['To Max'].default_value = 1.1; l.new(big.outputs['Fac'], bg_.inputs['Value'])
    mu = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(mr.outputs[0], mu.inputs[0]); l.new(bg_.outputs[0], mu.inputs[1])
    cc = N(n, 'ShaderNodeCombineColor'); [l.new(mu.outputs[0], cc.inputs[c]) for c in ('Red', 'Green', 'Blue')]; l.new(cc.outputs[0], b.inputs['Base Color'])
    ro = N(n, 'ShaderNodeMapRange'); ro.inputs['From Min'].default_value = .35; ro.inputs['From Max'].default_value = .65; ro.inputs['To Min'].default_value = .26; ro.inputs['To Max'].default_value = .55; l.new(big.outputs['Fac'], ro.inputs['Value']); l.new(ro.outputs[0], b.inputs['Roughness'])
    bp = N(n, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = .004; bp.inputs['Strength'].default_value = 1.0; l.new(hi.outputs['Color'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return mat
def mat_rubber_mark():
    mat, n, l, b = principled("RubberMark"); v = road_vec(n, l); hi = road_img(n, l, v, "asphalt_h.png")
    b.inputs['Base Color'].default_value = (.0035, .0035, .004, 1); b.inputs['Roughness'].default_value = .30
    a = N(n, 'ShaderNodeAttribute', attribute_name='a')
    pk = N(n, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); pk.inputs['From Min'].default_value = .18; pk.inputs['From Max'].default_value = .62; pk.inputs['To Min'].default_value = .55; l.new(hi.outputs['Color'], pk.inputs['Value'])   # rubber sticks to the stone tops first
    mu = N(n, 'ShaderNodeMath', operation='MULTIPLY'); mu.use_clamp = True; l.new(a.outputs['Fac'], mu.inputs[0]); l.new(pk.outputs[0], mu.inputs[1]); l.new(mu.outputs[0], b.inputs['Alpha'])
    bp = N(n, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = .0022; l.new(hi.outputs['Color'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return mat
_road = {}
def road_base():
    if not _road:
        bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-6, 0, -5), (6, 0, -5), (6, 0, 5), (-6, 0, 5))])
        me = bpy.data.meshes.new("RoadTop"); bm.to_mesh(me); bm.free(); _road['o'] = new_obj("RoadTop", me, mat_road())
        _road['P'], _road['s'] = s_path(step=.0004, scale=RS)
        _road['lights'] = [panel("RakeL", 3.0, .6, (-7, -1.3, 3.0), (1, .93, .84), 260.0), panel("RakeBack", 6.0, .5, (1.5, -1.2, 8.0), (.75, .86, 1), 300.0), panel("RFill", 4, 4, (2, -7, -3), (.8, .88, 1), 1.2)]
    set_world(.06, 0); return _road['P'], _road['s']
def rubber_mark(name, f1):
    P, s = road_base(); n = len(P); i1 = max(int(f1 * (n - 1)), 4); P, s = P[:i1 + 1], s[:i1 + 1]; T, Nn = frames2(P); hw = W_S * RS / 2
    lat = np.linspace(-1, 1, 161); mm = lat * 150                                         # tyre is 300 mm wide
    rib = np.ones_like(lat)
    for c, w in ((-93, 7), (-31, 8), (33, 8), (96, 6)): rib *= sst(w - 2, w + 3, np.abs(mm - c))   # the four grooves leave clean lines
    rib *= 1 - sst(132, 150, np.abs(mm))
    r = np.random.default_rng(3); streak = .72 + .28 * np.interp(lat, np.linspace(-1, 1, 60), r.random(60))
    kap = np.gradient(np.unwrap(np.arctan2(T[:, 1], T[:, 0]))) / np.gradient(s); kap = np.convolve(np.pad(kap, 200, mode='edge'), np.ones(401) / 401, 'valid') * hw
    load = np.clip(1 + .9 * np.clip(kap[:, None] * 6, -1, 1) * -lat[None], .25, 1.6)      # outside of the bend carries the weight
    along = .78 + .22 * np.interp(s, np.linspace(0, s[-1] + 1e-6, 40), r.random(40))
    fade = sst(0, .45, s) * (1 - (sst(s[-1] - .5, s[-1], s) if f1 >= 1 else 0))
    A = np.clip(rib[None] * streak[None] * load * along[:, None] * fade[:, None] * 1.05, 0, 1)
    co = np.zeros((len(P), len(lat), 3)); co[..., 0] = P[:, None, 0] + lat[None] * hw * Nn[:, None, 0]; co[..., 2] = P[:, None, 1] + lat[None] * hw * Nn[:, None, 1]; co[..., 1] = -.0012
    return new_obj(name, grid_mesh(name, co, close_v=False, attrs={'a': A}), mat_rubber_mark())
def tail_glow(f, energy=22.0):
    P, s = road_base(); i = int(f * (len(P) - 1)); T, _ = frames2(P); p, t = P[i], T[i]; out = []
    for dx in (-.12, .12):
        ld = bpy.data.lights.new("TailL", 'AREA'); ld.energy = energy; ld.size = .10; ld.color = (1, .03, .01)
        lo = bpy.data.objects.new("TailL", ld); link(lo); lo.location = (p[0] + t[0] * .30 - t[1] * dx, -.09, p[1] + t[1] * .30 + t[0] * dx)
        lo.rotation_euler = (Vector((p[0] - t[0] * .6, 0, p[1] - t[1] * .6)) - lo.location).to_track_quat('-Z', 'Y').to_euler(); out.append(lo)
    return out

# ───────── CNC: billet blank, end mill, chips ─────────
POCKET = .010; R_BLANK = .262
def blank(name, f1):
    bm = bmesh.new(); revolve_bm(bm, [(.0001, 0), (R_BLANK - .002, 0), (R_BLANK, .002), (R_BLANK, .034), (R_BLANK - .002, .036), (.0001, .036)], seg=256)
    o = new_obj(name, finish(bm, name), M_AL_FACE); o.data.materials.append(M_AL_MILL)
    if f1 > 0:
        prof = np.array([(W_S / 2, POCKET), (-W_S / 2, POCKET), (-W_S / 2, -.02), (W_S / 2, -.02)])
        cm = sweep("pk", SP, prof, 0, f1, sharp=20); cm.materials.append(M_AL_FACE); cm.materials.append(M_AL_MILL)
        cm.polygons.foreach_set("material_index", np.ones(len(cm.polygons), np.int32)); boolean_cut(o, cm)
        for f in (0.0, f1):                                                              # round ends left by the cutter
            p, _ = head_xy(f); bm = bmesh.new(); cyl_bm(bm, p[0], p[1], W_S / 2, -.02, POCKET, seg=96)
            cm = bpy.data.meshes.new("pkc"); bm.to_mesh(cm); bm.free(); cm.materials.append(M_AL_FACE); cm.materials.append(M_AL_MILL)
            cm.polygons.foreach_set("material_index", np.ones(len(cm.polygons), np.int32)); boolean_cut(o, cm)
    return o
def end_mill(name, f, lift=0.0):
    R = W_S / 2 - .0002; ny, m = 220, 256; y = np.linspace(POCKET - .0004, -.075, ny); th = np.linspace(0, 2 * pi, m, endpoint=False)
    ph = th[None] * 4 + y[:, None] * 190                                                 # four helical flutes
    cut = np.clip(np.sin(ph), 0, 1) ** .55 * sst(-.060, -.050, y)[:, None] * .34
    r = R * (1 - cut); co = np.zeros((ny, m, 3)); co[..., 0] = r * np.cos(th)[None]; co[..., 2] = r * np.sin(th)[None]; co[..., 1] = y[:, None]
    p, _ = head_xy(f); root = bpy.data.objects.new(name, None); link(root); root.location = (p[0], -lift, p[1])
    a = new_obj(name + "Flutes", grid_mesh(name + "F", co, caps=True, sharp=30), M_TIN, root)
    b = new_obj(name + "Holder", revolve(name + "H", [(.0001, -.075), (R + .004, -.075), (R + .006, -.078), (R + .008, -.118), (.034, -.124), (.034, -.150), (.0001, -.150)], seg=160), M_HOLDER, root)
    return [a, b]
def chips(name, f1, count=700):
    """Curled aluminium swarf thrown out of the pocket near the cutter and left along the cut."""
    bm = bmesh.new(); r = np.random.default_rng(5); n = len(SP); T, Nn = frames2(SP); i1 = int(f1 * (n - 1))
    for k in range(count):
        near = r.random() < .6
        i = int(np.clip(i1 - abs(r.normal(0, .05)) * n, 0, i1)) if near else int(r.uniform(0, i1))
        side = r.choice((-1, 1)); off = W_S / 2 + abs(r.normal(.004, .014)) + .002
        inside = r.random() < .12
        c = SP[i] + Nn[i] * (r.uniform(-.8, .8) * W_S / 2 if inside else side * off)
        if np.hypot(*c) > R_BLANK - .01: continue
        base = Vector((c[0], POCKET - .0006 if inside else -.0006, c[1]))
        ln, wd, curl = r.uniform(.003, .011), r.uniform(.0008, .0022), r.uniform(.0008, .003)
        rot = Euler((r.uniform(0, 6.3), r.uniform(-.5, .5), r.uniform(-.5, .5))).to_matrix()
        seg = 9; prev = None
        for j in range(seg + 1):
            a = j / seg * ln / curl; pc = Vector((curl * math.sin(a), -curl * (1 - math.cos(a)), wd * j / seg * .6))
            v0 = bm.verts.new(base + rot @ (pc + Vector((0, 0, -wd / 2)))); v1 = bm.verts.new(base + rot @ (pc + Vector((0, 0, wd / 2))))
            if prev: bm.faces.new((prev[0], prev[1], v1, v0))
            prev = (v0, v1)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return new_obj(name, me, mat_metal("Swarf", (.9, .9, .91), rough=.16, bevel_r=.0))

# ───────── lights, world, camera ─────────
world = bpy.data.worlds.new("World"); scene.world = world; world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
for x in list(wn): wn.remove(x)
wo = wn.new('ShaderNodeOutputWorld'); wbg = wn.new('ShaderNodeBackground'); wbk = wn.new('ShaderNodeBackground'); wbk.inputs[0].default_value = (0, 0, 0, 1)
wmix = wn.new('ShaderNodeMixShader'); wlp = wn.new('ShaderNodeLightPath'); wenv = wn.new('ShaderNodeTexEnvironment'); wmap = wn.new('ShaderNodeMapping'); wtc = wn.new('ShaderNodeTexCoord')
STUDIO = os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles', 'studiolights', 'world', 'studio.exr')
wenv.image = bpy.data.images.load(STUDIO)
wl.new(wtc.outputs['Generated'], wmap.inputs[0]); wl.new(wmap.outputs[0], wenv.inputs[0]); wl.new(wenv.outputs[0], wbg.inputs[0])
wl.new(wlp.outputs['Is Camera Ray'], wmix.inputs[0]); wl.new(wbg.outputs[0], wmix.inputs[1]); wl.new(wbk.outputs[0], wmix.inputs[2]); wl.new(wmix.outputs[0], wo.inputs[0])
def set_world(strength, rot=0.0): wbg.inputs[1].default_value = strength; wmap.inputs['Rotation'].default_value = (0, 0, rot)
def panel(name, sx, sz, loc, color, strength, at=(0, 0, 0)):
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-sx / 2, 0, -sz / 2), (sx / 2, 0, -sz / 2), (sx / 2, 0, sz / 2), (-sx / 2, 0, sz / 2))])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = new_obj(name, me, mat_emit(name + "_m", color, strength)); o.location = loc; o.visible_camera = False
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('Y', 'Z').to_euler(); return o
def panel_grad(name, sx, sz, loc, color, strength, at=(0, 0, 0)):
    o = panel(name, sx, sz, loc, color, strength, at); nt = o.data.materials[0].node_tree; em = [x for x in nt.nodes if x.bl_idname == 'ShaderNodeEmission'][0]
    tc = N(nt.nodes, 'ShaderNodeTexCoord'); sp = N(nt.nodes, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    mr = N(nt.nodes, 'ShaderNodeMapRange', interpolation_type='SMOOTHERSTEP'); mr.inputs['From Min'].default_value = -sz / 2; mr.inputs['From Max'].default_value = sz / 2
    mr.inputs['To Min'].default_value = strength * .10; mr.inputs['To Max'].default_value = strength; nt.links.new(sp.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs[0], em.inputs['Strength']); return o
RIGS = {
    'studio': lambda: [panel("Key", 1.3, 1.3, (-1.3, -1.5, 1.3), (1, .98, .95), 9.0), panel("StripL", .12, 2.4, (-1.5, .35, .1), (.72, .84, 1), 20.0),
                       panel("StripR", .12, 2.4, (1.5, .1, .0), (.80, .88, 1), 14.0), panel("Top", 2.2, .35, (0, -.2, 1.7), (.9, .94, 1), 8.0),
                       panel("Low", 1.8, .10, (0, -1.5, -1.0), (1, .96, .9), 10.0)],
    'chrome': lambda: [panel("CStripL", .10, 2.4, (-1.5, .3, .1), (.72, .84, 1), 10.0), panel("CStripR", .10, 2.4, (1.5, .0, .0), (.85, .9, 1), 7.0),
                       panel_grad("CFront", 3.4, 2.1, (-.6, -3.0, -.28), (1, .98, .96), 1.5, at=(-.6, 0, -.28)), panel("CLow", 2.0, .08, (.2, -1.8, -.9), (1, .95, .9), 5.0)],
    'dark': lambda: [panel("DStripL", .10, 2.2, (-1.5, .5, .2), (.55, .72, 1), 26.0), panel("DTop", 2.0, .25, (.2, .1, 1.7), (.7, .82, 1), 5.0)],
    'shop': lambda: [panel("SKey", 1.6, 1.0, (-.9, -1.3, 1.5), (1, .97, .93), 22.0), panel("SStrip", .14, 2.4, (1.5, -.2, .5), (.8, .88, 1), 45.0),
                     panel("SBack", 2.4, .3, (0, 1.2, 1.3), (.9, .95, 1), 12.0), panel("SLow", 1.6, .12, (-.3, -1.6, -.7), (1, .95, .88), 8.0)],
}
_rig_cache = {}
def rig(name):
    if name not in _rig_cache: _rig_cache[name] = RIGS[name]()
    return _rig_cache[name]
cam_data = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_data); link(cam); scene.camera = cam
cam_data.sensor_width = 36; cam_data.dof.use_dof = True; cam_data.clip_start = .01; cam_data.clip_end = 2000
def look(pos, at, lens, fstop=8.0, focus=None, roll=0.0):
    cam.location = pos; q = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y'); cam.rotation_euler = q.to_euler()
    if roll: cam.rotation_euler.rotate_axis('Z', roll)
    cam_data.lens = lens; cam_data.dof.focus_distance = (Vector(focus if focus else at) - Vector(pos)).length; cam_data.dof.aperture_fstop = fstop
def only(*groups):
    keep = set()
    for g in groups:
        for o in (g if isinstance(g, (list, tuple)) else [g]):
            keep.add(o); keep.update(o.children_recursive)
    for o in bpy.data.objects:
        if o.type in ('MESH', 'LIGHT'): o.hide_render = o not in keep

# ───────── shots ─────────
def shot_1a():      # rotor under the scanner
    set_heat(0.0); set_world(.9, 1.2); rotor.rotation_euler = (0, radians(8), 0)
    only(GROUPS['rotor'], rig('studio')); look((.52, -1.25, .16), (0, -.02, 0), 100, 9)
def shot_1b():      # titanium tip, three-quarter, looking into the mouth
    t = exhaust_tip("Tip1b"); stub_pipe("Stub1b", t); t.rotation_euler = (radians(6), 0, radians(-40)); t.location = (.03, .0, 0)
    set_world(2.4, 3.4); only(t, rig('studio')); look((.0, -.50, .05), (.015, -.02, 0), 100, 9, focus=(-.02, -.09, 0))
def shot_1c():      # chrome S filling in behind the red trace
    bar = s_bar("S1c", M_CHROME, .66); ls = s_tube("Laser1c", M_LASER, .0016, -.0165, .0, .86)
    p, _ = head_xy(.86); hd = ball("Head1c", mat_emit("HeadM", (1, .25, .15), 70.0), .0030, (p[0], -.0165, p[1]))
    set_world(.55, 2.2); only(bar, ls, hd, rig('chrome')); look((.27, -1.16, .10), (0, 0, 0), 100, 9)
def shot_2a():      # rotor at full heat
    set_heat(.72); set_world(.10, 1.2); rotor.rotation_euler = (0, radians(8), 0)
    only(GROUPS['rotor'], rig('dark')); look((-.40, -1.22, .10), (0, -.02, 0), 100, 9)
def hot_s(tag, f1, reach, peak):
    d = f1 * SLEN
    bar = s_bar("S" + tag, M_HOT, f1, heat_fn=lambda s: peak * np.exp(-np.clip(d - s, 0, None) / reach))
    return bar
def shot_2b():      # the ember is half way: white-hot head, cooling tail
    bar = hot_s("2b", .56, .15, 1.0); p, _ = head_xy(.56); hd = ball("Head2b", M_WHITEHOT, .009, (p[0], -.012, p[1]))
    set_world(.22, .6); only(bar, hd, rig('dark')); look((-.28, -1.30, .10), (0, 0, 0), 100, 9)
def shot_2c():      # finished: steel, the last bend still dull red
    bar = hot_s("2c", 1.0, .10, .46)
    set_world(.9, .6); only(bar, rig('dark'), rig('studio')[1:3]); look((-.28, -1.30, .10), (0, 0, 0), 100, 9)
def shot_3a():      # macro, straight into the tip
    t = exhaust_tip("Tip3a"); stub_pipe("Stub3a", t); t.rotation_euler = (radians(12), 0, radians(-24))
    set_world(2.4, 3.4); only(t, rig('studio')); look((.0, -.46, .0), (-.02, -.05, -.005), 100, 5.6, focus=(-.043, -.097, .0))
def shot_3b():      # pipe half bent, tip leading
    pp = exhaust_pipe("Pipe3b", .52); t = exhaust_tip("Tip3b"); orient_tip(t, .52)
    set_world(1.0, .6); only(pp, t, rig('studio')); look((.30, -1.12, .12), (0, 0, 0), 100, 9)
def shot_3c():      # the full S in pie-cut titanium
    pp = exhaust_pipe("Pipe3c", 1.0); t = exhaust_tip("Tip3c"); orient_tip(t, 1.0)
    set_world(1.0, .6); only(pp, t, rig('studio')); look((.32, -1.36, .13), (-.035, 0, 0), 100, 9)
def cam_road(): look((.5, -5.6, -3.3), (.0, 0, -.06), 95, 16)
def shot_4a():
    P, s_ = road_base(); mk = rubber_mark("Mark4a", .10); only(_road['o'], _road['lights'], mk, tail_glow(.10)); cam_road()
def shot_4b():
    P, s_ = road_base(); mk = rubber_mark("Mark4b", .58); only(_road['o'], _road['lights'], mk, tail_glow(.58)); cam_road()
def shot_4c():
    P, s_ = road_base(); mk = rubber_mark("Mark4c", 1.0); only(_road['o'], _road['lights'], mk); cam_road()
def cam_cnc(): look((.72, -.74, .50), (.01, .0, -.02), 85, 11)
def shot_5a():
    b = blank("Blank5a", 0.0); tool = end_mill("Mill5a", 0.0, lift=.012)
    set_world(1.0, 2.4); only(b, tool, rig('shop')); cam_cnc()
def shot_5b():
    b = blank("Blank5b", .58); tool = end_mill("Mill5b", .58); ch = chips("Chips5b", .58)
    set_world(1.0, 2.4); only(b, tool, ch, rig('shop')); cam_cnc()
def shot_5c():
    b = blank("Blank5c", 1.0)
    set_world(1.0, 2.4); only(b, rig('shop')); look((.42, -1.10, .40), (0, 0, -.005), 85, 11)

# ───────── animation: rotor -> exhaust -> S, each one flips edge-on and the next opens out of the cut ─────────
CUT1, CUT2, T_END = 1.45, 2.85, 4.85
A = {}
def flip(x, p=2.3): return 90.0 * np.sign(x) * abs(x) ** p          # x -1..1: whips through edge-on, dwells face-on
def drop(o):
    me = o.data; bpy.data.objects.remove(o)
    if me and me.users == 0: bpy.data.meshes.remove(me)
def anim_setup():
    A['tp'] = bpy.data.objects.new("TipPivot", None); link(A['tp'])
    t = exhaust_tip("TipA"); stub_pipe("StubA", t); t.parent = A['tp']; t.location = (0, .055, 0); A['tip'] = t
    A['sp'] = bpy.data.objects.new("SPivot", None); link(A['sp']); A['tmp'] = []
    A['headm'] = mat_emit("HeadA", (1, .25, .15), 70.0)
def anim_frame(f):
    from bpy_extras.object_utils import world_to_camera_view
    t = (f - 1) / FPS; pts = {}
    for o in A['tmp']: drop(o)
    A['tmp'] = []
    if t < CUT1:
        u = t / CUT1; ang = flip(-.30 + 1.30 * u)
        set_heat(0.0); set_world(.9, 1.2); rotor.rotation_euler = (radians(-4), -t * 1.6, radians(ang))
        only(GROUPS['rotor'], rig('studio')); look((.10, -1.36, .10), (0, -.02, 0), 100, 9); seg = 0
        bpy.context.view_layer.update(); mw = rotor.matrix_world
        for k, (a, r) in enumerate(((.6, .16), (2.7, .19), (4.4, .135), (0, 0))): pts["p%d" % k] = mw @ Vector((r * cos(a), -.02 if r else -.07, r * sin(a)))
    elif t < CUT2:
        u = (t - CUT1) / (CUT2 - CUT1); ang = -38 + flip(-1 + 2 * u)
        A['tp'].rotation_euler = (radians(7), 0, radians(ang)); set_world(2.4, 3.4)
        only(A['tip'], rig('studio')); look((.0, -.62, .04), (0, 0, 0), 100, 9); seg = 1
        bpy.context.view_layer.update(); mw = A['tip'].matrix_world
        for k, v in enumerate(((.0366, -.105, 0), (0, -.105, .0366), (R_PIPE, .004, 0), (0, .2, R_PIPE))): pts["p%d" % k] = mw @ Vector(v)
    else:
        u = (t - CUT2) / (T_END - CUT2); ang = flip(-1 + sst(0, .26, u))
        f2 = float(sst(.10, .74, u)) * .5 + .5 * float(np.clip((u - .10) / .64, 0, 1)); f1 = float(np.clip((u - .30) / .58, 0, 1)); f1 = f1 * f1 * (3 - 2 * f1)
        A['sp'].rotation_euler = (0, 0, radians(ang)); objs = []
        if f1 > .01: objs.append(s_bar("SA", M_CHROME, f1))
        if f2 > .01 and f2 < .999 or (f2 >= .999 and f1 < .999):
            objs.append(s_tube("LaserA", M_LASER, .0016, -.0165, .0, max(f2, .012)))
        if .01 < f2 < .999:
            p, _ = head_xy(f2); objs.append(ball("HeadA", A['headm'], .0030, (p[0], -.0165, p[1])))
        for o in objs: o.parent = A['sp']
        A['tmp'] = objs; set_world(.55, 2.2); only(objs, rig('chrome')); look((.27, -1.16, .10), (0, 0, 0), 100, 9); seg = 2
        bpy.context.view_layer.update(); mw = A['sp'].matrix_world
        p, _ = head_xy(f2); pts["p0"] = mw @ Vector((p[0], -.0165, p[1])); p, _ = head_xy(f1); pts["p1"] = mw @ Vector((p[0], -.015, p[1])); p, _ = head_xy(0); pts["p2"] = mw @ Vector((p[0], -.015, p[1]))
    out = {"seg": seg, "t": t}
    for k, v in pts.items():
        c = world_to_camera_view(scene, cam, v); out[k] = [round(c.x, 4), round(1 - c.y, 4)]
    return out

# ───────── render ─────────
cy = scene.cycles
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = (d.type == 'METAL')
    cy.device = 'GPU' if any(d.type == 'METAL' for d in prefs.devices) else 'CPU'
except Exception as e: print("GPU setup failed, CPU:", e)
cy.samples = SAMPLES; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.015; cy.use_denoising = True
cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 6; cy.sample_clamp_indirect = 8.0
scene.render.use_motion_blur = False
scene.render.resolution_x = RES; scene.render.resolution_y = RES; scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'OPEN_EXR'; scene.render.image_settings.color_depth = '16'
try: scene.render.image_settings.exr_codec = 'DWAA'
except Exception: pass
scene.view_settings.view_transform = 'Standard'
print("BUILD_SECONDS", round(time.time() - T_START, 1))
if ANIM:
    import json
    anim_setup(); tr = {}; tp = os.path.join(OUT, "tracks.json")
    if os.path.exists(tp): tr = json.load(open(tp))
    for f in range(ANIM[0], ANIM[1] + 1):
        if os.path.exists(os.path.join(OUT, "a%04d.exr" % f)) and str(f) in tr: continue
        t0 = time.time(); tr[str(f)] = anim_frame(f)
        scene.render.filepath = os.path.join(OUT, "a%04d" % f); bpy.ops.render.render(write_still=True)
        json.dump(tr, open(tp, "w")); print("FRAME_SECONDS", f, round(time.time() - t0, 1))
else:
  for sh in SHOTS:
      t0 = time.time(); globals()["shot_" + sh]()
      scene.render.filepath = os.path.join(OUT, "s" + sh); bpy.ops.render.render(write_still=True)
      # where things land on screen, for the overlay graphics
      print("SHOT_SECONDS", sh, round(time.time() - t0, 1))
print("DONE")
