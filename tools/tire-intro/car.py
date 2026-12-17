# An original open-wheel race car (not a copy of any team's car), built from code around the hero wheel = its front left wheel.
# Car frame: drives towards -X, front axle x = 0, rear axle x = WB, centre line y = YM, heights h are measured from the road.
G = GROUND; WB = 3.42; YM = .80
CAR = bpy.data.objects.new("CAR", None); link(CAR)
for o_ in (rotor, spin): o_.parent = CAR
def PV(x, y, h): return Vector((x, YM + y, G + h))
def interp_rows(rows, n):
    R = np.array(rows, float); t = R[:, 0]; T = np.linspace(t[0], t[-1], n); m = np.zeros_like(R)
    d = np.diff(R, axis=0) / np.diff(t)[:, None]; m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / (d[:-1] + d[1:] + 1e-12), 0); m[0] = d[0]; m[-1] = d[-1]
    i = np.clip(np.searchsorted(t, T, 'right') - 1, 0, len(t) - 2); h = (t[i + 1] - t[i])[:, None]; u = ((T - t[i]) / (t[i + 1] - t[i]))[:, None]
    return (2 * u**3 - 3 * u**2 + 1) * R[i] + (u**3 - 2 * u**2 + u) * h * m[i] + (-2 * u**3 + 3 * u**2) * R[i + 1] + (u**3 - u**2) * h * m[i + 1]
