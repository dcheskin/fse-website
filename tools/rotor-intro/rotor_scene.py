# FSE intro: carbon-ceramic brake rotor, built from code, rendered with Cycles.
# Usage: Blender -b --factory-startup -P rotor_scene.py -- --frames 1,40,90 --res 720 --samples 64 --out ~/fse-intro/out/test
#        Blender -b --factory-startup -P rotor_scene.py -- --anim 1 102 --res 1080 --samples 160 --out ~/fse-intro/out/final
import bpy, bmesh, sys, os, math, random
from math import sin, cos, pi, radians, sqrt
from mathutils import Vector, Matrix, Euler

# ───────────────────────── args ─────────────────────────
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None, cast=str):
    if name in argv:
        return cast(argv[argv.index(name) + 1])
    return default
RES = arg("--res", 720, int)
SAMPLES = arg("--samples", 64, int)
OUT = os.path.expanduser(arg("--out", "~/fse-intro/out/test"))
FRAMES = arg("--frames", None)
ANIM = None
if "--anim" in argv:
    i = argv.index("--anim"); ANIM = (int(argv[i + 1]), int(argv[i + 2]))
SAVE_BLEND = "--save-blend" in argv
NO_SPARKS = "--no-sparks" in argv
PREVIEW_PNG = "--png" in argv
CALIPER = "--caliper" in argv
STATIC = "--static" in argv
HEAT_SCALE = arg("--heat-scale", 1.0, float)
import time
T_START = time.time()
os.makedirs(OUT, exist_ok=True)

FPS = 30
DUR = 3.0                       # seconds
NFR = int(round(DUR * FPS))     # 102 frames
random.seed(7)

# ───────────────────────── timeline functions ─────────────────────────
T_BRAKE0, T_BRAKE1 = 0.55, 2.45
W0, W1, W_END = 14.0, 0.22, 0.09          # rotor speed, rev/s

def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def smoother(x):
    x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)

def omega(t):
    if t < T_BRAKE0: return W0
    if t < T_BRAKE1:
        s = (t - T_BRAKE0) / (T_BRAKE1 - T_BRAKE0)
        return W1 + (W0 - W1) * (1 - s) ** 2.3
    s = min(1.0, (t - T_BRAKE1) / 0.6)
    return W1 + (W_END - W1) * smooth(s)

def integrate(f, t, dt=1 / 2400):
    n = max(1, int(t / dt)); h = t / n; acc = 0.0
    for i in range(n): acc += f((i + 0.5) * h) * h
    return acc

def heat(t):
    s = (t - (T_BRAKE0 + 0.08)) / (T_BRAKE1 - T_BRAKE0 - 0.05)
    h = smooth(s) ** 1.15
    if t > T_BRAKE1: h = 1.0 - 0.035 * (0.5 - 0.5 * cos((t - T_BRAKE1) * 9.0))
    return max(0.0, h)

def cam_progress(t):
    return smoother((t - 0.30) / (2.40 - 0.30))

# ───────────────────────── scene reset ─────────────────────────
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, NFR
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
col = scene.collection

def link(o):
    col.objects.link(o); return o

def new_obj(name, mesh, mat=None, parent=None):
    o = bpy.data.objects.new(name, mesh)
    link(o)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def finish(bm, name, smooth_angle=38):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    try:
        me.set_sharp_from_angle(angle=radians(smooth_angle))
    except Exception as e:
        print("sharp-from-angle unavailable:", e)
    return me

def revolve_bm(bm, profile, seg=192, a0=0.0, a1=2 * pi, center=(0, 0)):
    """Revolve closed (r, y) profile around Y. Full circle when a1-a0 == 2pi."""
    full = abs((a1 - a0) - 2 * pi) < 1e-9
    na = seg if full else seg + 1
    rings = []
    for (r, y) in profile:
        ring = []
        for j in range(na):
            a = a0 + (a1 - a0) * j / seg
            ring.append(bm.verts.new((center[0] + r * cos(a), y, center[1] + r * sin(a))))
        rings.append(ring)
    n = len(profile)
    for i in range(n):
        A, B = rings[i], rings[(i + 1) % n]
        for j in range(seg):
            j2 = (j + 1) % na if full else j + 1
            bm.faces.new((A[j], A[j2], B[j2], B[j]))
    if not full:
        bm.faces.new([rings[i][0] for i in range(n)])
        bm.faces.new([rings[i][na - 1] for i in reversed(range(n))])

def revolve(name, profile, seg=192, **kw):
    bm = bmesh.new(); revolve_bm(bm, profile, seg, **kw)
    return finish(bm, name)

def cyl_bm(bm, cx, cz, r, y0, y1, seg=24):
    top = [bm.verts.new((cx + r * cos(2 * pi * j / seg), y0, cz + r * sin(2 * pi * j / seg))) for j in range(seg)]
    bot = [bm.verts.new((cx + r * cos(2 * pi * j / seg), y1, cz + r * sin(2 * pi * j / seg))) for j in range(seg)]
    for j in range(seg):
        j2 = (j + 1) % seg
        bm.faces.new((top[j], top[j2], bot[j2], bot[j]))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))

