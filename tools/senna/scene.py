"""Car render. blender -b -P scene.py -- --npz body.npz --env env.npy --shots drive:0-31,zoom:0-39 --w 1920 --h 1080 --spp 96 --out dir [--gpu] [--solid]"""
import bpy, sys, math, os, numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--")+1:]; arg = lambda k, d=None: A[A.index(k)+1] if k in A else d
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
RX, RY = int(arg("--w", 1920)), int(arg("--h", 1080)); PORT = RY > RX
# ------------------------------------------------ materials
def mat(name, base, rough, metal=0., coat=0., coatr=.03, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = coatr; p.inputs["Specular IOR Level"].default_value = spec; return m
M = dict(paint=mat("paint", (.74, .74, .735), .45, coat=1, coatr=.02), black=mat("black", (.007, .007, .008), .3, coat=1, coatr=.03),
 lens=mat("lens", (.75, .77, .8), .12, coat=1), amber=mat("amber", (.75, .16, .01), .15, coat=1), chrome=mat("chrome", (.62, .62, .64), .16, 1.),
 rim=mat("rim", (.055, .056, .060), .30, .9, .5, .12), rimlip=mat("rimlip", (.42, .42, .43), .20, 1.), nut=mat("nut", (.55, .012, .010), .24, .85, .4),
 rubber=mat("rubber", (.018, .018, .019), .62, spec=.35), disc=mat("disc", (.17, .17, .176), .34, .55), hat=mat("hat", (.13, .13, .14), .33, .9),
 caliper=mat("caliper", (.50, .006, .008), .35, coat=1, coatr=.04), under=mat("under", (.006, .006, .006), .85, spec=.2), alcantara=mat("alcantara", (.028, .028, .030), .9, spec=.2), leather=mat("leather", (.05, .05, .053), .55))
# carbon: 2x2 twill, very low contrast under clear coat
cm = mat("carbon", (.02, .02, .022), .38, 0, .7, .11); M["carbon"] = cm; nt = cm.node_tree; L = nt.links; new = nt.nodes.new
tc = new("ShaderNodeTexCoord"); sx = new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0])
def mth(op, a, b=None):
    n = new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
