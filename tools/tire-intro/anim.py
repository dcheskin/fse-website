# The whole opening as one continuous move (30 fps). Runs inside wheel_scene.py:  --scene anim.py --frames 0-234 [--phone 1]
# Story: rotor heats up at speed -> rim -> tyre -> the wheel is on a formula car -> take-off -> a red light runs round the lap -> the lap lies flat, ready for the page.
# "pass B" (car and road on) is rendered to bNNNN during the dissolve T_DIS, pass A to fNNNN; grade_anim.py blends them.
src_ = open(os.path.join(HERE, "shots.py")).read()
exec(compile(src_[:src_.index("SH = {")], "shots_head", "exec"))
PHONE = arg('--phone', 0, int); T_END = 7.8; NF = int(T_END * FPS) + 1
fr = arg('--frames', '0-%d' % (NF - 1)); FR = []
for p_ in fr.split(','):
    a_ = p_.split('-'); st_ = 1
    if ':' in a_[-1]: a_[-1], st_ = a_[-1].split(':')
    FR += list(range(int(a_[0]), int(a_[-1]) + 1, int(st_)))
FR = [k for k in FR if k < NF]
CARP = [o for o in CAR.children if o.type == 'MESH'] + HOT
ss = lambda a, b, x: float(sst(a, b, x))
# ── lap: distance from the start line. Crosses it at T_X, then a time-lapse lap that stops on the line again ──
L_ = LA[-1]; T_X, V, T_GO, T_STOP = 2.62, 55.0, 5.20, 7.45
def s_car(t):
    if t < T_GO: return V * (t - T_X)
    s0 = V * (T_GO - T_X); D = T_STOP - T_GO; u = min((t - T_GO) / D, 1); d = L_ - s0; v0 = V * D          # quintic: speed V in, standstill out
    return s0 + v0 * u + (10 * d - 6 * v0) * u**3 + (-15 * d + 8 * v0) * u**4 + (6 * d - 3 * v0) * u**5
def on_lap(s):
    s = s % L_; Q = np.vstack([LC, LC[:1]]); TQ = np.vstack([LT, LT[:1]])
    return np.array([np.interp(s, LA, Q[:, k]) for k in (0, 1)]), np.array([np.interp(s, LA, TQ[:, k]) for k in (0, 1)])
def car_at(t):
    if s_car(t) < 420: return np.array([-s_car(t), YM]), np.array([-1.0, 0.0])          # main straight
    return on_lap(s_car(t))
# ── camera: keys in (t, target, azimuth, elevation, distance, lens); target relative to the car, or to the world after take-off ──
SV = (.615 / 1440 if PHONE else 1.15 / 1080); CY = .55 if PHONE else .56      # lap units -> share of the frame height, height of the lap centre (same numbers in opening.ts)
mpf = MU / SV; LC0 = np.array([(503 - LAP[0, 0]) * MU, -(209 - LAP[0, 1]) * MU + YM + (CY - .5) * mpf, G]); HTOP = mpf * 50 / 36
if PHONE:
    KEY = [(0, (0, 0, 0), -116, 4, 1.42, 62), (1.2, (0, 0, 0), -122, 4, 1.50, 62), (1.8, (0, -.10, 0), -128, 4, 1.95, 62), (2.35, (0, -.11, 0), -128, 5, 2.35, 62), (2.95, (.25, .25, .02), -142, 7, 4.3, 48),
           (3.75, (1.25, .80, .08), -159, 9, 10.6, 50), (4.4, (1.5, .80, .0), -96, 33, 13.0, 44), (5.0, (1.9, .85, 0), -24, 27, 11.5, 42), (5.25, (1.0, .85, 0), -22, 30, 15, 42)]
    WKEY = [(5.95, (-215, 20, G), -45, 42, 330, 40), (6.6, (-240, 190, G), -80, 56, 2700, 42)]
else:
    KEY = [(0, (0, 0, 0), -117, 4, 1.00, 62), (1.2, (0, 0, 0), -123, 4, 1.07, 62), (1.8, (0, -.10, 0), -128, 4, 1.34, 62), (2.35, (0, -.11, 0), -127, 4.5, 1.62, 62), (2.95, (.30, .22, -.03), -129, 3.7, 2.93, 46),
           (3.75, (1.15, .75, .0), -141.7, 1.8, 6.2, 56), (4.4, (1.5, .75, .05), -86, 8, 6.6, 46), (5.0, (.9, 1.1, -.1), -36, 24, 9.6, 42), (5.25, (.2, 1.0, 0), -32, 27, 13, 42)]
    WKEY = [(5.95, (-210, 12, G), -44, 32, 150, 38), (6.6, (-250, 110, G), -78, 42, 800, 37)]