def boolean_cut(obj, cutter_mesh):
    _b = bmesh.new(); _b.from_mesh(cutter_mesh); bmesh.ops.recalc_face_normals(_b, faces=_b.faces); _b.to_mesh(cutter_mesh); _b.free()
    cutter = bpy.data.objects.new(obj.name + "_cut", cutter_mesh); link(cutter)
    m = obj.modifiers.new("cut", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cutter
    try: m.solver = 'EXACT'
    except Exception: pass
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.clear()
    old = obj.data; mats = list(old.materials)
    obj.data = me
    print("boolean", obj.name, "faces", len(old.polygons), "->", len(me.polygons))
    for p in me.polygons: p.use_smooth = True
    try: me.set_sharp_from_angle(angle=radians(38))
    except Exception: pass
    bpy.data.objects.remove(cutter)
    return obj

# ───────────────────────── materials ─────────────────────────
def nodes_of(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    return nt, nt.nodes, nt.links

def N(nodes, type_, **props):
    n = nodes.new(type_)
    for k, v in props.items():
        if k.startswith("in_"):
            key = k[3:]
            key = int(key) if key.isdigit() else key.replace("_", " ")
            n.inputs[key].default_value = v
        else:
            setattr(n, k, v)
    return n

def set_in(node, names, value):
    for nm in names:
        if nm in node.inputs:
            node.inputs[nm].default_value = value; return True
    print("WARN: no input", names, "on", node.bl_idname); return False

def bevel_normal(nodes, links, radius=0.0007, samples=4):
    b = nodes.new('ShaderNodeBevel'); b.samples = samples
    b.inputs['Radius'].default_value = radius
    return b

HEAT_OBJ = None  # object whose custom props drive heat

def mat_ceramic():
    mat = bpy.data.materials.new("CarbonCeramic")
    nt, nodes, links = nodes_of(mat)
    out = N(nodes, 'ShaderNodeOutputMaterial')
    bsdf = N(nodes, 'ShaderNodeBsdfPrincipled')
    tc = N(nodes, 'ShaderNodeTexCoord')
    # radius from axis (object space XZ)
    sep = N(nodes, 'ShaderNodeSeparateXYZ'); links.new(tc.outputs['Object'], sep.inputs[0])
    comb = N(nodes, 'ShaderNodeCombineXYZ'); links.new(sep.outputs['X'], comb.inputs['X']); links.new(sep.outputs['Z'], comb.inputs['Y'])
    rad = N(nodes, 'ShaderNodeVectorMath', operation='LENGTH'); links.new(comb.outputs[0], rad.inputs[0])
    R = rad.outputs['Value']

    # chopped-fibre speckle
    vor = N(nodes, 'ShaderNodeTexVoronoi', feature='F1'); vor.inputs['Scale'].default_value = 900
    links.new(tc.outputs['Object'], vor.inputs['Vector'])
    noiseA = N(nodes, 'ShaderNodeTexNoise'); noiseA.inputs['Scale'].default_value = 260; noiseA.inputs['Detail'].default_value = 6
    links.new(tc.outputs['Object'], noiseA.inputs['Vector'])
    noiseB = N(nodes, 'ShaderNodeTexNoise'); noiseB.inputs['Scale'].default_value = 22; noiseB.inputs['Detail'].default_value = 4
    links.new(tc.outputs['Object'], noiseB.inputs['Vector'])
    # fibre flecks: bright short strands
    fleck = N(nodes, 'ShaderNodeTexNoise'); fleck.inputs['Scale'].default_value = 520; fleck.inputs['Detail'].default_value = 2
    mapf = N(nodes, 'ShaderNodeMapping'); mapf.inputs['Scale'].default_value = (1.0, 1.0, 0.18); mapf.inputs['Rotation'].default_value = (0.3, 0.9, 0.4)
    links.new(tc.outputs['Object'], mapf.inputs['Vector']); links.new(mapf.outputs[0], fleck.inputs['Vector'])
    fleck_ramp = N(nodes, 'ShaderNodeValToRGB')
    fleck_ramp.color_ramp.elements[0].position = 0.62; fleck_ramp.color_ramp.elements[1].position = 0.72
    links.new(fleck.outputs['Fac'], fleck_ramp.inputs['Fac'])

    base_ramp = N(nodes, 'ShaderNodeValToRGB')
    base_ramp.color_ramp.elements[0].position = 0.25; base_ramp.color_ramp.elements[0].color = (0.018, 0.0185, 0.020, 1)
    base_ramp.color_ramp.elements[1].position = 0.8; base_ramp.color_ramp.elements[1].color = (0.060, 0.061, 0.065, 1)
    mixn = N(nodes, 'ShaderNodeMath', operation='ADD'); links.new(noiseA.outputs['Fac'], mixn.inputs[0])
    mul_v = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); mul_v.inputs[1].default_value = 0.35
    links.new(vor.outputs['Distance'], mul_v.inputs[0])
    # voronoi distance is tiny at this scale; normalise roughly
    vscale = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); vscale.inputs[1].default_value = 600
    links.new(vor.outputs['Distance'], vscale.inputs[0]); links.new(vscale.outputs[0], mul_v.inputs[0])
    links.new(mul_v.outputs[0], mixn.inputs[1])
    half = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); half.inputs[1].default_value = 0.72
    links.new(mixn.outputs[0], half.inputs[0])
    links.new(half.outputs[0], base_ramp.inputs['Fac'])
    col_f = N(nodes, 'ShaderNodeMix', data_type='RGBA'); col_f.blend_type = 'ADD'
    links.new(fleck_ramp.outputs['Color'], col_f.inputs['Factor'])
    links.new(base_ramp.outputs['Color'], col_f.inputs['A']); col_f.inputs['B'].default_value = (0.05, 0.05, 0.054, 1)
    # large-scale blotches (glaze / pad deposits)
    col_b = N(nodes, 'ShaderNodeMix', data_type='RGBA'); col_b.blend_type = 'MULTIPLY'
    blot = N(nodes, 'ShaderNodeMapRange'); blot.inputs['From Min'].default_value = 0.3; blot.inputs['From Max'].default_value = 0.75
    blot.inputs['To Min'].default_value = 0.0; blot.inputs['To Max'].default_value = 0.45
    links.new(noiseB.outputs['Fac'], blot.inputs['Value'])
    links.new(blot.outputs['Result'], col_b.inputs['Factor']); links.new(col_f.outputs['Result'], col_b.inputs['A'])
    col_b.inputs['B'].default_value = (0.55, 0.55, 0.56, 1)

    # concentric wear bands (rotation invariant: stay sharp under motion blur)
    rscale = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); rscale.inputs[1].default_value = 1.0
    links.new(R, rscale.inputs[0])
    band = N(nodes, 'ShaderNodeTexNoise', noise_dimensions='1D'); band.inputs['Scale'].default_value = 900; band.inputs['Detail'].default_value = 5
    links.new(rscale.outputs[0], band.inputs['W'])
    band2 = N(nodes, 'ShaderNodeTexNoise', noise_dimensions='1D'); band2.inputs['Scale'].default_value = 120; band2.inputs['Detail'].default_value = 3
    links.new(rscale.outputs[0], band2.inputs['W'])
    # swept area mask (pads touch 0.134..0.202)
    sw_in = N(nodes, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); sw_in.inputs['From Min'].default_value = 0.1325; sw_in.inputs['From Max'].default_value = 0.1365
    links.new(R, sw_in.inputs['Value'])
    sw_out = N(nodes, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); sw_out.inputs['From Min'].default_value = 0.2035; sw_out.inputs['From Max'].default_value = 0.2005
    links.new(R, sw_out.inputs['Value'])
    swept = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); links.new(sw_in.outputs['Result'], swept.inputs[0]); links.new(sw_out.outputs['Result'], swept.inputs[1])
    # only the flat faces are swept: |normal.y| ~ 1 in object space
    geo = N(nodes, 'ShaderNodeNewGeometry')
    vt = N(nodes, 'ShaderNodeVectorTransform', vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT')
    links.new(geo.outputs['True Normal'], vt.inputs[0])
    sepn = N(nodes, 'ShaderNodeSeparateXYZ'); links.new(vt.outputs[0], sepn.inputs[0])
    absn = N(nodes, 'ShaderNodeMath', operation='ABSOLUTE'); links.new(sepn.outputs['Y'], absn.inputs[0])
    flat = N(nodes, 'ShaderNodeMapRange'); flat.inputs['From Min'].default_value = 0.6; flat.inputs['From Max'].default_value = 0.95
    links.new(absn.outputs[0], flat.inputs['Value'])
    swept_f = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); links.new(swept.outputs[0], swept_f.inputs[0]); links.new(flat.outputs['Result'], swept_f.inputs[1])

    # swept area: a touch darker, glazed, with bands
    col_s = N(nodes, 'ShaderNodeMix', data_type='RGBA'); col_s.blend_type = 'MULTIPLY'
    bandmix = N(nodes, 'ShaderNodeMapRange'); bandmix.inputs['From Min'].default_value = 0.3; bandmix.inputs['From Max'].default_value = 0.7
    bandmix.inputs['To Min'].default_value = 0.62; bandmix.inputs['To Max'].default_value = 1.12
    bsum = N(nodes, 'ShaderNodeMath', operation='ADD'); links.new(band.outputs['Fac'], bsum.inputs[0]); links.new(band2.outputs['Fac'], bsum.inputs[1])
    bhalf = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); bhalf.inputs[1].default_value = 0.5; links.new(bsum.outputs[0], bhalf.inputs[0])
    links.new(bhalf.outputs[0], bandmix.inputs['Value'])
    bcol = N(nodes, 'ShaderNodeCombineColor');
    for ch in ('Red', 'Green', 'Blue'): links.new(bandmix.outputs['Result'], bcol.inputs[ch])
    links.new(swept_f.outputs[0], col_s.inputs['Factor']); links.new(col_b.outputs['Result'], col_s.inputs['A']); links.new(bcol.outputs[0], col_s.inputs['B'])
    links.new(col_s.outputs['Result'], bsdf.inputs['Base Color'])

    # roughness: matte raw ceramic, glazed swept band with streaks
    rough_raw = N(nodes, 'ShaderNodeMapRange'); rough_raw.inputs['To Min'].default_value = 0.52; rough_raw.inputs['To Max'].default_value = 0.78
    links.new(noiseA.outputs['Fac'], rough_raw.inputs['Value'])
    rough_sw = N(nodes, 'ShaderNodeMapRange'); rough_sw.inputs['From Min'].default_value = 0.3; rough_sw.inputs['From Max'].default_value = 0.7
    rough_sw.inputs['To Min'].default_value = 0.30; rough_sw.inputs['To Max'].default_value = 0.52
    links.new(bhalf.outputs[0], rough_sw.inputs['Value'])
    rough = N(nodes, 'ShaderNodeMix', data_type='FLOAT')
    links.new(swept_f.outputs[0], rough.inputs['Factor']); links.new(rough_raw.outputs['Result'], rough.inputs['A']); links.new(rough_sw.outputs['Result'], rough.inputs['B'])
    links.new(rough.outputs['Result'], bsdf.inputs['Roughness'])
    set_in(bsdf, ['Specular IOR Level', 'Specular'], 0.5)
    an = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); an.inputs[1].default_value = 0.0; links.new(swept_f.outputs[0], an.inputs[0])
    links.new(an.outputs[0], bsdf.inputs['Anisotropic'])
    tan = N(nodes, 'ShaderNodeTangent', direction_type='RADIAL', axis='Y'); links.new(tan.outputs[0], bsdf.inputs['Tangent'])

    # bump: pores + grooves, on top of rounded edges
    bev = bevel_normal(nodes, links, 0.0009)
    bump1 = N(nodes, 'ShaderNodeBump'); bump1.inputs['Strength'].default_value = 0.22; bump1.inputs['Distance'].default_value = 0.0004
    links.new(noiseA.outputs['Fac'], bump1.inputs['Height']); links.new(bev.outputs['Normal'], bump1.inputs['Normal'])
    bump2 = N(nodes, 'ShaderNodeBump'); bump2.inputs['Distance'].default_value = 0.00015
    bstr = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); bstr.inputs[1].default_value = 0.5; links.new(swept_f.outputs[0], bstr.inputs[0])
    links.new(bstr.outputs[0], bump2.inputs['Strength']); links.new(band.outputs['Fac'], bump2.inputs['Height']); links.new(bump1.outputs['Normal'], bump2.inputs['Normal'])
    links.new(bump2.outputs['Normal'], bsdf.inputs['Normal'])

    # ── heat ──
    attr = N(nodes, 'ShaderNodeAttribute', attribute_type='OBJECT', attribute_name='heat')
    H = attr.outputs['Fac']
    # radial profile: hottest in the middle of the swept band, vents and edges cooler
    prof_in = N(nodes, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); prof_in.inputs['From Min'].default_value = 0.128; prof_in.inputs['From Max'].default_value = 0.160
    prof_in.inputs['To Min'].default_value = 0.56; prof_in.inputs['To Max'].default_value = 1.0
    links.new(R, prof_in.inputs['Value'])
    prof_out = N(nodes, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); prof_out.inputs['From Min'].default_value = 0.207; prof_out.inputs['From Max'].default_value = 0.184
    prof_out.inputs['To Min'].default_value = 0.70; prof_out.inputs['To Max'].default_value = 1.0
    links.new(R, prof_out.inputs['Value'])
    prof = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); links.new(prof_in.outputs['Result'], prof.inputs[0]); links.new(prof_out.outputs['Result'], prof.inputs[1])
    # hot bands + blotches
    hb = N(nodes, 'ShaderNodeMapRange'); hb.inputs['From Min'].default_value = 0.3; hb.inputs['From Max'].default_value = 0.7; hb.inputs['To Min'].default_value = 0.84; hb.inputs['To Max'].default_value = 1.05
    links.new(band2.outputs['Fac'], hb.inputs['Value'])
    hn = N(nodes, 'ShaderNodeMapRange'); hn.inputs['To Min'].default_value = 0.90; hn.inputs['To Max'].default_value = 1.08
    links.new(noiseB.outputs['Fac'], hn.inputs['Value'])
    p2 = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); links.new(prof.outputs[0], p2.inputs[0]); links.new(hb.outputs['Result'], p2.inputs[1])
    p3 = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); links.new(p2.outputs[0], p3.inputs[0]); links.new(hn.outputs['Result'], p3.inputs[1])
    hl = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); links.new(p3.outputs[0], hl.inputs[0]); links.new(H, hl.inputs[1])
    HL = hl.outputs[0]
    temp = N(nodes, 'ShaderNodeMapRange'); temp.inputs['To Min'].default_value = 760; temp.inputs['To Max'].default_value = 1650
    links.new(HL, temp.inputs['Value'])
    bb = N(nodes, 'ShaderNodeBlackbody'); links.new(temp.outputs['Result'], bb.inputs['Temperature'])
    pw = N(nodes, 'ShaderNodeMath', operation='POWER'); pw.inputs[1].default_value = 3.2; links.new(HL, pw.inputs[0])
    es0 = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); es0.inputs[1].default_value = 34.0; links.new(pw.outputs[0], es0.inputs[0])
    absy = N(nodes, 'ShaderNodeMath', operation='ABSOLUTE'); links.new(sep.outputs['Y'], absy.inputs[0])
    outer = N(nodes, 'ShaderNodeMapRange'); outer.inputs['From Min'].default_value = 0.012; outer.inputs['From Max'].default_value = 0.0185
    links.new(absy.outputs[0], outer.inputs['Value'])
    fm0 = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); links.new(flat.outputs['Result'], fm0.inputs[0]); links.new(outer.outputs['Result'], fm0.inputs[1])
    facemask = N(nodes, 'ShaderNodeMapRange'); facemask.inputs['To Min'].default_value = 0.07; facemask.inputs['To Max'].default_value = 1.0
    links.new(fm0.outputs[0], facemask.inputs['Value'])
    es = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); links.new(es0.outputs[0], es.inputs[0]); links.new(facemask.outputs['Result'], es.inputs[1])
    links.new(bb.outputs['Color'], bsdf.inputs['Emission Color'])
    links.new(es.outputs[0], bsdf.inputs['Emission Strength'])
    links.new(bsdf.outputs[0], out.inputs['Surface'])
    return mat