U = mth("FLOOR", mth("MULTIPLY", sx.outputs[0], 1/.0026)); V = mth("FLOOR", mth("MULTIPLY", mth("ADD", sx.outputs[2], mth("MULTIPLY", sx.outputs[1], .7)), 1/.0026))
tw = mth("LESS_THAN", mth("FLOORED_MODULO", mth("ADD", U, V), 4), 2)
mx = new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(tw, mx.inputs["Factor"]); mx.inputs[6].default_value = (.012, .012, .013, 1); mx.inputs[7].default_value = (.040, .040, .043, 1); L.new(mx.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
# disc: fine circular grind
dm = M["disc"]; nt2 = dm.node_tree
p = nt2.nodes["Principled BSDF"]; p.inputs["Anisotropic"].default_value = .6
nz = nt2.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 260; nz.inputs["Detail"].default_value = 3; tco = nt2.nodes.new("ShaderNodeTexCoord"); nt2.links.new(tco.outputs["Object"], nz.inputs["Vector"])
mr = nt2.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .22; mr.inputs["To Max"].default_value = .50; nt2.links.new(nz.outputs[0], mr.inputs[0]); nt2.links.new(mr.outputs[0], p.inputs["Roughness"])
tg = nt2.nodes.new("ShaderNodeTangent"); tg.direction_type = "RADIAL"; tg.axis = "Y"; nt2.links.new(tg.outputs[0], p.inputs["Tangent"])
# glass: tint you can see through plus a clean reflection
gm = bpy.data.materials.new("glass"); gm.use_nodes = True; nt3 = gm.node_tree; nt3.nodes.clear(); n = nt3.nodes.new
o = n("ShaderNodeOutputMaterial"); mix = n("ShaderNodeMixShader"); tr = n("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.34, .37, .38, 1); gl = n("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .01; fr = n("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.75
nt3.links.new(fr.outputs[0], mix.inputs[0]); nt3.links.new(tr.outputs[0], mix.inputs[1]); nt3.links.new(gl.outputs[0], mix.inputs[2]); nt3.links.new(mix.outputs[0], o.inputs[0]); M["glass"] = gm; sm = gm.copy(); [setattr(q.inputs[0], "default_value", (.05, .055, .06, 1)) for q in sm.node_tree.nodes if q.type == "BSDF_TRANSPARENT"]; M["smoke"] = sm
lp = M["lens"].node_tree.nodes["Principled BSDF"]
drl = mat("drl", (.8, .8, .8), .2); d = drl.node_tree.nodes["Principled BSDF"]; d.inputs["Emission Color"].default_value = (1, .96, .9, 1); d.inputs["Emission Strength"].default_value = 5; M["drl"] = drl
# ------------------------------------------------ meshes
D = np.load(arg("--npz")); car = bpy.data.objects.new("car", None); body = bpy.data.objects.new("body", None); sc.collection.objects.link(car); sc.collection.objects.link(body); body.parent = car
spin = {}
for t, x, r in (("F", 0, .327), ("R", 2.67, .3485)):
    e = bpy.data.objects.new("spin"+t, None); sc.collection.objects.link(e); e.parent = car; e.location = (x, 0, r); spin[t] = (e, x, r)
TURN = ("spokes", "flange", "barrel", "hubring", "nut", "cap", "tyre", "disc", "discback", "hat", "bobbins"); FIX = ("caliper", "liner")
OVER = dict(marker="amber", drl="drl")
for key in [k for k in D.files if k.endswith("|V")]:
    nme, mt, _ = key.split("|"); Vv, Nn, F = D[key], D[f"{nme}|{mt}|N"], D[f"{nme}|{mt}|F"]; base = nme[:-1]
    for s in ((-1,) if nme.endswith("!") else (-1, 1)):
        P = Vv*[1, s, 1]; Q = Nn*[1, s, 1]; f = F if s > 0 else F[:, ::-1]; par = body
        if nme[-1] in "FR" and base in TURN: par = spin[nme[-1]][0]; P = P-[spin[nme[-1]][1], 0, spin[nme[-1]][2]]
        elif nme[-1] in "FR" and base in FIX: par = car
        me = bpy.data.meshes.new(nme); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.loops.add(len(f)*3); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, len(f)*3, 3, dtype=np.int32)); me.update(calc_edges=True); me.validate()
        me.shade_smooth(); me.normals_split_custom_set_from_vertices(Q.astype(np.float32)); me.materials.append(M[OVER.get(nme, mt)]); ob = bpy.data.objects.new(nme, me); sc.collection.objects.link(ob); ob.parent = par
# caliper lettering
for t, sg in (("F", 1), ("R", -1)):
    cu = bpy.data.curves.new("fse"+t, "FONT"); cu.body = "FSE"; cu.size = .034; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = .0006; cu.space_character = 1.15; ob = bpy.data.objects.new("fse"+t, cu); sc.collection.objects.link(ob); ob.parent = car
    m = mat("ink"+t, (.8, .8, .8), .4); cu.materials.append(m); x, r = spin[t][1:]; wf = .938 if t == "F" else .945
    ob.location = (x+sg*.192, -(wf-.088+.0375), r-.012); ob.rotation_euler = (math.pi/2, sg*math.radians(-90), 0)
# ------------------------------------------------ light
env = np.load(arg("--env")); im = bpy.data.images.new("env", env.shape[1], env.shape[0], float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"
im.pixels.foreach_set(np.concatenate([env[::-1], np.ones(env.shape[:2]+(1,), np.float32)], 2).astype(np.float32).ravel()); im.update()
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = im; mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(float(arg("--envrot", -90)))); tc = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = float(arg("--envk", .66))
sl = bpy.data.lights.new("sun", "SUN"); sl.energy = float(arg("--sun", 3.4)); sl.color = (1, .77, .56); sl.angle = math.radians(3); so = bpy.data.objects.new("sun", sl); sc.collection.objects.link(so)
az, el = math.radians(62), math.radians(13); frm = Vector((-math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el))); so.rotation_euler = frm.to_track_quat("Z", "Y").to_euler()
bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.object; g.data.materials.append(mat("road", (.085, .080, .080), .75)); g.is_shadow_catcher = "--solid" not in A
# ------------------------------------------------ choreography
ND, NZ = 32, 40
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_width = 36; cd.sensor_fit = "HORIZONTAL"; cd.clip_start = .05
P0, T0 = Vector((1.36, -9.6, 1.02)), Vector((1.36, 0, .93)); HF0 = math.radians(43 if not PORT else 34)
P1, T1 = Vector((-.02, -2.35, .345)), Vector((0, -.80, .327)); HF1 = math.radians(43 if not PORT else 26)
X0 = 9.6
def ez(u): return u*u*u*(u*(u*6-15)+10)
def state(kind, i):
    """car x, body pitch, camera pos, target, hfov"""
    if kind == "drive":
        u = i/(ND-1); x = X0*(1-u)**1.75; pitch = math.radians(-.42)*math.exp(-((u-.86)/.10)**2)*1.0; return x, pitch, P0, T0, HF0
    u = max(0, min(1, i/(NZ-1))); k = ez(u)
    d0, d1 = math.log(9.6), math.log(2.35); dist = math.exp(d0+(d1-d0)*k); f = (dist-2.35)/(9.6-2.35)     # constant-feel approach
    P = P1.lerp(P0, f); T = T1.lerp(T0, f**.85); P.x += -.30*math.sin(math.pi*k); return 0, 0, P, T, HF1+(HF0-HF1)*f
