"""Far mountains at dusk, rendered with depth. blender -b -P terrain.py -- out.exr-prefix"""
import bpy, sys, math, numpy as np
from mathutils import Vector, noise
out = sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
nx, ny = 1500, 700; X = np.linspace(-9000, 9000, nx); Y = np.linspace(1500, 13000, ny); H = np.zeros((ny, nx))
rng = np.random.default_rng(7)
def vnoise(x, y, seed):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x-xi, y-yi; u, v = fx**3*(fx*(fx*6-15)+10), fy**3*(fy*(fy*6-15)+10)
    def g(i, j):
        h = (i*374761393+j*668265263+seed*1274126177) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; a = (h ^ (h >> 16))/0xffffffff*2*np.pi; return np.cos(a), np.sin(a)
    def d(i, j): c, s = g(xi+i, yi+j); return c*(fx-i)+s*(fy-j)
    return (d(0,0)*(1-u)+d(1,0)*u)*(1-v)+(d(0,1)*(1-u)+d(1,1)*u)*v
gx, gy = np.meshgrid(X, Y); wx = gx+500*vnoise(gx/2600, gy/2600, 3); wy = gy+500*vnoise(gx/2600, gy/2600, 4)
amp, fr, w = 1., 1/3000., 1.; R = 0*gx
for o in range(9):
    n = 1-np.abs(vnoise(wx*fr, wy*fr, 10+o))*1.75; n = n*n*w; w = np.clip(n*1.6, 0, 1); R += n*amp; amp *= .48; fr *= 2.07
R = (R-R.min())/(R.max()-R.min())
def bump(x, y, sx, sy): return np.exp(-(((gx-x)/sx)**2+((gy-y)/sy)**2))
env = .05+.98*bump(-2100, 9800, 1500, 1700)+.62*bump(-500, 10800, 2100, 1500)+.55*bump(4300, 10500, 2100, 1900)+.42*bump(-6200, 9600, 2000, 2000)+.16*bump(1800, 5200, 2600, 1000)+.13*bump(-3600, 4200, 2200, 900)
H = env*(420+1650*R)
me = bpy.data.meshes.new("t"); co = np.stack([gx, gy, H-60], 2).reshape(-1, 3); i, j = np.meshgrid(np.arange(ny-1), np.arange(nx-1), indexing="ij"); a = (i*nx+j).ravel(); q = np.stack([a, a+1, a+nx+1, a+nx], 1)
me.vertices.add(len(co)); me.vertices.foreach_set("co", co.astype(np.float32).ravel()); me.loops.add(len(q)*4); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, len(q)*4, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
ob = bpy.data.objects.new("t", me); sc.collection.objects.link(ob)
m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 1; p.inputs["Specular IOR Level"].default_value = 0
ge = nt.nodes.new("ShaderNodeNewGeometry"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(ge.outputs["Normal"], sx.inputs[0]); cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(sx.outputs[2], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = .55; e[0].color = (.30, .185, .15, 1); e[1].position = .93; e[1].color = (.13, .125, .075, 1); nt.links.new(cr.outputs[0], p.inputs["Base Color"]); me.materials.append(m)
sl = bpy.data.lights.new("s", "SUN"); sl.energy = 6; sl.color = (1, .56, .36); sl.angle = .02; so = bpy.data.objects.new("s", sl); sc.collection.objects.link(so); az, el = math.radians(68), math.radians(15); so.rotation_euler = Vector((-math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el))).to_track_quat("Z", "Y").to_euler()
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.20, .27, .40, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.1
c = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, 0, 40); cam.rotation_euler = (math.radians(90), 0, 0); c.clip_end = 30000
# 2520 px wide at F = 2437 px; horizon at row 1000 of 1100
c.sensor_width = 36; c.lens = 2437/2520*36; sc.render.resolution_x, sc.render.resolution_y = 2520, 1100; c.shift_y = (1000-550)/2520
sc.render.engine = "CYCLES"; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.render.film_transparent = True; sc.view_layers[0].use_pass_z = True
sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER" if False else "OPEN_EXR"; sc.view_settings.view_transform = "Standard"; sc.render.filepath = out+"terrain.exr"; bpy.ops.render.render(write_still=True)
# depth again, as a flat emission of the camera distance
nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); cd = nt.nodes.new("ShaderNodeCameraData"); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "DIVIDE"; mu.inputs[1].default_value = 13000; nt.links.new(cd.outputs["View Distance"], mu.inputs[0]); nt.links.new(mu.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], o.inputs[0]); sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.render.filepath = out+"depth.exr"; bpy.ops.render.render(write_still=True)
for k in ("terrain", "depth"):     # plain arrays for paint.py: top row first, RGBA
    im = bpy.data.images.load(out+k+".exr"); im.colorspace_settings.name = "Non-Color"; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); np.save(out+k+".npy", a.reshape(im.size[1], im.size[0], 4)[::-1])