WKEY += [(7.4, tuple(LC0), -90, 90, HTOP, 50), (9, tuple(LC0), -90, 90, HTOP, 50)]
def pchip(x, y, q):
    x, y = np.asarray(x, float), np.asarray(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0] = d[0] * .6; m[-1] = 0; i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2); t = np.clip((q - x[i]) / h[i], 0, 1)
    return (2*t**3 - 3*t**2 + 1) * y[i] + (t**3 - 2*t**2 + t) * h[i] * m[i] + (-2*t**3 + 3*t**2) * y[i + 1] + (t**3 - t**2) * h[i] * m[i + 1]
TT = np.arange(-.5, T_END + .8, 1 / 240)
def track_(keys, get, sg=.07):
    y = pchip([k[0] for k in keys], [get(k) for k in keys], TT); n = int(sg * 240 * 4); g = np.exp(-.5 * (np.arange(-n, n + 1) / (sg * 240)) ** 2); g /= g.sum()
    return np.convolve(np.r_[np.full(n, y[0]), y, np.full(n, y[-1])], g, 'valid')
ALL = KEY + WKEY
C_AZ = track_(ALL, lambda k: k[2]); C_EL = track_(ALL, lambda k: k[3]); C_D = track_(ALL, lambda k: math.log(k[4])); C_L = track_(ALL, lambda k: math.log(k[5]))
C_R = [track_(KEY, lambda k, j=j: k[1][j]) for j in range(3)]; C_W = [track_(WKEY, lambda k, j=j: k[1][j]) for j in range(3)]
C_F = track_([(0, 4), (2.5, 4), (3.7, 5.6), (4.9, 8), (6.3, 16)], lambda k: math.log(k[1]))
at_ = lambda c, t: float(np.interp(t, TT, c))
HIT = ((1.86, .010), (2.42, .014), (2.62, .008))                                              # rim seats, tyre seats, start line
def cam_at(t):
    P, _ = car_at(t); rel = np.array([at_(c, t) for c in C_R]); w = ss(5.35, 6.05, t)
    x_ = min(max(t - 5.3, 0), .6); u_ = x_ / .6; Pc, _ = car_at(min(t, 5.3) + x_ - .6 * (u_**3 - u_**4 / 2))      # lets go of the car gently
    tgt = (1 - w) * (np.array([Pc[0], 0, 0]) + rel) + w * np.array([at_(c, t) for c in C_W])
    az, el, d = radians(at_(C_AZ, t)), radians(at_(C_EL, t)), math.exp(at_(C_D, t)); f = Vector((cos(az) * cos(el), sin(az) * cos(el), sin(el)))
    up = Vector((-cos(az) * sin(el), -sin(az) * sin(el), cos(el))); rt = up.cross(f)
    j = np.zeros(2); k_ = 1 - ss(5.2, 5.8, t)
    j += k_ * .0016 * ss(2.4, 3.2, t) * np.array([sin(t * 23) + .7 * sin(t * 41 + 1), sin(t * 29 + 2) + .7 * sin(t * 47)])     # the camera car is not on rails
    for th, a in HIT:
        if t > th: j += a * math.exp(-(t - th) * 14) * sin((t - th) * 75) * np.array([.4, 1])
    M = Matrix((rt, up, f)).transposed(); pos = Vector(tgt) + f * d + (rt * j[0] + up * j[1]) * d
    if pos.z < G + .12: pos.z = G + .12
    return pos, M.to_quaternion(), d, math.exp(at_(C_L, t))
out_ = lambda u, p=3.4: 1 - (1 - min(max(u, 0), 1)) ** p
rim_y = lambda t: -2.1 * (1 - out_((t - 1.12) / .76)); tyre_y = lambda t: -2.4 * (1 - out_((t - 1.68) / .76))
heat_ = lambda t: .88 * ss(.12, 1.25, t) - .08 * ss(2.3, 3.2, t)
RPF, RBL = radians(49), radians(20)                             # wheel turn per frame (ten spokes: reads as 13 degrees forward) and the turn used for the blur, so the spokes stay readable
v_st = lambda t: 34 + 21 * ss(0, 2.2, t)
DIST = np.cumsum([v_st(x) / 240 for x in TT]); dist = lambda t: at_(DIST, t)
# lights: both rigs ride with the car
RIG = {}
for tag, L in (('w', WL), ('c', CL)):
    for nm, q in L.items():
        o = panel(tag + nm, q[0], q[1], q[3], q[4], q[5], at=(1.4, .8, -.1) if tag == 'c' else (0, 0, 0)); o.parent = CAR; em_ = LIGHTS[tag + nm][1]; s_ = em_.inputs['Strength'].links[0].from_node.inputs[1]; RIG[tag + nm] = (o, s_, s_.default_value)