def mat_metal(name, color, rough=0.3, radial_aniso=0.0, bevel_r=0.0006, brushed=0.0):
    mat = bpy.data.materials.new(name)
    nt, nodes, links = nodes_of(mat)
    out = N(nodes, 'ShaderNodeOutputMaterial'); bsdf = N(nodes, 'ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (*color, 1); bsdf.inputs['Metallic'].default_value = 1.0
    tc = N(nodes, 'ShaderNodeTexCoord')
    n1 = N(nodes, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 60; n1.inputs['Detail'].default_value = 5
    links.new(tc.outputs['Object'], n1.inputs['Vector'])
    mr = N(nodes, 'ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.8; mr.inputs['To Max'].default_value = rough * 1.25
    links.new(n1.outputs['Fac'], mr.inputs['Value'])
    rough_out = mr.outputs['Result']
    bev = bevel_normal(nodes, links, bevel_r)
    normal_out = bev.outputs['Normal']
    if radial_aniso > 0:
        set_in(bsdf, ['Anisotropic'], radial_aniso)
        tan = N(nodes, 'ShaderNodeTangent', direction_type='RADIAL', axis='Y')
        links.new(tan.outputs[0], bsdf.inputs['Tangent'])
        # lathe lines
        sep = N(nodes, 'ShaderNodeSeparateXYZ'); links.new(tc.outputs['Object'], sep.inputs[0])
        comb = N(nodes, 'ShaderNodeCombineXYZ'); links.new(sep.outputs['X'], comb.inputs['X']); links.new(sep.outputs['Z'], comb.inputs['Y'])
        rad = N(nodes, 'ShaderNodeVectorMath', operation='LENGTH'); links.new(comb.outputs[0], rad.inputs[0])
        ln = N(nodes, 'ShaderNodeTexNoise', noise_dimensions='1D'); ln.inputs['Scale'].default_value = 2600; ln.inputs['Detail'].default_value = 2
        links.new(rad.outputs['Value'], ln.inputs['W'])
        bump = N(nodes, 'ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.12; bump.inputs['Distance'].default_value = 0.00008
        links.new(ln.outputs['Fac'], bump.inputs['Height']); links.new(normal_out, bump.inputs['Normal'])
        normal_out = bump.outputs['Normal']
    links.new(rough_out, bsdf.inputs['Roughness'])
    links.new(normal_out, bsdf.inputs['Normal'])
    links.new(bsdf.outputs[0], out.inputs['Surface'])
    return mat

def mat_paint(name, color):
    mat = bpy.data.materials.new(name)
    nt, nodes, links = nodes_of(mat)
    out = N(nodes, 'ShaderNodeOutputMaterial'); bsdf = N(nodes, 'ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = 0.42
    set_in(bsdf, ['Coat Weight', 'Clearcoat'], 1.0)
    set_in(bsdf, ['Coat Roughness', 'Clearcoat Roughness'], 0.07)
    tc = N(nodes, 'ShaderNodeTexCoord')
    n1 = N(nodes, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 420; n1.inputs['Detail'].default_value = 3
    links.new(tc.outputs['Object'], n1.inputs['Vector'])
    n2 = N(nodes, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1800; n2.inputs['Detail'].default_value = 2
    links.new(tc.outputs['Object'], n2.inputs['Vector'])
    bev = bevel_normal(nodes, links, 0.0022, 6)
    bump = N(nodes, 'ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.10; bump.inputs['Distance'].default_value = 0.0005
    links.new(n1.outputs['Fac'], bump.inputs['Height']); links.new(bev.outputs['Normal'], bump.inputs['Normal'])
    bump2 = N(nodes, 'ShaderNodeBump'); bump2.inputs['Strength'].default_value = 0.06; bump2.inputs['Distance'].default_value = 0.0001
    links.new(n2.outputs['Fac'], bump2.inputs['Height']); links.new(bump.outputs['Normal'], bump2.inputs['Normal'])
    links.new(bump2.outputs['Normal'], bsdf.inputs['Normal'])
    if 'Coat Normal' in bsdf.inputs:
        cb = bevel_normal(nodes, links, 0.0022, 6)
        cbump = N(nodes, 'ShaderNodeBump'); cbump.inputs['Strength'].default_value = 0.035; cbump.inputs['Distance'].default_value = 0.0005
        links.new(n1.outputs['Fac'], cbump.inputs['Height']); links.new(cb.outputs['Normal'], cbump.inputs['Normal'])
        links.new(cbump.outputs['Normal'], bsdf.inputs['Coat Normal'])
    links.new(bsdf.outputs[0], out.inputs['Surface'])
    return mat

def mat_plain(name, color, rough=0.8, metallic=0.0):
    mat = bpy.data.materials.new(name)
    nt, nodes, links = nodes_of(mat)
    out = N(nodes, 'ShaderNodeOutputMaterial'); bsdf = N(nodes, 'ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (*color, 1); bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    bev = bevel_normal(nodes, links, 0.0008); links.new(bev.outputs['Normal'], bsdf.inputs['Normal'])
    links.new(bsdf.outputs[0], out.inputs['Surface'])
    return mat

def mat_emit(name, color, strength):
    mat = bpy.data.materials.new(name)
    nt, nodes, links = nodes_of(mat)
    out = N(nodes, 'ShaderNodeOutputMaterial'); em = N(nodes, 'ShaderNodeEmission')
    em.inputs['Color'].default_value = (*color, 1); em.inputs['Strength'].default_value = strength
    links.new(em.outputs[0], out.inputs['Surface'])
    return mat

M_CER = mat_ceramic()
M_HAT = mat_metal("HatAnodized", (0.060, 0.062, 0.070), rough=0.34, radial_aniso=0.55)
M_STEEL = mat_metal("Hardware", (0.62, 0.58, 0.52), rough=0.26, bevel_r=0.0004)
M_HUB = mat_metal("Hub", (0.30, 0.30, 0.31), rough=0.38, radial_aniso=0.5)
M_PAINT = mat_paint("CaliperPaint", (0.50, 0.004, 0.006))
M_PAD = mat_plain("Pad", (0.02, 0.02, 0.02), rough=0.9)
M_BACK = mat_metal("PadBacking", (0.09, 0.09, 0.095), rough=0.5)

# ───────────────────────── rotor (spins) ─────────────────────────
rotor = bpy.data.objects.new("Rotor", None); link(rotor)

R_IN, R_OUT = 0.112, 0.2055
Y_F0, Y_F1 = -0.019, -0.0075     # camera-side plate
Y_B0, Y_B1 = 0.0075, 0.019       # far plate
CH = 0.0012

def plate_profile(y0, y1):
    return [(R_IN + CH, y0), (R_OUT - CH, y0), (R_OUT, y0 + CH), (R_OUT, y1 - CH), (R_OUT - CH, y1), (R_IN + CH, y1), (R_IN, y1 - CH), (R_IN, y0 + CH)]

# drilled hole pattern: curved rows, alternating 4 / 3 holes
holes = []
NROW = 24
for k in range(NROW):
    a_base = 2 * pi * k / NROW
    radii = [0.1435, 0.1590, 0.1745, 0.1900] if k % 2 == 0 else [0.1512, 0.1668, 0.1823]
    for r in radii:
        sweep = (r - 0.14) * 5.2          # rows lean back as they go out
        a = a_base - sweep
        holes.append((r * cos(a), r * sin(a)))
print("holes:", len(holes))

def make_plate(name, y0, y1):
    me = revolve(name, plate_profile(y0, y1), seg=256)
    o = new_obj(name, me, M_CER, rotor)
    bm = bmesh.new()
    for (x, z) in holes: cyl_bm(bm, x, z, 0.0037, y0 - 0.004, y1 + 0.004, seg=20)
    cm = bpy.data.meshes.new(name + "_cutter"); bm.to_mesh(cm); bm.free()
    boolean_cut(o, cm)
    return o

plate_f = make_plate("PlateFront", Y_F0, Y_F1)
plate_b = make_plate("PlateBack", Y_B0, Y_B1)

# vanes between the plates
bm = bmesh.new()
NV = 72
for k in range(NV):
    a = 2 * pi * k / NV
    r0, r1 = 0.119, 0.2035
    th = 0.0024
    pts = []
    for (r, sgn) in ((r0, -1), (r1, -1), (r1, 1), (r0, 1)):
        ang = a - (r - r0) * 2.2 + sgn * th / r
        pts.append((r * cos(ang), r * sin(ang)))
    top = [bm.verts.new((x, Y_F1 - 0.0005, z)) for (x, z) in pts]
    bot = [bm.verts.new((x, Y_B0 + 0.0005, z)) for (x, z) in pts]
    for j in range(4):
        j2 = (j + 1) % 4
        bm.faces.new((top[j], top[j2], bot[j2], bot[j]))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
vanes = new_obj("Vanes", finish(bm, "Vanes"), M_CER, rotor)
# inner web closing the vent channel near the hat
web = new_obj("Web", revolve("Web", [(R_IN, Y_F1 - 0.001), (0.121, Y_F1 - 0.001), (0.121, Y_B0 + 0.001), (R_IN, Y_B0 + 0.001)], seg=128), M_CER, rotor)

# hat (bell)
HAT_FACE_Y = -0.064
hat_prof = [
    (0.0345, HAT_FACE_Y), (0.0845, HAT_FACE_Y), (0.0875, HAT_FACE_Y + 0.0022),
    (0.0965, -0.029), (0.0985, -0.027),
    (0.1290, -0.027), (0.1300, -0.026), (0.1300, -0.0195), (0.1290, -0.019),
    (0.0900, -0.019), (0.0800, HAT_FACE_Y + 0.008), (0.0345, HAT_FACE_Y + 0.008),
]
hat = new_obj("Hat", revolve("Hat", hat_prof, seg=256), M_HAT, rotor)
bm = bmesh.new()
NB = 10
for k in range(5):   # lug holes
    a = 2 * pi * k / 5 + pi / 2
    cyl_bm(bm, 0.058 * cos(a), 0.058 * sin(a), 0.0082, HAT_FACE_Y - 0.01, HAT_FACE_Y + 0.02, seg=32)
for k in range(5):   # small locating / weight holes between lugs
    a = 2 * pi * (k + 0.5) / 5 + pi / 2
    cyl_bm(bm, 0.0725 * cos(a), 0.0725 * sin(a), 0.0034, HAT_FACE_Y - 0.01, HAT_FACE_Y + 0.02, seg=20)
for k in range(NB):  # scallops on the flange between bobbins
    a = 2 * pi * (k + 0.5) / NB
    cyl_bm(bm, 0.1405 * cos(a), 0.1405 * sin(a), 0.0235, -0.04, -0.01, seg=48)
cm = bpy.data.meshes.new("hat_cutter"); bm.to_mesh(cm); bm.free()
boolean_cut(hat, cm)

# bobbins (floating-disc hardware)
bob_prof = [(0.0001, -0.0335), (0.0052, -0.0335), (0.0052, -0.0318), (0.0034, -0.0318), (0.0034, -0.0300), (0.0001, -0.0300)]
bm = bmesh.new()
for k in range(NB):
    a = 2 * pi * k / NB
    c = (0.1205 * cos(a), 0.1205 * sin(a))
    # head with a hex-ish socket: outer washer + raised ring
    revolve_bm(bm, [(0.0001, -0.0270), (0.0088, -0.0270), (0.0088, -0.0296), (0.0080, -0.0304), (0.0058, -0.0304), (0.0058, -0.0326), (0.0050, -0.0334), (0.0030, -0.0334), (0.0030, -0.0312), (0.0001, -0.0312)], seg=6 if False else 28, center=c)
bobs = new_obj("Bobbins", finish(bm, "Bobbins", 30), M_STEEL, rotor)

# hub pilot + cap, visible through the bore and lug holes
hub_prof = [(0.0001, HAT_FACE_Y - 0.0035), (0.0135, HAT_FACE_Y - 0.0035), (0.0150, HAT_FACE_Y - 0.0020), (0.0150, HAT_FACE_Y + 0.0030), (0.0270, HAT_FACE_Y + 0.0030), (0.0290, HAT_FACE_Y + 0.0010), (0.0325, HAT_FACE_Y + 0.0010), (0.0338, HAT_FACE_Y + 0.0022), (0.0338, HAT_FACE_Y + 0.010),
            (0.078, HAT_FACE_Y + 0.010), (0.078, -0.022), (0.0001, -0.022)]
hub = new_obj("Hub", revolve("Hub", hub_prof, seg=96), M_HUB, rotor)

# ───────────────────────── caliper (static) ─────────────────────────
def arc_band_bm(bm, r0, r1, a0, a1, y0, y1, seg=48, round_ends=True):
    """Extruded annular sector with rounded ends."""
    rm = (r0 + r1) / 2; hw = (r1 - r0) / 2
    outline = []
    for j in range(seg + 1):
        a = a0 + (a1 - a0) * j / seg
        outline.append((r1 * cos(a), r1 * sin(a)))
    if round_ends:
        c = (rm * cos(a1), rm * sin(a1))
        for j in range(1, 12):
            t = a1 + pi * j / 12
            outline.append((c[0] + hw * cos(t), c[1] + hw * sin(t)))
    for j in range(seg + 1):
        a = a1 + (a0 - a1) * j / seg
        outline.append((r0 * cos(a), r0 * sin(a)))
    if round_ends:
        c = (rm * cos(a0), rm * sin(a0))
        for j in range(1, 12):
            t = a0 + pi + pi * j / 12
            outline.append((c[0] + hw * cos(t), c[1] + hw * sin(t)))
    top = [bm.verts.new((x, y0, z)) for (x, z) in outline]
    bot = [bm.verts.new((x, y1, z)) for (x, z) in outline]
    n = len(outline)
    for j in range(n):
        j2 = (j + 1) % n
        bm.faces.new((top[j], top[j2], bot[j2], bot[j]))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))

if CALIPER:
    CAL_A = radians(34)
    caliper = bpy.data.objects.new("Caliper", None); link(caliper)
    PAD_Y = 0.0135   # pad thickness
    C_Y0 = Y_F0 - PAD_Y              # caliper inner face (camera side)
    C_Y1 = C_Y0 - 0.050              # outer face towards camera

    def bevel_mod(o, width=0.004, segs=4):
        m = o.modifiers.new("bev", 'BEVEL'); m.width = width; m.segments = segs; m.limit_method = 'ANGLE'; m.angle_limit = radians(40)
        try: m.harden_normals = False
        except Exception: pass
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear()
        o.data = me
        for p in me.polygons: p.use_smooth = True
        try: me.set_sharp_from_angle(angle=radians(50))
        except Exception: pass

    for side, (ya, yb) in (("F", (C_Y1, C_Y0)), ("B", (-C_Y0, -C_Y1))):
        bm = bmesh.new(); arc_band_bm(bm, 0.1285, 0.2300, -CAL_A, CAL_A, ya, yb, seg=56)
        body = new_obj("CalBody" + side, finish(bm, "CalBody" + side, 50), M_PAINT, caliper)
        bevel_mod(body, 0.0075, 5)
    # piston bosses on the camera side
    for i, (ang, rr) in enumerate(((-21.5, 0.0205), (0.0, 0.0225), (21.5, 0.0245))):
        a = radians(ang); c = (0.176 * cos(a), 0.176 * sin(a))
        bm = bmesh.new()
        revolve_bm(bm, [(0.0001, C_Y1 - 0.0055), (rr - 0.0035, C_Y1 - 0.0055), (rr, C_Y1 - 0.002), (rr, C_Y1 + 0.004), (0.0001, C_Y1 + 0.004)], seg=64, center=c)
        new_obj("Boss%d" % i, finish(bm, "Boss%d" % i, 50), M_PAINT, caliper)
    # bridges over the rim
    for i, (a0, a1) in enumerate(((-34, -22.5), (-5.5, 5.5), (22.5, 34))):
        bm = bmesh.new(); arc_band_bm(bm, 0.2120, 0.2300, radians(a0), radians(a1), C_Y1 + 0.006, -C_Y1 - 0.006, seg=14, round_ends=False)
        br = new_obj("Bridge%d" % i, finish(bm, "Bridge%d" % i, 50), M_PAINT, caliper)
        bevel_mod(br, 0.003, 3)
    # pads + backing plates
    for side, sgn in (("F", -1), ("B", 1)):
        y_face = sgn * abs(Y_F0)
        bm = bmesh.new(); arc_band_bm(bm, 0.1350, 0.2030, radians(-27), radians(27), y_face, y_face + sgn * (PAD_Y - 0.0045), seg=40, round_ends=False)
        new_obj("Pad" + side, finish(bm, "Pad" + side), M_PAD, caliper)
        bm = bmesh.new(); arc_band_bm(bm, 0.1330, 0.2050, radians(-28.5), radians(28.5), y_face + sgn * (PAD_Y - 0.0045), y_face + sgn * (PAD_Y + 0.0005), seg=40, round_ends=False)
        new_obj("PadBack" + side, finish(bm, "PadBack" + side), M_BACK, caliper)
    # bleed nipple + banjo bolt
    for i, (ang, r) in enumerate(((31.0, 0.205), (-31.0, 0.205))):
        a = radians(ang); c = (r * cos(a), r * sin(a))
        bm = bmesh.new()
        revolve_bm(bm, [(0.0001, C_Y1 - 0.013), (0.0022, C_Y1 - 0.013), (0.0026, C_Y1 - 0.009), (0.0048, C_Y1 - 0.009), (0.0048, C_Y1 - 0.004), (0.0060, C_Y1 - 0.004), (0.0060, C_Y1 + 0.003), (0.0001, C_Y1 + 0.003)], seg=6 if i == 1 else 24, center=c)
        new_obj("Nipple%d" % i, finish(bm, "Nipple%d" % i, 30), M_STEEL, caliper)
    # caliper sits at 3 o'clock, tilted up a little like a rear-mounted front caliper
    caliper.rotation_euler = (0, radians(-12), 0)


# ───────────────────────── lights ─────────────────────────
world = bpy.data.worlds.new("World"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.0, 0.0, 0.0, 1); bg.inputs[1].default_value = 1.0

def emissive_plane(name, size_x, size_z, loc, rot, color, strength, camera_visible=False):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((-size_x / 2, 0, -size_z / 2), (size_x / 2, 0, -size_z / 2), (size_x / 2, 0, size_z / 2), (-size_x / 2, 0, size_z / 2))]
    bm.faces.new(v)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = new_obj(name, me, mat_emit(name + "_m", color, strength))
    o.location = loc; o.rotation_euler = rot
    o.visible_camera = camera_visible
    return o

# passing lights: the car drives through a row of overhead strips
STRIP_GAIN = arg('--strip', 150.0, float)
LIGHT_SPACING = 3.2
V0 = 26.0    # m/s equivalent at full speed
strips = []
STRIP_MAT = mat_emit("StripMat", (0.74, 0.85, 1.0), 1.0)
STRIP_EM = STRIP_MAT.node_tree.nodes[-1]
for n_ in STRIP_MAT.node_tree.nodes:
    if n_.bl_idname == 'ShaderNodeEmission': STRIP_EM = n_
for i in range(7):
    # ceiling lights spanning across the road: long along Y, passing overhead
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((-0.07, -1.5, 0), (0.07, -1.5, 0), (0.07, 1.5, 0), (-0.07, 1.5, 0))]
    bm.faces.new(v); me = bpy.data.meshes.new("Strip%d" % i); bm.to_mesh(me); bm.free()
    o = new_obj("Strip%d" % i, me, STRIP_MAT); o.visible_camera = False
    strips.append(o)
def strip_x(i, dist):
    span = LIGHT_SPACING * len(strips)
    x = (i * LIGHT_SPACING + dist) % span - span * 0.5
    return x
def aim(o, at=(0, 0, 0)):
    d = Vector(at) - o.location
    o.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
rim = emissive_plane("Rim", 1.8, 1.2, (-1.5, 1.0, 1.0), (0, 0, 0), (0.50, 0.68, 1.0), 7.0); aim(rim)
rim2 = emissive_plane("Rim2", 1.4, 0.9, (1.5, 0.7, -0.7), (0, 0, 0), (0.55, 0.70, 1.0), 4.0); aim(rim2)
key = emissive_plane("Key", 0.35, 1.6, (-0.95, -1.25, 0.75), (0, 0, 0), (1.0, 0.97, 0.94), 1.5); aim(key)
top = emissive_plane("Top", 2.0, 0.5, (0.2, -0.5, 1.6), (0, 0, 0), (0.86, 0.92, 1.0), 0.5); aim(top)

# ───────────────────────── camera ─────────────────────────
cam_data = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_data); link(cam); scene.camera = cam
cam_data.sensor_width = 36; cam_data.sensor_fit = 'HORIZONTAL'
cam_data.dof.use_dof = True
target = bpy.data.objects.new("Target", None); link(target)
cam_data.dof.focus_object = target
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = target; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'

def lerp(a, b, t): return a + (b - a) * t
def cam_state(t):
    p = cam_progress(t)
    drift = t * 0.035 * (1 - p)                       # slow creep while still close
    az = radians(lerp(-66, 0, p) + drift * 40)
    el = radians(lerp(-17, 0, p))
    dist = lerp(0.46, 1.37, p ** 0.85)
    focal = lerp(42, 68, p)
    tx = lerp(-0.075, 0.0, p); tz = lerp(-0.050, 0.0, p)
    # rig vibration, dies with speed
    amp = 0.0010 * (omega(t) / W0) ** 0.7 + 0.00010
    shake = Vector((amp * (sin(t * 71.0) + 0.6 * sin(t * 113.0 + 1.3)), 0, amp * (sin(t * 87.0 + 0.7) + 0.5 * sin(t * 131.0))))
    pos = Vector((tx + dist * sin(az) * cos(el), -dist * cos(az) * cos(el), tz + dist * sin(el))) + shake
    return pos, Vector((tx, -0.022, tz)) + shake * 0.35, focal, lerp(2.2, 3.6, p)

# ───────────────────────── animation keys ─────────────────────────
rotor["heat"] = 0.0
for o in rotor.children: o["heat"] = 0.0
theta = 0.0; dist_acc = 0.0
PRE = 3  # extra frames before/after for motion blur continuity
for f in range(1 - PRE, NFR + PRE + 1):
    t = (f - 1) / FPS
    th = integrate(omega, max(t, 0.0)) * 2 * pi + min(t, 0.0) * W0 * 2 * pi
    rotor.rotation_euler = (0, -th, 0)      # counter-clockwise seen from the camera
    rotor.keyframe_insert("rotation_euler", index=1, frame=f)
    h = heat(max(t, 0.0)) * HEAT_SCALE
    for o in [rotor] + list(rotor.children):
        o["heat"] = h; o.keyframe_insert('["heat"]', frame=f)
    d = integrate(lambda x: omega(x) / W0 * V0, max(t, 0.0)) + min(t, 0.0) * V0
    for i, s in enumerate(strips):
        x = strip_x(i, d)
        s.location = (x, -0.55, 1.05 + 0.06 * cos(i * 1.3))
        s.keyframe_insert("location", frame=f)
    STRIP_EM.inputs['Strength'].default_value = STRIP_GAIN * (0.14 + 0.86 * (omega(max(t, 0.0)) / W0) ** 0.8)
    STRIP_EM.inputs['Strength'].keyframe_insert('default_value', frame=f)
    pos, tgt, focal, fstop = cam_state(max(t, 0.0))
    cam.location = pos; cam.keyframe_insert("location", frame=f)
    target.location = tgt; target.keyframe_insert("location", frame=f)
    cam_data.lens = focal; cam_data.keyframe_insert("lens", frame=f)
    cam_data.dof.aperture_fstop = fstop; cam_data.dof.keyframe_insert("aperture_fstop", frame=f)

# strips wrap around: hide the wrap jump from motion blur by making the wrap happen far away (span is wide, fine)

# ───────────────────────── sparks ─────────────────────────
# Own ballistic simulation: each spark is a tiny emissive sphere with a keyed path; motion blur draws the streak.
if not NO_SPARKS:
    rnd = random.Random(21)
    ico_bm = bmesh.new(); bmesh.ops.create_icosphere(ico_bm, subdivisions=1, radius=1.0)
    ico_me = bpy.data.meshes.new("Spark"); ico_bm.to_mesh(ico_me); ico_bm.free()
    sm = bpy.data.materials.new("SparkMat"); nt, nodes, links = nodes_of(sm)
    so = N(nodes, 'ShaderNodeOutputMaterial'); se = N(nodes, 'ShaderNodeEmission')
    sa = N(nodes, 'ShaderNodeAttribute', attribute_type='OBJECT', attribute_name='glow')
    sbb = N(nodes, 'ShaderNodeBlackbody')
    stemp = N(nodes, 'ShaderNodeMapRange'); stemp.inputs['To Min'].default_value = 900; stemp.inputs['To Max'].default_value = 2100
    links.new(sa.outputs['Fac'], stemp.inputs['Value']); links.new(stemp.outputs['Result'], sbb.inputs['Temperature'])
    sstr = N(nodes, 'ShaderNodeMath', operation='MULTIPLY'); sstr.inputs[1].default_value = 150.0; links.new(sa.outputs['Fac'], sstr.inputs[0])
    links.new(sbb.outputs['Color'], se.inputs['Color']); links.new(sstr.outputs[0], se.inputs['Strength']); links.new(se.outputs[0], so.inputs['Surface'])
    # birth times follow "how hard is it braking and how hot is it"
    cand = []
    tt = T_BRAKE0
    while tt < T_BRAKE1 - 0.05:
        wgt = (omega(tt) / W0) ** 0.6 * (0.25 + heat(tt)) * (1.0 if tt < T_BRAKE1 - 0.35 else 0.4)
        cand.append((tt, wgt)); tt += 0.004
    tot = sum(w for _, w in cand)
    NS = 420
    G = Vector((0, 0, -9.81))
    count = 0
    for k in range(NS):
        x = rnd.random() * tot; acc = 0.0; tb = cand[-1][0]
        for (tc0, w) in cand:
            acc += w
            if acc >= x: tb = tc0; break
        phi = radians(-97 + rnd.gauss(0, 20))            # around the bottom of the disc
        r0 = R_OUT + rnd.uniform(-0.004, 0.002)
        p0 = Vector((r0 * cos(phi), rnd.uniform(Y_F0 - 0.004, Y_B1 + 0.004), r0 * sin(phi)))
        vt = omega(tb) * 2 * pi * r0 * rnd.uniform(0.12, 0.45)     # shed at a fraction of rim speed
        vt = max(vt, 1.2)
        tang = Vector((-sin(phi), 0, cos(phi)))                    # counter-clockwise seen from camera
        v0 = tang * vt + Vector((rnd.gauss(0, 0.45) + 0.6, rnd.gauss(-0.03, 0.16), rnd.gauss(0, 0.45)))
        life = rnd.uniform(0.07, 0.30)
        kd = rnd.uniform(1.5, 4.0)
        size = rnd.uniform(0.00022, 0.00050)
        o = bpy.data.objects.new("Sp%03d" % k, ico_me); link(o); o.data.materials.append(sm) if not o.data.materials else None
        o.scale = (size, size, size)
        for attr_ in ("visible_shadow",):
            try: setattr(o, attr_, False)
            except Exception: pass
        fb = int(tb * FPS) + 1; fd = int((tb + life) * FPS) + 1
        o["glow"] = 1.0
        for f in range(max(1 - PRE, fb - 2), min(NFR + PRE, fd + 2) + 1):
            tau = (f - 1) / FPS - tb
            e = (1 - math.exp(-kd * tau)) / kd
            pos = p0 + v0 * e + G * (0.5 * tau * tau) * 0.6
            o.location = pos; o.keyframe_insert("location", frame=f)
            o["glow"] = max(0.0, 1.0 - max(0.0, tau) / life) ** 1.4
            o.keyframe_insert('["glow"]', frame=f)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=max(1 - PRE, fb - 3))
        o.hide_render = False; o.keyframe_insert("hide_render", frame=fb)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=fd + 1)
        count += 1
    print("sparks:", count)

# ───────────────────────── render settings ─────────────────────────
cy = scene.cycles
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = (d.type == 'METAL')
    cy.device = 'GPU'
except Exception as e:
    print("GPU setup failed, CPU:", e)
cy.samples = SAMPLES
cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 4
cy.sample_clamp_indirect = 8.0
scene.render.use_motion_blur = not STATIC
scene.render.motion_blur_shutter = 0.5
for o in [rotor] + list(rotor.children):
    try: o.cycles.motion_steps = 5
    except Exception: pass
scene.render.resolution_x = RES; scene.render.resolution_y = RES; scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'OPEN_EXR'
scene.render.image_settings.color_depth = '16'
try: scene.render.image_settings.exr_codec = 'DWAA'
except Exception as e: print("exr codec:", e)
try:
    scene.view_settings.view_transform = 'Standard'
except Exception as e:
    print("view transform:", e)

if SAVE_BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "rotor.blend"))

print("BUILD_SECONDS", round(time.time() - T_START, 1))
def render_frame(f):
    t0 = time.time()
    scene.frame_set(f)
    scene.render.filepath = os.path.join(OUT, "f%04d" % f)
    bpy.ops.render.render(write_still=True)
    if PREVIEW_PNG:
        try:
            scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_depth = '8'
            bpy.data.images['Render Result'].save_render(os.path.join(OUT, "p%04d.png" % f))
        finally:
            scene.render.image_settings.file_format = 'OPEN_EXR'; scene.render.image_settings.color_depth = '16'
    print("FRAME_SECONDS", f, round(time.time() - t0, 1))

if FRAMES:
    want = sorted(int(x) for x in FRAMES.split(","))
    for f in want: render_frame(f)
elif ANIM:
    for f in range(ANIM[0], ANIM[1] + 1):
        if os.path.exists(os.path.join(OUT, "f%04d.exr" % f)): continue
        render_frame(f)
print("DONE")
