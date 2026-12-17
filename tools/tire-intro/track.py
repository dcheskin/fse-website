# The menu track (src/lib/circuit.ts) as a real 1.1 km wide circuit in pure black: wet asphalt, edge lines, kerbs in the corners, floodlight pools.
# No landscape. Effects: light streaks, sparks, red light trail. Runs inside wheel_scene.py after car.py.
TRACK_W = 11.5; MU = 1.1                                     # metres per menu unit
import json
LAP = np.array(json.load(open(os.path.join(MAPS, "circuit.json")))["lap"], float)
CX = np.stack([(LAP[:, 0] - LAP[0, 0]) * MU, -(LAP[:, 1] - LAP[0, 1]) * MU + YM], 1)
def closed(P, n, sig):                                       # dense, smooth closed curve
    Q = np.vstack([P, P[:1]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; s_ = np.linspace(0, d[-1], n, endpoint=False)
    C = np.interp(s_, d, Q[:, 0]) + 1j * np.interp(s_, d, Q[:, 1]); f = np.fft.fftfreq(n, d[-1] / n); C = np.fft.ifft(np.fft.fft(C) * np.exp(-2 * (pi * f * sig) ** 2)); return np.stack([C.real, C.imag], 1), d[-1]
LC, LEN = closed(CX, 3300, 5.0)                              # ~1 m steps
LT = np.roll(LC, -1, 0) - np.roll(LC, 1, 0); LT /= np.hypot(*LT.T)[:, None]; LN = np.stack([LT[:, 1], -LT[:, 0]], 1)     # right of travel = infield (clockwise lap)
CURV = np.cross(LT, np.roll(LT, -1, 0)) / (LEN / 3300); CURV = np.convolve(np.r_[CURV[-30:], CURV, CURV[:30]], np.ones(21) / 21, 'same')[30:-30]
LS = np.arange(3300) * LEN / 3300
def ribbon(name, o0, o1, z0, z1, mat, no=3, keep=None, red=False, w0=None):
    """band along the whole lap; offsets in metres from the centre line, + = infield"""
    O = np.linspace(o0, o1, no)[:, None]; i = np.r_[np.arange(3300), 0]
    if red is not False: sc = np.where((keep[i] > 0), 1.0, 0.0)[None]; O = o0 + (O - o0) * sc
    X = LC[i, 0][None] + O * LN[i, 0][None]; Y = LC[i, 1][None] + O * LN[i, 1][None]; Z = np.linspace(z0, z1, no)[:, None] * np.ones_like(X) + G
    a = dict(off=np.broadcast_to(O, X.shape) - TRACK_W / 2, low=np.zeros_like(X))
    if red is not False: a['red'] = np.broadcast_to(((LS[i] // 2) % 2 == 0).astype(float)[None], X.shape)
    o = grid_mesh(name, X, Y, Z, mat, a); TRACK.append(o); return o
def grid_mesh(name, X, Y, Z, mat, attrs=None):
    nv, nu = X.shape; i, j = np.mgrid[0:nv - 1, 0:nu - 1]
    q = np.stack([i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j], -1).reshape(-1, 4)
    me = mesh_np(name, np.stack([X, Y, Z], -1).reshape(-1, 3), q, attrs={k: v.ravel() for k, v in (attrs or {}).items()})
    me.materials.append(mat); return new_obj(name, me)
def paint(mat, l, n, b, base_socket, rough_socket):
    """white edge line + dark rubber laid down along the racing line, from the 'off' attribute (metres from the kerb)"""
    at0 = N(n, 'ShaderNodeAttribute', attribute_name='off'); h1 = N(n, 'ShaderNodeMath', operation='ADD'); h1.inputs[1].default_value = TRACK_W / 2; l.new(at0.outputs['Fac'], h1.inputs[0])
    h2 = N(n, 'ShaderNodeMath', operation='ABSOLUTE'); l.new(h1.outputs[0], h2.inputs[0]); at = N(n, 'ShaderNodeMath', operation='SUBTRACT'); l.new(h2.outputs[0], at.inputs[0]); at.inputs[1].default_value = TRACK_W / 2; geo = N(n, 'ShaderNodeNewGeometry')
    no = N(n, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 90; no.inputs['Detail'].default_value = 8; l.new(geo.outputs['Position'], no.inputs['Vector'])
    ln = N(n, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); ln.inputs['From Min'].default_value = -.172; ln.inputs['From Max'].default_value = -.168; l.new(at.outputs[0], ln.inputs['Value'])
    l2 = N(n, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); l2.inputs['From Min'].default_value = -.048; l2.inputs['From Max'].default_value = -.052; l.new(at.outputs[0], l2.inputs['Value'])
    wr = N(n, 'ShaderNodeMapRange'); wr.inputs['From Min'].default_value = .34; wr.inputs['From Max'].default_value = .50; l.new(no.outputs['Fac'], wr.inputs['Value'])
    m1 = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(ln.outputs[0], m1.inputs[0]); l.new(l2.outputs[0], m1.inputs[1])
    sp_ = N(n, 'ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'], sp_.inputs[0]); ax_ = N(n, 'ShaderNodeMath', operation='ABSOLUTE'); l.new(sp_.outputs['X'], ax_.inputs[0])
    sl = N(n, 'ShaderNodeMath', operation='LESS_THAN'); sl.inputs[1].default_value = .18; l.new(ax_.outputs[0], sl.inputs[0]); lo_ = N(n, 'ShaderNodeMath', operation='LESS_THAN'); lo_.inputs[1].default_value = 8; l.new(sp_.outputs['Y'], lo_.inputs[0])
    sm = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(sl.outputs[0], sm.inputs[0]); l.new(lo_.outputs[0], sm.inputs[1]); mxx = N(n, 'ShaderNodeMath', operation='MAXIMUM'); l.new(m1.outputs[0], mxx.inputs[0]); l.new(sm.outputs[0], mxx.inputs[1])
    m2 = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(mxx.outputs[0], m2.inputs[0]); l.new(wr.outputs[0], m2.inputs[1])
    cb = N(n, 'ShaderNodeCombineXYZ'); s7 = N(n, 'ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'], s7.inputs[0]); sx_ = N(n, 'ShaderNodeMath', operation='MULTIPLY'); sx_.inputs[1].default_value = .10; l.new(s7.outputs['X'], sx_.inputs[0])
    l.new(sx_.outputs[0], cb.inputs['X']); l.new(at0.outputs['Fac'], cb.inputs['Y'])
    rb = N(n, 'ShaderNodeTexNoise'); rb.inputs['Scale'].default_value = 5; rb.inputs['Detail'].default_value = 5; l.new(cb.outputs[0], rb.inputs['Vector'])
    rm = N(n, 'ShaderNodeMapRange'); rm.inputs['From Min'].default_value = .42; rm.inputs['From Max'].default_value = .62; rm.inputs['To Min'].default_value = 1; rm.inputs['To Max'].default_value = .45; l.new(rb.outputs['Fac'], rm.inputs['Value'])
    dk = N(n, 'ShaderNodeMix', data_type='RGBA'); dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1; c3 = N(n, 'ShaderNodeCombineColor'); [l.new(rm.outputs[0], c3.inputs[c]) for c in ('Red', 'Green', 'Blue')]
    l.new(base_socket, dk.inputs['A']); l.new(c3.outputs[0], dk.inputs['B'])
    mx = N(n, 'ShaderNodeMix', data_type='RGBA'); l.new(m2.outputs[0], mx.inputs['Factor']); l.new(dk.outputs['Result'], mx.inputs['A']); mx.inputs['B'].default_value = (.52, .52, .50, 1); l.new(mx.outputs['Result'], b.inputs['Base Color'])
def road_mat(far):
    m = mat_road(far); nt = m.node_tree; b = [x for x in nt.nodes if x.bl_idname == 'ShaderNodeBsdfPrincipled'][0]
    paint(m, nt.links, nt.nodes, b, b.inputs['Base Color'].links[0].from_socket, None); return m
TRACK = []
ROADM = road_mat(True)
# seen from high up the floodlit asphalt turns into the white line of the menu
_n, _l = ROADM.node_tree.nodes, ROADM.node_tree.links; _b = [x for x in _n if x.bl_idname == 'ShaderNodeBsdfPrincipled'][0]; _b.inputs['Emission Color'].default_value = (.93, .97, 1, 1); ROAD_EM = _b.inputs['Emission Strength']
_r = _b.inputs['Roughness'].links[0].from_socket; _w = N(_n, 'ShaderNodeMath', operation='MULTIPLY'); _l.new(_r, _w.inputs[0]); _l.new(_w.outputs[0], _b.inputs['Roughness']); WET = _w.inputs[1]; WET.default_value = 1      # below 1 = wet
ribbon("Road", -TRACK_W / 2, TRACK_W / 2, -.0035, -.0035, ROADM, 41)
def stripe_mat():
    m = bpy.data.materials.new("Kerb"); nt, n, l = nodes_of(m); out = N(n, 'ShaderNodeOutputMaterial'); b = N(n, 'ShaderNodeBsdfPrincipled'); l.new(b.outputs[0], out.inputs['Surface'])
    at = N(n, 'ShaderNodeAttribute', attribute_name='red'); geo = N(n, 'ShaderNodeNewGeometry'); wt = N(n, 'ShaderNodeAttribute', attribute_name='low')
    mx = N(n, 'ShaderNodeMix', data_type='RGBA'); l.new(at.outputs['Fac'], mx.inputs['Factor']); mx.inputs['A'].default_value = (.50, .49, .47, 1); mx.inputs['B'].default_value = (.40, .010, .012, 1)
    no = N(n, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 38; no.inputs['Detail'].default_value = 10; no.inputs['Roughness'].default_value = .68; l.new(geo.outputs['Position'], no.inputs['Vector'])
    cb = N(n, 'ShaderNodeMapping'); cb.inputs['Scale'].default_value = (.35, 7, 3); l.new(geo.outputs['Position'], cb.inputs['Vector'])
    st = N(n, 'ShaderNodeTexNoise'); st.inputs['Scale'].default_value = 3; st.inputs['Detail'].default_value = 7; l.new(cb.outputs[0], st.inputs['Vector'])
    def mr(sock, a, c, d, e):
        r = N(n, 'ShaderNodeMapRange'); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = c; r.inputs['To Min'].default_value = d; r.inputs['To Max'].default_value = e; l.new(sock, r.inputs['Value']); return r.outputs[0]
    chips = mr(no.outputs['Fac'], .56, .64, 1, .22); smear = mr(st.outputs['Fac'], .44, .68, 1, .16)
    mm = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(chips, mm.inputs[0]); l.new(smear, mm.inputs[1]); c3 = N(n, 'ShaderNodeCombineColor'); [l.new(mm.outputs[0], c3.inputs[c]) for c in ('Red', 'Green', 'Blue')]
    mu = N(n, 'ShaderNodeMix', data_type='RGBA'); mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1; l.new(mx.outputs['Result'], mu.inputs['A']); l.new(c3.outputs[0], mu.inputs['B']); l.new(mu.outputs['Result'], b.inputs['Base Color'])
    l.new(mr(no.outputs['Fac'], .35, .65, .12, .42), b.inputs['Roughness'])
    bp = N(n, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = .0016; bp.inputs['Strength'].default_value = .6; l.new(no.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal']); return m
KERBM = stripe_mat()
def flat_mat(name, c, rough, noise=6, amt=.6, bump=.004):
    m = bpy.data.materials.new(name); nt, n, l = nodes_of(m); out = N(n, 'ShaderNodeOutputMaterial'); b = N(n, 'ShaderNodeBsdfPrincipled'); l.new(b.outputs[0], out.inputs['Surface'])
    g = N(n, 'ShaderNodeNewGeometry'); no = N(n, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = noise; no.inputs['Detail'].default_value = 10; l.new(g.outputs['Position'], no.inputs['Vector'])
    r = N(n, 'ShaderNodeMix', data_type='RGBA'); l.new(no.outputs['Fac'], r.inputs['Factor']); r.inputs['A'].default_value = (*[v * (1 - amt) for v in c], 1); r.inputs['B'].default_value = (*[v * (1 + amt) for v in c], 1); l.new(r.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; bp = N(n, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = bump; l.new(no.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal']); return m
h_ = TRACK_W / 2
sharp = np.abs(CURV) > .006; sharp = np.convolve(np.r_[sharp[-25:], sharp, sharp[:25]].astype(float), np.ones(25) / 25, 'same')[25:-25]
for nm, sg in (("KIn", 1), ("KOut", -1)): ribbon(nm, sg * h_, sg * (h_ + 1.3), .01, .05, KERBM, 4, (sharp > .25).astype(float), True)
# grid boxes behind the start line
bm = bmesh.new()
for k in range(1, 13):
    x = 8.0 * k + 2; yc = YM + TRACK_W * (.22 if k % 2 else -.22)
    for x0, x1, y0, y1 in ((x - .06, x + .06, yc - 1.25, yc + 1.25), (x, x + 2.2, yc - 1.25, yc - 1.15), (x, x + 2.2, yc + 1.15, yc + 1.25)): bm.faces.new([bm.verts.new((a, b_, G + .002)) for a, b_ in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
TRACK.append(new_obj("Grid", finish(bm, "Grid"), mat_plain("GridW", (.5, .5, .48), .5)))
# floodlights along both sides of the whole lap
FM = mat_emit("Flood", (.80, .90, 1.0), 110); PM = mat_plain("Pole", (.01, .01, .01), .7); FL_EM = [x for x in FM.node_tree.nodes if x.bl_idname == 'ShaderNodeEmission'][0]
bm = bmesh.new()
for r_ in range(2):
    for c_ in range(4): bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=.085, matrix=Matrix.Translation(((c_ - 1.5) * .34, 0, 8 + r_ * .30)))
LAMP = bpy.data.meshes.new("Lamp"); bm.to_mesh(LAMP); bm.free(); LAMP.materials.append(FM)
bm = bmesh.new(); bmesh.ops.create_cone(bm, segments=8, radius1=.10, radius2=.06, depth=8, cap_ends=True, matrix=Matrix.Translation((0, .1, 4))); POLE = bpy.data.meshes.new("Pole"); bm.to_mesh(POLE); bm.free(); POLE.materials.append(PM); LAMPS = []
nl = int(LEN // 18)
for k in range(nl):
    i = int((k + .42) * 3300 / nl) % 3300; sg = 1 if k % 2 else -1
    c = LC[i] + LN[i] * sg * (h_ + 9)
    for me in (LAMP, POLE): o = bpy.data.objects.new("L", me); link(o); o.location = (*c, G); o.rotation_euler.z = math.atan2(LT[i, 1], LT[i, 0]); TRACK.append(o)
    ld = bpy.data.lights.new("SpotL", 'SPOT'); ld.energy = 1; ld.color = (.80, .90, 1.0); ld.spot_size = radians(128); ld.spot_blend = 1.0; ld.shadow_soft_size = .4
    so_ = bpy.data.objects.new("SpotL", ld); link(so_); so_.location = (*c, G + 8.1); aim_ = LC[i] - LN[i] * sg * 1.0; so_.rotation_euler = (Vector((*aim_, G)) - so_.location).to_track_quat('-Z', 'Y').to_euler(); LAMPS.append(so_)
print("LAMPS", len(LAMPS))

# the car seen from far away: a red point that never gets smaller than the dot of the menu
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0); me = bpy.data.meshes.new("Dot"); bm.to_mesh(me); bm.free(); DOT = new_obj("Dot", me, mat_emit("DotM", (1.0, .030, .008), 9.0))
for a_ in ("visible_diffuse", "visible_glossy", "visible_shadow"): setattr(DOT, a_, False)
# red light trail: follows the lap behind the car and fades out
def trail_mat():
    m = bpy.data.materials.new("Trail"); m.use_nodes = True; nt, n, l = nodes_of(m); out_ = N(n, 'ShaderNodeOutputMaterial'); em = N(n, 'ShaderNodeEmission'); tr = N(n, 'ShaderNodeBsdfTransparent'); mx = N(n, 'ShaderNodeMixShader')
    at = N(n, 'ShaderNodeAttribute', attribute_name='fade'); em.inputs['Color'].default_value = (1, .022, .010, 1); l.new(at.outputs['Fac'], mx.inputs['Fac']); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out_.inputs['Surface']); return m, em.inputs['Strength']
TRM, TR_EM = trail_mat()
LA = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([LC, LC[:1]]), axis=0).T))]
def trail(name, length, width, off, hgt, start=4.1, flat=True, power=1.6):
    d = np.linspace(0, 1, 600) ** 1.5 * length; sarc = (-(start + d)) % LA[-1]; Q = np.vstack([LC, LC[:1]]); NQ = np.vstack([LN, LN[:1]])
    P = np.stack([np.interp(sarc, LA, Q[:, k]) for k in (0, 1)], 1); Nn = np.stack([np.interp(sarc, LA, NQ[:, k]) for k in (0, 1)], 1)
    o = np.array([-.5, .5])[:, None, None] * width
    if flat: XY = P[None] + Nn[None] * (off + o); Z = np.full(XY.shape[:2], G + hgt)
    else: XY = np.repeat(P[None] + Nn[None] * off, 2, 0); Z = G + hgt + o[:, :, 0] * np.ones(len(d))
    ob = grid_mesh(name, XY[..., 0], XY[..., 1], Z, TRM, dict(fade=np.broadcast_to((1 - d / length) ** power, XY.shape[:2]).copy())); ob.visible_shadow = False; return ob
TRAILS = {}
def set_trail(spec):
    for o in TRAILS.values(): bpy.data.objects.remove(o)
    TRAILS.clear()
    for i, (a, kw) in enumerate(spec or []): TRAILS[i] = trail("Trail%d" % i, *a, **kw)
# light streaks: small lamps standing beside the track, drawn into lines by the speed
rs = np.random.default_rng(12); STREAK = []
smt = [mat_emit("St%d" % i, c, e) for i, (c, e) in enumerate((((.70, .84, 1), 11), ((.78, .88, 1), 30), ((1, .05, .02), 26), ((1, .50, .20), 12)))]
for k in range(430):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); me = bpy.data.meshes.new("s"); bm.to_mesh(me); bm.free()
    sd = 1 if rs.random() < .72 else -1; y = YM + (rs.uniform(6.5, 34) if sd > 0 else -rs.uniform(8, 30)); z = rs.choice([rs.uniform(.1, .9), rs.uniform(1, 5), rs.uniform(3, 10)], p=[.30, .42, .28])
    o = new_obj("Streak", me, smt[rs.choice(4, p=[.60, .16, .16, .08])]); o.location = (rs.uniform(-70, 70), y, G + z); r_ = rs.uniform(.006, .020) * (1 + abs(y) / 16); o.scale = (rs.uniform(.15, 1.9) * (1 + abs(y) / 20), r_, r_); STREAK.append(o)
# sparks off the skid block and spray off the tyres (car frame; the shutter draws the lines)
sp_me = bpy.data.meshes.new("Spk"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(sp_me); bm.free(); sp_me.materials.append(mat_emit("SpkM", (1.0, .40, .09), 900)); SPARKS = []
for k in range(330):
    o = bpy.data.objects.new("Spk", sp_me); link(o); a = rs.random() ** 1.5 * .16; v = np.array([rs.uniform(18, 40), rs.normal(0, 3.4), abs(rs.normal(0, 3.0))]); p0 = np.array([rs.uniform(2.6, 3.9), YM + rs.normal(0, .16), G + .02]); r_ = rs.choice([rs.uniform(.0006, .0012), rs.uniform(.0012, .0022)], p=[.8, .2]); o.scale = (r_,) * 3; SPARKS.append((o, p0, v, a))
MIST = []
wm = bpy.data.materials.new("Mist"); nt_m, n_m, l_m = nodes_of(wm); o_m = N(n_m, 'ShaderNodeOutputMaterial'); g_m = N(n_m, 'ShaderNodeBsdfPrincipled'); g_m.inputs['Base Color'].default_value = (.8, .85, .9, 1); g_m.inputs['Roughness'].default_value = .2; l_m.new(g_m.outputs[0], o_m.inputs['Surface'])
mi_me = sp_me.copy(); mi_me.materials.clear(); mi_me.materials.append(wm)
for k in range(1500):
    o = bpy.data.objects.new("Mist", mi_me); link(o); x0 = rs.choice([0, WB]); y0 = YM + rs.choice([-1, 1]) * YM + rs.normal(0, .12); a = rs.random() ** 1.2 * .13; v = np.array([rs.uniform(10, 30), rs.normal(0, 1.6), rs.uniform(.3, 6.5)]); r_ = rs.uniform(.0008, .0024); o.scale = (r_,) * 3; MIST.append((o, np.array([x0 + .12, y0, G + .05]), v, a))
bg.inputs[0].default_value = (0, 0, 0, 1)
print("TRACK", round(time.time() - T_START, 1))
