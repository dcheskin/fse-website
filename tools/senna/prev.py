# quick look: blender -b -P prev.py -- body.npz out.png [photo|side|front34|rear34]
import bpy, sys, numpy as np, math
from mathutils import Matrix, Vector
a=sys.argv[sys.argv.index('--')+1:]; view=a[2] if len(a)>2 else 'photo'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
col=dict(paint=(.8,.8,.8),carbon=(.03,.03,.035),black=(.01,.01,.01),glass=(.02,.025,.03),lens=(.7,.7,.7),chrome=(.6,.6,.6),rim=(.05,.05,.055),rimlip=(.3,.3,.3),nut=(.5,.01,.01),rubber=(.015,.015,.015),disc=(.10,.10,.105),hat=(.08,.08,.09),caliper=(.5,.005,.006),under=(.006,.006,.006),alcantara=(.02,.02,.02),leather=(.03,.03,.03))
D=np.load(a[0])
M={}
for k,v in col.items():
    m=bpy.data.materials.new(k); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*v,1); p.inputs['Roughness'].default_value=.12 if k!='carbon' else .3; M[k]=m
    if k=='glass': p.inputs['Transmission Weight'].default_value=0; p.inputs['Alpha'].default_value=.55
    if k in('rubber','under','alcantara','leather'): p.inputs['Roughness'].default_value=.7
    if k in('rim','rimlip','nut','hat','chrome'): p.inputs['Metallic'].default_value=1; p.inputs['Roughness'].default_value=.3
for key in [k for k in D.files if k.endswith('|V')]:
    n,mat,_=key.split('|'); V=D[key]; N=D[f'{n}|{mat}|N']; F=D[f'{n}|{mat}|F']
    for s in ((-1,) if n.endswith('!') else (-1,1)):
        P=V[:,[0,1,2]]*[1,s,1]; Q=N*[1,s,1]; f=F if s>0 else F[:,::-1]
        # w outward: near side is -y ; winding from (x,w,z)
        me=bpy.data.meshes.new(n); me.from_pydata(P.tolist(),[],f.tolist()); me.shade_smooth(); me.normals_split_custom_set_from_vertices(Q.tolist()); me.materials.append(M[mat])
        o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=60); g=bpy.data.materials.new('g'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.18,.18,.18,1); bpy.context.object.data.materials.append(g)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); nt.links.new(sx.outputs[2],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0])
e=cr.color_ramp.elements; e[0].position=0; e[0].color=(.05,.05,.05,1); e[1].position=1; e[1].color=(1,1,1,1); x=e.new(.02); x.color=(.12,.12,.13,1); x=e.new(.35); x.color=(.35,.38,.42,1)
cam=np.load(__file__.replace('prev.py','cam.npy')); c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
sc.render.resolution_x=1920; sc.render.resolution_y=760; c.sensor_width=36
if view=='photo':
    cx,cd,cz,yaw,pit,rol,F=cam; co.location=(cx,-cd,cz); c.lens=F/1920*36
    co.rotation_euler=(math.pi/2+pit*-1*-1,0,yaw*-1*-1); 
    # match _ray: forward dir
    Y=1; Z=math.sin(pit)*0; f=np.array([0,1,0.]); 
    def ray(u,v):
        X=u/F;Zz=-v/F;Yy=1.; c1,s1=math.cos(pit),math.sin(pit); Zz,Yy=c1*Zz+s1*Yy,-s1*Zz+c1*Yy; c1,s1=math.cos(yaw),math.sin(yaw); X,Yy=c1*X+s1*Yy,-s1*X+c1*Yy; return Vector((X,Yy,Zz)).normalized()
    fw=ray(0,0); r=(ray(100,0)-ray(-100,0)).normalized(); u=r.cross(fw); co.matrix_world=Matrix.Translation(co.location)@Matrix((r,u,-fw)).transposed().to_4x4()
else:
    L={'side':(1.3,-11,.9),'front34':(-4.6,-5.2,1.5),'rear34':(6.8,-5.6,1.9),'front':(-8,0,1.1),'low34':(-3,-7,.9),'top':(1.3,-1,12)}[view]; co.location=L; c.lens=60 if view!='side' else 75
    co.rotation_euler=(Vector((1.3,0,.5))-Vector(L)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=int(a[3]) if len(a)>3 else 24; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.render.filepath=a[1]; sc.render.resolution_percentage=100
bpy.ops.render.render(write_still=True)