ST_EM = []
for m_ in smt:
    e_ = [x for x in m_.node_tree.nodes if x.bl_idname == 'ShaderNodeEmission'][0].inputs['Strength']; ST_EM.append((e_, e_.default_value))
ST0 = [(o, o.location.x, rs.random()) for o in STREAK]; FL0 = FL_EM.inputs['Strength'].default_value
LAMPG = [o for o in TRACK if o.data in (LAMP, POLE)]; ROADG = [o for o in TRACK if o.data not in (LAMP, POLE)]
cam.rotation_mode = 'QUATERNION'; CAR.rotation_mode = 'XYZ'
def trail_s(name, sc, length, width, off, hgt, start, flat=True, power=1.6):
    d = np.linspace(0, 1, 900) ** 1.3 * length; sarc = (sc - start - d) % L_; Q = np.vstack([LC, LC[:1]]); NQ = np.vstack([LN, LN[:1]])
    P = np.stack([np.interp(sarc, LA, Q[:, k]) for k in (0, 1)], 1); Nn = np.stack([np.interp(sarc, LA, NQ[:, k]) for k in (0, 1)], 1); o = np.array([-.5, .5])[:, None, None] * width
    XY = P[None] + Nn[None] * (off + o); Z = np.full(XY.shape[:2], G + hgt); ob = grid_mesh(name, XY[..., 0], XY[..., 1], Z, TRM, dict(fade=np.broadcast_to((1 - d / length) ** power, XY.shape[:2]).copy())); ob.visible_shadow = False; return ob
TRO = []
F0 = 10
def pose(k, withcar):
    t = k / FPS; e = t - .3; P, T = car_at(t); X = P[0]; far = t > 5.80; close = not far
    s = s_car(t); vel = (s_car(t + .01) - s_car(t - .01)) / .02
    pos, q, d, lens = cam_at(t); cy.seed = k
    wl = 1 - ss(2.42, 3.05, t); cl = ss(2.35, 3.0, t) * (1 - ss(5.2, 5.5, e))
    for n_, (o, s_, v0) in RIG.items(): w = wl if n_[0] == 'w' else cl; s_.default_value = v0 * w; o.hide_render = w <= 0
    road = withcar; carv = withcar and close
    sp = 2500 * ss(4.1, 4.8, t) * math.exp(ss(5.0, 6.2, e) * math.log(46000 / 2500)) * (1 - ss(6.45, 7.0, e)); fl = FL0 * ss(4.2, 4.9, t) * (1 - ss(6.35, 6.9, e))
    for o in ROADG: o.hide_render = not road
    for o in LAMPG: o.hide_render = not road or fl <= 0
    FL_EM.inputs['Strength'].default_value = fl
    for o in LAMPS: o.hide_render = sp <= 1 or not road; o.data.energy = sp
    for o in CARP: o.hide_render = not carv
    for o in [rotor, spin] + list(rotor.children): o.hide_render = far
    for o in rim.children: o.hide_render = far or t < 1.1
    tyre.hide_render = far or t < 1.66
    se = 1 - ss(5.0, 5.38, t)
    for e_, v0 in ST_EM: e_.default_value = v0 * se
    dd = dist(t)
    for o, x0, _ in ST0: o.hide_render = se <= 0; o.location.x = X + (x0 + dd + 70) % 140 - 70 - 0.0
    # red light: thin tail-light lines by the car, one growing line from above
    for o in TRO: bpy.data.objects.remove(o)
    TRO.clear(); st = 4.22 + vel * .25 / FPS; mpx = d * 36 / lens / 1080       # metres per (1080p) pixel at the target
    g1 = ss(3.0, 3.8, t)
    if g1 > 0 and t < 7.55 and road:
        ln = 26 * g1 + 34 * ss(4.2, 5, t)
        if t < 5.8:
            for of in (.505, -.505): TRO.append(trail_s("T", s, ln, .027, of, .84, st))
        f_ = ss(4.6, 5.3, t)
        if f_ > 0:
            l2 = (60 + 1040 * ss(5.0, 6.0, e)) * (1 - ss(6.75, 7.2, e)) + 1; TRO.append(trail_s("T", s, l2, max(.06, 10.5 * mpx * ss(4.95, 5.7, e)), 0, .28 + 1.7 * ss(5.2, 6, e), st * (1 - ss(5.2, 5.6, e)), power=1.5))
    TR_EM.default_value = 14 - 7 * ss(4.9, 5.9, e)
    ROAD_EM.default_value = .10 * ss(5.7, 6.3, e) + 1.5 * ss(6.35, 7.0, e); WET.default_value = .42 + .58 * ss(5.1, 5.9, e)
    dr = 9 * mpx * ss(5.3, 5.9, t); DOT.hide_render = dr <= 0 or not road; DOT.scale = (max(dr, 1e-3),) * 3
    sparks = carv and (ss(3.05, 3.2, t) * (1 - ss(5.4, 5.6, t)) > 0); burst = .25 + .75 * max(ss(3.3, 3.5, t) * (1 - ss(3.8, 4.0, t)), ss(4.45, 4.7, t))
    for j, (o, *_r) in enumerate(SPARKS): o.hide_render = not sparks or (j % 100) / 100 > burst
    mist = carv and t < 5.5
    for o, *_r in MIST: o.hide_render = not mist
    for f in (F0 - 1, F0, F0 + 1):
        dt = (f - F0) / FPS; tt = t + dt; Pn, Tn = car_at(tt); yaw = math.atan2(-Tn[1], -Tn[0]) if far else 0.0; nrm = np.array([-sin(yaw), cos(yaw)])
        CAR.location = (*(Pn - nrm * YM), 0); CAR.rotation_euler = (0, 0, yaw); CAR.keyframe_insert("location", frame=f); CAR.keyframe_insert("rotation_euler", frame=f)
        bk = 4.4 * (1 - ss(5.6, 6.1, t)); DOT.location = (*(Pn - Tn * bk), G + .35 + 2.2 * ss(5.6, 6.1, t)); DOT.keyframe_insert("location", frame=f)
        for o in [rotor, spin] + WHEELS: o.rotation_euler = (0, -(RPF * k + RBL * (f - F0)), 0); o.keyframe_insert("rotation_euler", frame=f)
        rim.location = (0, rim_y(tt), 0); rim.keyframe_insert("location", frame=f); tyre_e.location = (0, tyre_y(tt), 0); tyre_e.keyframe_insert("location", frame=f)
        for o in list(rotor.children) + HOT: o["heat"] = heat_(tt); o.keyframe_insert('["heat"]', frame=f)
        # streaks stand still in the world; before the straight their speed differs from the car's, so move them by the difference
        dx = (dist(tt) - dd) + (Pn[0] - P[0])
        for o, x0, _ in (ST0 if se > 0 else []):
            o.location.x = X + (x0 + dd + 70) % 140 - 70 + dx; o.keyframe_insert("location", index=0, frame=f)
        p_, q_, d_, l_ = cam_at(tt); cam.location = p_; cam.rotation_quaternion = q_; cam_data.lens = l_; cam_data.dof.focus_distance = d_ if t > 2.9 else d_ - .02; cam_data.dof.aperture_fstop = math.exp(at_(C_F, t))
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cam_data.keyframe_insert("lens", frame=f)
        for on, parts, grav, life in ((sparks, SPARKS, 4.9, .17), (mist, MIST, 2.0, .14)):
            if on:
                for o, p0, vl, a in parts:
                    a0 = (a + t) % life; t_ = a0 + dt; qq = p0 + vl * t_; z = qq[2] - grav * t_ * t_; o.location = (Pn[0] + qq[0], qq[1], G + .004 + abs(z - G - .004)); o.keyframe_insert("location", frame=f)
    cam_data.clip_start = .004 if d < 20 else .5; cam_data.clip_end = 60000; cam_data.dof.use_dof = d < 40; scene.frame_set(F0)