def setkeys(kind, i, fr):
    x, pitch, P, T, hf = state(kind, i); car.location.x = x; car.keyframe_insert("location", frame=fr); body.rotation_euler.y = pitch; body.keyframe_insert("rotation_euler", frame=fr)
    for t, (e, ex, r) in spin.items(): e.rotation_euler.y = x/r+math.radians(6 if t == "F" else 20); e.keyframe_insert("rotation_euler", frame=fr)
    cam.location = P; cam.rotation_euler = (T-P).to_track_quat("-Z", "Y").to_euler(); cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_euler", frame=fr); cd.lens = 18/math.tan(hf/2); cd.keyframe_insert("lens", frame=fr)
def linear(o):
    a = o.animation_data and o.animation_data.action
    if not a: return
    try: fc = a.fcurves
    except AttributeError: fc = [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
    for c in fc:
        for k in c.keyframe_points: k.interpolation = "LINEAR"
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.samples = int(arg("--spp", 32)); cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 8; cy.transparent_max_bounces = 16; cy.use_adaptive_sampling = True; cy.adaptive_threshold = float(arg("--thr", .02)); cy.sample_clamp_indirect = 6
if "--gpu" in A:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices()
    for dv in pr.devices: dv.use = dv.type == "METAL"
    cy.device = "GPU"
sc.render.film_transparent = "--solid" not in A; cy.film_transparent_glass = True
sc.render.resolution_x, sc.render.resolution_y = RX, RY; sc.render.resolution_percentage = 100; sc.render.use_persistent_data = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = arg("--look", "AgX - Medium High Contrast"); sc.view_settings.exposure = float(arg("--ev", .35))
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "16" if "--p16" in A else "8"
if arg("--border"):   # x0,y0,x1,y1 as fractions from the top left, drawn at --scale percent
    b = [float(v) for v in arg("--border").split(",")]; r = sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b[0], b[2], 1-b[3], 1-b[1]; r.resolution_percentage = int(arg("--scale", 200))
out = arg("--out"); os.makedirs(out, exist_ok=True)
for part in arg("--shots").split(","):
    kind, rg = part.split(":"); a, *b = rg.split("-"); idx = range(int(a), int(b[0].split("/")[0])+1, int(b[0].split("/")[1]) if b and "/" in b[0] else 1) if b else [int(a)]
    for o in (car, body, cam, cd, *[s[0] for s in spin.values()]): o.animation_data_clear()
    N_ = ND if kind == "drive" else NZ
    for i in range(-1, N_+1): setkeys(kind, i if kind == "zoom" else min(i, N_-1), i+10)
    for o in (car, body, cam, cd, *[s[0] for s in spin.values()]): linear(o)
    sc.render.use_motion_blur = kind == "drive"; sc.render.motion_blur_shutter = .28
    for i in idx:
        f = f"{out}/{kind}_{i:03d}.png"
        if os.path.exists(f) and "--force" not in A: continue
        sc.frame_set(i+10); sc.render.filepath = f; bpy.ops.render.render(write_still=True); print("DONE", f, flush=True)