def loft(bm, rows, n=60, seg=56):
    """rows: x, centre y, half width, bottom h, top h, squareness (2 = ellipse, 4+ = boxy)"""
    rings = []
    for x, cy_, w, h0, h1, p in interp_rows(rows, n):
        a = np.linspace(0, 2 * pi, seg, endpoint=False); c, s = np.cos(a), np.sin(a); e = 2 / p
        rings.append([bm.verts.new(PV(x, cy_ + w * np.sign(ci) * abs(ci) ** e, (h0 + h1) / 2 + (h1 - h0) / 2 * np.sign(si) * abs(si) ** e)) for ci, si in zip(c, s)])
    for A, B in zip(rings, rings[1:]):
        for j in range(seg): bm.faces.new((A[j], A[(j + 1) % seg], B[(j + 1) % seg], B[j]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
def carobj(name, bm, mat, ang=40):
    o = new_obj(name, finish(bm, name, ang), mat, CAR); return o
def foil(bm, stations, seg=26, t=.11, camber=.10):
    """stations along the span: (y, x leading edge, h leading edge, chord, angle in degrees); downforce section"""
    u = (1 - np.cos(np.linspace(0, pi, seg))) / 2; th = 5 * t * (.2969 * np.sqrt(u) - .126 * u - .3516 * u**2 + .2843 * u**3 - .1015 * u**4); cam_ = -camber * 4 * u * (1 - u)
    px = np.r_[u, u[-2:0:-1]]; pz = np.r_[cam_ + th, (cam_ - th)[-2:0:-1]]; rings = []
    for y, x, h, c, an in stations:
        a = radians(an); rings.append([bm.verts.new(PV(x + c * (p * cos(a) - q * sin(a)), y, h + c * (p * sin(a) + q * cos(a)))) for p, q in zip(px, pz)])
    for A, B in zip(rings, rings[1:]):
        for j in range(len(A)): k = (j + 1) % len(A); bm.faces.new((A[j], A[k], B[k], B[j]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
def span(rows, n=40): return [tuple(r) for r in interp_rows(rows, n)]
def plate(bm, outline, y0, thick, bend=None):
    """thin vertical plate; outline in (x, h)"""
    f = bend or (lambda x, h: 0); A = [bm.verts.new(PV(x, y0 + f(x, h) - thick / 2, h)) for x, h in outline]; B = [bm.verts.new(PV(x, y0 + f(x, h) + thick / 2, h)) for x, h in outline]; n = len(A)
    for j in range(n): k = (j + 1) % n; bm.faces.new((A[j], A[k], B[k], B[j]))
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
def rounded(pts, r=.04, n=8):
    out = []; m = len(pts)
    for i in range(m):
        p = np.array(pts[i], float); a = np.array(pts[i - 1], float) - p; b = np.array(pts[(i + 1) % m], float) - p; la, lb = np.linalg.norm(a), np.linalg.norm(b); k = min(r, la * .45, lb * .45); A, B = p + a / la * k, p + b / lb * k
        for t in np.linspace(0, 1, n): out.append(tuple((1 - t)**2 * A + 2 * t * (1 - t) * p + t**2 * B))
    return out
def tube(bm, P, ra, rb=None, seg=14):
    """tube through points P (x, y, h); ra = half width along the flow, rb = half height"""
    P = [PV(*p) for p in P]; rings = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); fl = Vector((1, 0, 0)); fl = (fl - t * fl.dot(t)); fl = fl.normalized() if fl.length > .2 else t.cross(Vector((0, 1, 0))).normalized(); up = t.cross(fl)
        rings.append([bm.verts.new(p + fl * ra * cos(a) + up * (rb or ra) * sin(a)) for a in [2 * pi * j / seg for j in range(seg)]])
    for A, B in zip(rings, rings[1:]):
        for j in range(seg): bm.faces.new((A[j], A[(j + 1) % seg], B[(j + 1) % seg], B[j]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))

# ── materials ──
def car_paint(name, base, red=None, rough=.30, flake=0.0):
    m = bpy.data.materials.new(name); nt, n, l = nodes_of(m); out = N(n, 'ShaderNodeOutputMaterial'); b = N(n, 'ShaderNodeBsdfPrincipled'); l.new(b.outputs[0], out.inputs['Surface'])
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = flake
    set_in(b, ['Coat Weight'], 1.0); set_in(b, ['Coat Roughness'], .035)
    tc = N(n, 'ShaderNodeTexCoord'); sp = N(n, 'ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sp.inputs[0])
    if red:    # swept colour break: red below a rising line, with a thin white pinstripe
        x0, z0, slope, curve = red
        e1 = N(n, 'ShaderNodeMath', operation='SUBTRACT'); l.new(sp.outputs['X'], e1.inputs[0]); e1.inputs[1].default_value = x0
        sq = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(e1.outputs[0], sq.inputs[0]); l.new(e1.outputs[0], sq.inputs[1]); sq2 = N(n, 'ShaderNodeMath', operation='MULTIPLY'); l.new(sq.outputs[0], sq2.inputs[0]); sq2.inputs[1].default_value = curve
        ln = N(n, 'ShaderNodeMath', operation='MULTIPLY_ADD'); l.new(e1.outputs[0], ln.inputs[0]); ln.inputs[1].default_value = slope; l.new(sq2.outputs[0], ln.inputs[2])
        d = N(n, 'ShaderNodeMath', operation='SUBTRACT'); l.new(sp.outputs['Z'], d.inputs[0]); l.new(ln.outputs[0], d.inputs[1]); d2 = N(n, 'ShaderNodeMath', operation='SUBTRACT'); l.new(d.outputs[0], d2.inputs[0]); d2.inputs[1].default_value = G + z0
        rp = N(n, 'ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'; mr = N(n, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.5; mr.inputs['From Max'].default_value = .5; l.new(d2.outputs[0], mr.inputs['Value']); l.new(mr.outputs[0], rp.inputs['Fac'])
        e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.46, .006, .008, 1); e[1].position = .512; e[1].color = (*base, 1); w = e.new(.5); w.color = (.7, .7, .7, 1); l.new(rp.outputs[0], b.inputs['Base Color'])
    return m
def carbon():
    m = bpy.data.materials.new("Carbon"); nt, n, l = nodes_of(m); out = N(n, 'ShaderNodeOutputMaterial'); b = N(n, 'ShaderNodeBsdfPrincipled'); l.new(b.outputs[0], out.inputs['Surface'])
    tc = N(n, 'ShaderNodeTexCoord'); ck = N(n, 'ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 260; mp = N(n, 'ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (.6, .4, .785); l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs[0], ck.inputs['Vector'])
    ck.inputs['Color1'].default_value = (.012, .012, .013, 1); ck.inputs['Color2'].default_value = (.030, .030, .032, 1); l.new(ck.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .34; set_in(b, ['Coat Weight'], 1.0); set_in(b, ['Coat Roughness'], .10); return m
M_BODY = car_paint("BodyPaint", (.030, .032, .037), red=(1.2, .30, .02, -.02), flake=.35)
M_RED = car_paint("RedPaint", (.46, .006, .008)); M_CARB = carbon(); M_DARK = mat_plain("Dark", (.004, .004, .004), .85); M_HELM = car_paint("Helmet", (.62, .62, .62)); M_VIS = car_paint("Visor", (.004, .004, .006), rough=.05)
M_TAIL = mat_emit("Tail", (1.0, .02, .01), 22)

# ── body: tub, side pods and engine cover fused with a fine remesh, so every join is a soft surface ──
bm = bmesh.new()
loft(bm, [(-1.10, 0, .075, .185, .245, 2.4), (-1.02, 0, .100, .170, .275, 2.5), (-.75, 0, .125, .175, .345, 2.6), (-.35, 0, .150, .200, .460, 2.8), (.05, 0, .180, .200, .555, 3.0), (.55, 0, .230, .170, .625, 3.2), (1.0, 0, .300, .120, .660, 3.4), (1.5, 0, .345, .075, .670, 3.4), (2.1, 0, .330, .070, .600, 3.0), (2.8, 0, .230, .075, .480, 2.6), (3.4, 0, .140, .090, .390, 2.4), (3.95, 0, .075, .150, .330, 2.2)], 130)
loft(bm, [(1.62, 0, .112, .60, .905, 2.5), (1.70, 0, .128, .56, .945, 2.5), (1.95, 0, .140, .48, .950, 2.5), (2.4, 0, .120, .42, .860, 2.3), (3.0, 0, .080, .36, .680, 2.2), (3.6, 0, .045, .30, .500, 2.1), (3.95, 0, .025, .25, .380, 2.0)], 80)
for sg in (-1, 1):
    loft(bm, [(1.28, sg * .505, .190, .300, .590, 4.2), (1.36, sg * .510, .215, .270, .612, 4.0), (1.65, sg * .515, .240, .190, .612, 3.6), (2.1, sg * .490, .235, .110, .560, 3.2), (2.55, sg * .420, .195, .085, .455, 2.8), (3.0, sg * .315, .130, .080, .340, 2.5), (3.40, sg * .215, .070, .085, .240, 2.2)], 90)
body = carobj("Body", bm, M_BODY)
def cut(rows, n=40):
    b2 = bmesh.new(); loft(b2, rows, n); me = bpy.data.meshes.new("cut"); b2.to_mesh(me); b2.free(); return me
m_ = body.modifiers.new("rm", 'REMESH'); m_.mode = 'VOXEL'; m_.voxel_size = .0055
m_ = body.modifiers.new("sm", 'SMOOTH'); m_.factor = .5; m_.iterations = 14
dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(body.evaluated_get(dg)); body.modifiers.clear(); body.data = me
boolean_cut(body, cut([(.98, 0, .13, .52, .90, 2.4), (1.06, 0, .20, .36, 1.0, 2.8), (1.40, 0, .235, .30, 1.0, 3.2), (1.60, 0, .215, .34, 1.0, 3.2), (1.645, 0, .17, .45, .66, 3.0)]))     # cockpit
for sg in (-1, 1): boolean_cut(body, cut([(1.10, sg * .515, .165, .345, .570, 4.6), (1.45, sg * .515, .165, .335, .572, 4.6), (1.75, sg * .49, .10, .30, .50, 3.0)]))                                # cooling inlets
boolean_cut(body, cut([(1.50, 0, .085, .735, .915, 2.6), (1.72, 0, .088, .735, .915, 2.6), (2.0, 0, .05, .74, .86, 2.2)]))                                                                        # air box
if not body.data.materials: body.data.materials.append(M_BODY)
for p in body.data.polygons: p.use_smooth = True
print("BODY", len(body.data.polygons), round(time.time() - T_START, 1))
bm = bmesh.new(); loft(bm, [(1.12, 0, .19, .30, .40, 3), (1.58, 0, .19, .30, .42, 3)], 8)
for sg in (-1, 1): loft(bm, [(1.50, sg * .51, .18, .33, .575, 5), (1.53, sg * .51, .18, .33, .575, 5)], 3)
loft(bm, [(1.80, 0, .085, .74, .90, 3), (1.83, 0, .085, .74, .90, 3)], 3); carobj("Holes", bm, M_DARK)
bm = bmesh.new(); plate(bm, rounded([(2.05, .80), (2.30, .93), (3.10, .80), (3.82, .64), (3.82, .40), (2.6, .60)], .05), 0, .008); carobj("Fin", bm, M_BODY)
# driver: helmet with visor, headrest, wheel
bm = bmesh.new(); loft(bm, [(1.285, 0, .030, .66, .73, 2.1), (1.30, 0, .070, .615, .775, 2.2), (1.35, 0, .106, .575, .815, 2.3), (1.42, 0, .124, .565, .838, 2.3), (1.50, 0, .120, .580, .838, 2.2), (1.56, 0, .088, .62, .80, 2.1), (1.585, 0, .03, .68, .74, 2)], 40); carobj("Helmet", bm, M_HELM)
bm = bmesh.new(); loft(bm, [(1.278, 0, .045, .690, .742, 2.6), (1.305, 0, .084, .672, .764, 2.6), (1.36, 0, .114, .672, .770, 2.6), (1.43, 0, .128, .684, .764, 2.6)], 20); carobj("Visor", bm, M_VIS)
bm = bmesh.new(); loft(bm, [(1.06, 0, .13, .55, .655, 4), (1.09, 0, .14, .54, .665, 4), (1.11, 0, .13, .55, .655, 4)], 8); carobj("SWheel", bm, M_CARB)
bm = bmesh.new()
for sg in (-1, 1): loft(bm, [(1.22, sg * .255, .035, .60, .675, 3), (1.45, sg * .235, .06, .58, .715, 3), (1.66, sg * .16, .07, .58, .735, 3)], 20)
carobj("Rest", bm, M_CARB)
# halo
bm = bmesh.new(); t = np.linspace(-1, 1, 61); hx = 1.02 + .78 * np.abs(t) ** 2.1; hy = .285 * np.sign(t) * np.abs(np.sin(np.abs(t) * pi / 2)) ** .75; hh = .895 - .165 * np.abs(t) ** 3.2; tube(bm, list(zip(hx, hy, hh)), .034, .022, 18)
tube(bm, [(.93, 0, .64), (.955, 0, .72), (.985, 0, .81), (1.02, 0, .895)], .040, .014, 16); carobj("Halo", bm, M_CARB, 60)
# mirrors, camera, pitot
bm = bmesh.new()
for sg in (-1, 1): loft(bm, [(.98, sg * .555, .065, .665, .700, 2.4), (1.01, sg * .555, .082, .652, .712, 3), (1.07, sg * .555, .084, .650, .714, 3.4)], 14); tube(bm, [(1.05, sg * .30, .62), (1.04, sg * .40, .655), (1.03, sg * .50, .675)], .020, .005, 10); tube(bm, [(1.10, sg * .53, .60), (1.06, sg * .55, .655)], .016, .004, 8)
carobj("Mirrors", bm, M_RED); bm = bmesh.new(); loft(bm, [(1.74, 0, .050, .975, .995, 2.3), (1.78, 0, .11, .970, 1.003, 2.6), (1.86, 0, .10, .972, .998, 2.4)], 12); tube(bm, [(1.80, 0, .93), (1.80, 0, .985)], .03, .010, 10); tube(bm, [(-.30, 0, .45), (-.31, 0, .56)], .004); tube(bm, [(-.31, 0, .56), (-.37, 0, .56)], .003); carobj("Cam", bm, M_CARB)

# ── floor, fences, diffuser ──
bm = bmesh.new(); X_ = np.linspace(.78, 3.86, 90); hw = np.interp(X_, [.78, 1.0, 1.35, 2.6, 2.95, 3.86], [.30, .62, .77, .78, .62, .50]); hf = np.interp(X_, [.78, .95, 3.2, 3.86], [.085, .045, .050, .20])
V = np.linspace(-1, 1, 41); Up = [[bm.verts.new(PV(x, v * w, h + .030 * max(0, abs(v) - .9) * 10 * (1 if x < 2.7 else .3))) for v in V] for x, w, h in zip(X_, hw, hf)]; Lo = [[bm.verts.new(v_.co - Vector((0, 0, .010))) for v_ in r] for r in Up]
for i in range(len(X_) - 1):
    for j in range(40): bm.faces.new((Up[i][j], Up[i][j + 1], Up[i + 1][j + 1], Up[i + 1][j])); bm.faces.new((Lo[i][j], Lo[i + 1][j], Lo[i + 1][j + 1], Lo[i][j + 1]))
    for j in (0, 40): bm.faces.new((Up[i][j], Up[i + 1][j], Lo[i + 1][j], Lo[i][j]))
for i in (0, len(X_) - 1):
    for j in range(40): bm.faces.new((Up[i][j], Lo[i][j], Lo[i][j + 1], Up[i][j + 1]))
for sg in (-1, 1):
    for k, yy_ in enumerate((.36, .46, .56, .66)): plate(bm, rounded([(.72 + .07 * k, .07), (.80 + .07 * k, .30 - .03 * k), (1.10 + .05 * k, .20 - .02 * k), (1.28, .05)], .04), sg * yy_, .006, lambda x, h, sg=sg, k=k: sg * .16 * (x - .72 - .07 * k))
    for yy_ in (.12, .28, .42): plate(bm, [(3.25, .045), (3.86, .065), (3.86, .20), (3.6, .13)], sg * yy_, .006)
    plate(bm, rounded([(1.55, .06), (2.75, .06), (2.70, .105), (1.60, .115)], .02), sg * .785, .005)
carobj("Floor", bm, M_CARB, 30)

# ── front wing ──
bmC, bmR = bmesh.new(), bmesh.new()
foil(bmC, [(y, -1.30 + .10 * abs(y) ** 2, .105 - .030 * float(sst(.3, .8, abs(y))) + .02 * float(sst(0, .25, .25 - abs(y))), .26, 3 + 3 * abs(y)) for y in np.linspace(-.955, .955, 61)], t=.09)
for sg in (-1, 1):
    for k in range(3):
        rows = span([(.085, 0), (.95, 1)], 36); st = []
        for y, u in rows:
            rise = [.130, .185, .240][k]; c = [.150, .135, .115][k] * (1 - .25 * u); x = -1.085 + .098 * k + .10 * y ** 2; h = rise + .022 * (1 - u) * (k + 1) * .6 - .050 * float(sst(.35, 1, y)) * (1 + .5 * k) ; an = [14, 24, 33][k] * (1 - .35 * u) + 4
            st.append((sg * y, x, h, c, an))
        foil(bmR if k == 2 else bmC, st, t=.075, camber=.12)
    EP = lambda x, h, sg=sg: sg * (.05 * sst(-1.0, -.68, x) - .05 * (h - .05)); plate(bmC, rounded([(-1.24, .050), (-1.17, .150), (-1.00, .225), (-.82, .262), (-.69, .270), (-.71, .150), (-.66, .060)], .05), sg * .958, .010, EP)
    edge = [(-1.225, .085), (-1.17, .150), (-1.09, .188), (-1.00, .225), (-.91, .245), (-.82, .262), (-.70, .270)]; tube(bmR, [(x, sg * .958 + EP(x, h), h) for x, h in edge], .007, .009, 12)
    foil(bmC, [(sg * y, -.90 + .25 * (y - .965), .165 + .25 * (y - .965), .20, 14) for y in (.955, .99, 1.02)], t=.04, camber=.1)
    foil(bmC, [(sg * y, -1.10, .052, .42, 0) for y in (.90, .955, 1.0)], t=.03, camber=0)
    tube(bmC, [(-1.04, sg * .07, .215), (-1.08, sg * .075, .165), (-1.12, sg * .08, .110)], .060, .006, 12)
    for yy_ in (.35, .62): plate(bmC, [(-1.02, .12), (-.95, .20), (-.80, .255), (-.86, .17)], sg * yy_, .003)
carobj("FWingC", bmC, M_CARB, 50); carobj("FWingR", bmR, M_RED, 50)

# ── rear wing ──
bmC, bmR = bmesh.new(), bmesh.new()
foil(bmC, [(y, 3.78, .800 + .020 * (abs(y) / .5) ** 2 - .03 * (1 - (abs(y) / .5) ** 2), .26, 9) for y in np.linspace(-.50, .50, 31)], t=.11, camber=.16)
foil(bmR, [(y, 4.005, .845, .155, 36) for y in np.linspace(-.50, .50, 21)], t=.09, camber=.12)
for h, c, a in ((.395, .20, 12), (.455, .15, 26)): foil(bmC, [(y, 3.80 + (h - .395) * 1.6, h + .03 * (1 - abs(y) / .45), c, a) for y in np.linspace(-.45, .45, 21)], t=.09, camber=.14)
for sg in (-1, 1):
    plate(bmC, rounded([(3.70, .835), (3.80, .905), (4.17, .930), (4.18, .74), (4.02, .55), (3.98, .18), (3.70, .18), (3.74, .50), (3.72, .68)], .06), sg * .505, .010, lambda x, h, sg=sg: -sg * .055 * sst(.60, .30, h))
    tube(bmC, [(3.55, sg * .045, .42), (3.62, sg * .05, .62), (3.72, sg * .05, .80), (3.82, sg * .05, .865), (3.90, sg * .05, .815)], .050, .006, 12)
carobj("RWingC", bmC, M_CARB, 50); carobj("RWingR", bmR, M_RED, 50)
bm = bmesh.new(); loft(bm, [(3.62, 0, .085, .20, .36, 3), (3.98, 0, .050, .22, .34, 3), (4.06, 0, .04, .235, .325, 3)], 12); carobj("Crash", bm, M_CARB)
bm = bmesh.new(); tube(bm, [(3.70, 0, .40), (4.0, 0, .415)], .052, None, 24); carobj("Pipe", bm, M_STEEL)
bm = bmesh.new(); loft(bm, [(4.062, 0, .026, .245, .315, 5), (4.070, 0, .026, .245, .315, 5)], 3)
for sg in (-1, 1): loft(bm, [(4.180, sg * .505, .0035, .62, .86, 5), (4.186, sg * .505, .0035, .62, .86, 5)], 3)
TAIL = carobj("TailLight", bm, M_TAIL)

# ── suspension + wheel bodies ──
bm = bmesh.new(); H = -G      # hub height
for sg in (-1, 1):
    hy = sg * (YM - .16)
    for a, b_ in (((-.28, sg * .14, .42), (-.02, hy, H + .13)), ((.34, sg * .20, .47), (.02, hy, H + .13)), ((-.22, sg * .13, .24), (-.02, hy, H - .13)), ((.42, sg * .20, .22), (.02, hy, H - .13)), ((.10, sg * .18, .54), (.0, hy, H - .11)), ((-.12, sg * .15, .40), (-.11, hy, H + .06))): tube(bm, [a, b_], .022, .0075, 12)
    for a, b_ in (((2.95, sg * .18, .40), (WB - .04, hy, H + .13)), ((3.62, sg * .10, .38), (WB + .04, hy, H + .13)), ((2.90, sg * .20, .20), (WB - .04, hy, H - .13)), ((3.65, sg * .10, .20), (WB + .04, hy, H - .13)), ((3.05, sg * .16, .24), (WB, hy, H + .12)), ((3.60, sg * .08, .30), (WB, hy, H))): tube(bm, [a, b_], .024 if b_[2] != H else .03, .0085 if b_[2] != H else .03, 12)
carobj("Arms", bm, M_CARB)
bm = bmesh.new()
for x in (0, WB):
    for sg in (-1, 1): revolve_bm(bm, [(.02, sg * .80 + YM - sg * .135), (.195, sg * .80 + YM - sg * .135), (.205, sg * .80 + YM - sg * .15), (.18, sg * .80 + YM - sg * .235), (.02, sg * .80 + YM - sg * .24)], seg=48, center=(x, 0))
drum = carobj("Ducts", bm, M_CARB)
WHEELS = []
def clone(src, par):
    c = bpy.data.objects.new(src.name + "_c", src.data); link(c); c.parent = par; c.location = src.location
    for md in src.modifiers:
        m2_ = c.modifiers.new(md.name, md.type)
        for k in ('mode', 'voxel_size', 'factor', 'iterations'):
            if hasattr(md, k):
                try: setattr(m2_, k, getattr(md, k))
                except Exception: pass
    c["heat"] = 0.0; return c
dg = bpy.context.evaluated_depsgraph_get(); dg.update(); star.data = bpy.data.meshes.new_from_object(star.evaluated_get(dg)); star.modifiers.clear()
for x, side, wide in ((WB, -1, 1.22), (0, 1, 1.0), (WB, 1, 1.22)):
    e0 = bpy.data.objects.new("Corner", None); link(e0); e0.parent = CAR; e0.location = (x, YM + side * YM if side > 0 else 0, 0); e0.scale = (1, side * -1 * wide, 1)
    sp_ = bpy.data.objects.new("SpinC", None); link(sp_); sp_.parent = e0; WHEELS.append(sp_)
    for src in list(rotor.children) + list(rim.children) + [tyre]: clone(src, sp_)
HOT = [o for w in WHEELS for o in w.children]
# the name on the engine cover and nose, laid on the surface
def decal(txt, size, loc, rot, mat, d=(0, 1, 0)):
    cu = bpy.data.curves.new("txt", 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.shear = .25; cu.space_character = 1.22; cu.offset = .0025
    try: cu.font = bpy.data.fonts.load(os.path.join(MAPS, "decal.ttf"))
    except Exception as e: print("font", e)
    o = bpy.data.objects.new("txt", cu); link(o); o.location = loc; o.rotation_euler = rot
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(6): bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .010], cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces)
    from mathutils.bvhtree import BVHTree; tr = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get()); D = Vector(d)
    for v in bm.verts:
        h_, nrm, _, _ = tr.ray_cast(v.co, D)
        if h_: v.co = h_ - D * .003
    bm.to_mesh(me); bm.free(); return new_obj("Decal", me, mat, CAR)
M_WHITE = car_paint("WhiteInk", (.75, .75, .75))
for sg in (-1, 1): decal("FSE LA", .20, PV(1.93, sg * 1.2, .385), (radians(90), 0, 0 if sg < 0 else pi), M_WHITE, (0, -sg, 0))
print("CAR", round(time.time() - T_START, 1))