if arg('--dump'):
    import json
    from bpy_extras.object_utils import world_to_camera_view as wcv
    D_ = []
    for k in range(NF * 2):
        t = k / 60; p_, q_, d_, l_ = cam_at(t); cam.location = p_; cam.rotation_quaternion = q_; cam_data.lens = l_; bpy.context.view_layer.update(); P_, _ = car_at(t)
        row = [t, d_, l_]
        for w_ in (Vector((P_[0], YM, G + .4)), Vector((P_[0] + 1.7, YM, G + .4)), Vector((-150, YM, G)), Vector((-400, YM, G)), Vector(LC0)): v = wcv(scene, cam, w_); row += [v.x, v.y, v.z]
        D_.append(row)
    json.dump(D_, open(os.path.join(OUT, 'cam.json'), 'w')); FR = []
T_DIS = (2.32, 2.50)                                            # car and road fade in behind the wheel
for k in FR:
    t = k / FPS; passes = [('f', t >= T_DIS[0])]
    if T_DIS[0] <= t < T_DIS[1]: passes = [('f', False), ('b', True)]
    for pre, wc in passes:
        fp = os.path.join(OUT, "%s%04d" % (pre, k))
        if arg('--resume', 0, int) and os.path.exists(fp + '.exr') and os.path.getsize(fp + '.exr') > 1000: continue
        t0 = time.time(); pose(k, wc); scene.render.filepath = os.path.join(OUT, "tmp_%s%04d" % (pre, k)); bpy.ops.render.render(write_still=True); os.replace(scene.render.filepath + '.exr', fp + '.exr'); print("FRAME_SECONDS", pre, k, round(time.time() - t0, 1), flush=True)
print("DONE")
